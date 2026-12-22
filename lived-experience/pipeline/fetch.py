"""Download raw sources listed in pipeline/dag.yaml into data/raw/.

Every file is normalized to `date,value` CSV and recorded in data/raw-manifest.json
with its sha256, URL, row count, and fetch time. Both the manifest and these small
public-API files are committed, so a rerun needs no network. A refetch that returns identical
bytes leaves the hash unchanged, so nothing downstream reruns.
"""
from __future__ import annotations

import csv
import io
import json
from datetime import datetime, timezone
from pathlib import Path

import requests
import yaml

from pipeline.core import sha256_bytes

FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={id}"
BLS_URL = "https://api.bls.gov/publicAPI/v2/timeseries/data/"
UA = {"User-Agent": "lived-experience-research/0.1"}


def fetch_fred(series_id: str) -> tuple[str, str]:
    url = FRED_URL.format(id=series_id)
    r = requests.get(url, headers=UA, timeout=60)
    r.raise_for_status()
    if not r.text.startswith("observation_date") and not r.text.lower().startswith("date"):
        raise ValueError(f"FRED {series_id}: unexpected response (series id wrong?)")
    rows = list(csv.reader(io.StringIO(r.text)))[1:]
    out = ["date,value"] + [f"{d},{v}" for d, v in rows if v not in ("", ".")]
    return "\n".join(out) + "\n", url


def fetch_bls(series_ids: list[str], start: int, end: int) -> dict[str, str]:
    """One request per 10-year window covers every BLS series at once."""
    data: dict[str, list[tuple[str, str]]] = {s: [] for s in series_ids}
    for y0 in range(start, end + 1, 10):
        y1 = min(y0 + 9, end)
        r = requests.post(
            BLS_URL,
            json={"seriesid": series_ids, "startyear": str(y0), "endyear": str(y1)},
            headers=UA,
            timeout=60,
        )
        r.raise_for_status()
        body = r.json()
        if body.get("status") != "REQUEST_SUCCEEDED":
            raise RuntimeError(f"BLS {y0}-{y1}: {body.get('status')} {body.get('message')}")
        for s in body["Results"]["series"]:
            for obs in s["data"]:
                p = obs["period"]
                if not p.startswith("M") or p == "M13":
                    continue
                v = obs["value"].strip()
                if v in ("-", ""):
                    continue
                data[s["seriesID"]].append((f"{obs['year']}-{p[1:]}-01", v))
    return {s: "date,value\n" + "\n".join(f"{d},{v}" for d, v in sorted(rows)) + "\n" for s, rows in data.items()}


def from_findings(root: Path, task: str, measure: str) -> str:
    """One measure from a reviewed findings file, as date,value with one row per year."""
    figs = json.loads((root / "research" / "findings" / f"{task}.json").read_text())["figures"]
    # A-005: the current calendar year is never complete (e.g. NY Fed 2026Q3 in a Q4 series).
    last = datetime.now().year - 1
    rows = sorted({int(f["year"]): f["value"] for f in figs if f["measure"] == measure and int(f["year"]) <= last}.items())
    if not rows:
        raise ValueError(f"{task}: no figures for measure {measure}")
    return "date,value\n" + "\n".join(f"{y}-01-01,{v}" for y, v in rows) + "\n"


def from_findings_table(root: Path, spec: dict) -> str:
    """One series from a research script's table (research/findings/<task>_table.csv).

    `filters` maps a column to a value or a list of values; when several rows
    match a year (e.g. two age bands) their mean is used. `scale` multiplies.
    Current-year rows are dropped (A-005).
    """
    import pandas as pd

    t = pd.read_csv(root / "research" / "findings" / f"{spec['task']}_table.csv")
    for col, val in spec.get("filters", {}).items():
        t = t[t[col].isin(val if isinstance(val, list) else [val])]
    t = t[t["year"] <= datetime.now().year - 1]
    if t.empty:
        raise ValueError(f"{spec['task']}: filters {spec.get('filters')} matched no rows")
    g = t.groupby("year")[spec.get("value_col", "value")].mean() * spec.get("scale", 1)
    return "date,value\n" + "\n".join(f"{int(y)}-01-01,{round(float(v), 6)}" for y, v in g.items()) + "\n"


def fetch_all(root: Path, only: list[str] | None = None) -> dict[str, dict]:
    dag = yaml.safe_load((root / "pipeline" / "dag.yaml").read_text())
    raw = root / "data" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    manifest_path = root / "data" / "raw-manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    sources = {k: v for k, v in dag["sources"].items() if not only or k in only}

    def record(key: str, text: str, url: str) -> None:
        path = raw / f"{key.replace(':', '_')}.csv"
        path.write_text(text)
        h = sha256_bytes(text.encode())
        prev = manifest.get(key, {}).get("sha256")
        manifest[key] = {
            "sha256": h,
            "url": url,
            "rows": text.count("\n") - 1,
            "fetched_at": now,
            "changed_since_last_fetch": prev is not None and prev != h,
        }

    for key, spec in sources.items():
        if spec["fetcher"] == "findings_table":
            text = from_findings_table(root, spec)
            record(key, text, f"research/findings/{spec['task']}_table.csv")
        elif spec["fetcher"] == "findings":
            text = from_findings(root, spec["task"], spec["measure"])
            record(key, text, f"research/findings/{spec['task']}.json#{spec['measure']}")
        elif spec["fetcher"] == "fred":
            text, url = fetch_fred(spec["id"])
            record(key, text, url)
    bls = {k: v for k, v in sources.items() if v["fetcher"] == "bls"}
    if bls:
        start = min(v.get("start", 1990) for v in bls.values())
        texts = fetch_bls([v["id"] for v in bls.values()], start, datetime.now().year)
        for key, spec in bls.items():
            record(key, texts[spec["id"]], f"{BLS_URL}{spec['id']}")
    manifest_path.write_text(json.dumps(dict(sorted(manifest.items())), indent=2) + "\n")
    return manifest
