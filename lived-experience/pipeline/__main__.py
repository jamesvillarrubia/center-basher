"""CLI: python -m pipeline <command>

  fetch [keys...]        download raw sources (all, or the named ones) into data/raw/
  run [steps...]         run the pipeline; cached steps are skipped
  impact <key> [...]     list steps and report-card rows downstream of a source, assumption, or step
  register               render assumptions/REGISTER.md from register.yaml
  status                 show each step's current hash and whether it is cached
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

from pipeline.core import Project

ROOT = Path(__file__).resolve().parents[1]


def render_register() -> None:
    reg = yaml.safe_load((ROOT / "assumptions" / "register.yaml").read_text())["assumptions"]
    p = Project(ROOT)
    lines = [
        "# Assumption register",
        "",
        "Generated from [register.yaml](register.yaml) by `python -m pipeline register`. Edit the YAML, not this file.",
        "",
        "| ID | Title | Status | Confidence | Reaches | Research |",
        "|---|---|---|---|---|---|",
    ]
    for a in reg:
        reach = p.impact([a["id"]])
        r = ", ".join(reach["indicators"]) or "–"
        lines.append(
            f"| [{a['id']}](#{a['id'].lower()}) | {a['title']} | {a['status']} | {a['confidence']} | {r} | {', '.join(a.get('research') or []) or '–'} |"
        )
    for a in reg:
        reach = p.impact([a["id"]])
        lines += [
            "",
            f"## {a['id']}",
            "",
            f"**{a['title']}** · status {a['status']} · confidence {a['confidence']}",
            "",
            f"**Assumption.** {a['statement']}",
            "",
            f"**Rationale.** {a['rationale']}",
            "",
        ]
        if a.get("parameter") is not None:
            lines += [f"**Parameter.** `{a['parameter']}`", ""]
        for key, head in (("sources_for", "Sources for"), ("sources_against", "Sources against")):
            items = a.get(key) or []
            lines.append(f"**{head}.**" + (" none recorded" if not items else ""))
            for s in items:
                mark = "verified" if s.get("verified") else "unverified"
                lines.append(f"- {s['cite']} ({mark})")
            lines.append("")
        lines += [
            f"**Constraint.** {a['constraint']}",
            "",
            f"**Implications.** {a['implications']}",
            "",
            f"**Reaches.** steps: {', '.join(reach['steps']) or '–'}; rows: {', '.join(reach['indicators']) or '–'}",
            "",
            "**History.** " + "; ".join(f"{h['date']}: {h['change']}" for h in a.get("history", [])),
        ]
    (ROOT / "assumptions" / "REGISTER.md").write_text("\n".join(lines) + "\n")
    print(f"wrote assumptions/REGISTER.md ({len(reg)} assumptions)")


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 1
    cmd, args = argv[0], argv[1:]
    if cmd == "fetch":
        from pipeline.fetch import fetch_all

        m = fetch_all(ROOT, args or None)
        for k, v in m.items():
            flag = " CHANGED" if v.get("changed_since_last_fetch") else ""
            print(f"{k:28} {v['rows']:6} rows  {v['sha256'][:12]}{flag}")
    elif cmd == "run":
        for step, state in Project(ROOT).run(only=args or None).items():
            print(f"{step:14} {state}")
    elif cmd == "impact":
        res = Project(ROOT).impact(args)
        print("steps:      ", ", ".join(res["steps"]) or "none")
        print("indicators: ", ", ".join(res["indicators"]) or "none")
    elif cmd == "register":
        render_register()
    elif cmd == "status":
        p = Project(ROOT)
        for s in p.topo_order():
            cached = (p.output_dir(s) / "manifest.json").exists()
            print(f"{s:14} {p.step_hash(s)}  {'cached' if cached else 'stale'}")
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
