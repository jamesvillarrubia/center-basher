"""Content-addressed pipeline runner.

A step's hash covers: its module's source code, its params, the hashes of its
inputs (raw source files or upstream steps), and the fingerprints of the
assumptions it declares. Outputs live in data/derived/<step>/<hash>/, so every
past result stays on disk and a changed assumption reruns only the steps that
read it, plus everything downstream of them.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

# Register fields that change what code computes. Evidence and notes are
# excluded, so adding a source to an assumption does not trigger a rerun.
FINGERPRINT_FIELDS = ("statement", "parameter", "status")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode()


@dataclass
class StepContext:
    root: Path
    out_dir: Path
    params: dict
    _project: "Project"
    _step: str

    def input(self, name: str) -> Path:
        """Raw file path for a source; output directory for an upstream step."""
        if name not in self._project.dag["steps"][self._step].get("inputs", []):
            raise KeyError(f"step {self._step!r} did not declare input {name!r}")
        return self._project.input_path(name)

    def assumption(self, aid: str) -> Any:
        if aid not in self._project.dag["steps"][self._step].get("assumptions", []):
            raise KeyError(f"step {self._step!r} did not declare assumption {aid!r}")
        return self._project.assumption(aid)["parameter"]

    def project_file(self, rel: str) -> Path:
        return self.root / rel


class Project:
    def __init__(self, root: Path | str):
        self.root = Path(root)
        self.dag = yaml.safe_load((self.root / "pipeline" / "dag.yaml").read_text())
        self.dag.setdefault("sources", {})
        self.dag.setdefault("steps", {})
        reg = yaml.safe_load((self.root / "assumptions" / "register.yaml").read_text())
        self.register = {a["id"]: a for a in reg["assumptions"]}
        ind_path = self.root / "config" / "indicators.yaml"
        self.indicators = (
            yaml.safe_load(ind_path.read_text())["indicators"] if ind_path.exists() else []
        )
        self._hash_cache: dict[str, str] = {}

    # ---- lookups -------------------------------------------------------
    def assumption(self, aid: str) -> dict:
        if aid not in self.register:
            raise KeyError(f"unknown assumption {aid!r}")
        entry = self.register[aid]
        if entry.get("status") == "retired":
            raise ValueError(f"assumption {aid} is retired; update the step that reads it")
        return entry

    def source_path(self, name: str) -> Path:
        src = self.dag["sources"][name]
        return self.root / "data" / "raw" / src.get("file", f"{name.replace(':', '_')}.csv")

    def input_path(self, name: str) -> Path:
        if name in self.dag["sources"]:
            return self.source_path(name)
        return self.output_dir(name)

    def output_dir(self, step: str) -> Path:
        return self.root / "data" / "derived" / step / self.step_hash(step)

    # ---- hashing -------------------------------------------------------
    def node_hash(self, name: str) -> str:
        if name in self.dag["sources"]:
            path = self.source_path(name)
            if not path.exists():
                raise FileNotFoundError(f"source {name} missing at {path}; run fetch first")
            return sha256_bytes(path.read_bytes())
        return self.step_hash(name)

    def step_hash(self, step: str) -> str:
        if step in self._hash_cache:
            return self._hash_cache[step]
        spec = self.dag["steps"][step]
        payload = {
            "code": sha256_bytes((self.root / spec["module"]).read_bytes()),
            "params": spec.get("params", {}),
            "inputs": {i: self.node_hash(i) for i in spec.get("inputs", [])},
            "assumptions": {a: self.fingerprint(a) for a in spec.get("assumptions", [])},
            "files": {f: sha256_bytes((self.root / f).read_bytes()) for f in spec.get("files", [])},
        }
        h = sha256_bytes(canonical(payload))[:16]
        self._hash_cache[step] = h
        return h

    def fingerprint(self, aid: str) -> str:
        entry = self.assumption(aid)
        return sha256_bytes(canonical({k: entry.get(k) for k in FINGERPRINT_FIELDS}))[:16]

    # ---- graph ---------------------------------------------------------
    def topo_order(self) -> list[str]:
        order: list[str] = []
        seen: set[str] = set()

        def visit(s: str, stack: tuple[str, ...]) -> None:
            if s in stack:
                raise ValueError(f"cycle in dag: {' -> '.join(stack + (s,))}")
            if s in seen:
                return
            for i in self.dag["steps"][s].get("inputs", []):
                if i in self.dag["steps"]:
                    visit(i, stack + (s,))
            seen.add(s)
            order.append(s)

        for s in self.dag["steps"]:
            visit(s, ())
        return order

    def impact(self, changed: list[str]) -> dict[str, list[str]]:
        """Steps and indicators downstream of changed sources, assumptions, or steps.

        A step is hit when it reads a changed item or a hit step. An indicator is hit
        when it lists a changed source or assumption itself, or, if computed, when a
        changed step or assumption sits upstream of the step it reads. A step's own assumptions reach only the
        indicators that list them, since one step computes many indicators.
        """
        for key in changed:
            if key not in self.register and key not in self.dag["sources"] and key not in self.dag["steps"]:
                raise KeyError(f"unknown source, assumption, or step: {key!r}")
        changed_set = set(changed)
        hit: set[str] = set()
        for s in self.topo_order():
            spec = self.dag["steps"][s]
            deps = set(spec.get("inputs", [])) | set(spec.get("assumptions", [])) | {s}
            if deps & changed_set or set(spec.get("inputs", [])) & hit:
                hit.add(s)
        indicators = []
        for ind in self.indicators:
            step = ind.get("step")
            own = set(ind.get("assumptions", [])) | set(ind.get("sources", [])) | {step}
            # Upstream steps and their assumptions reach every row the step computes.
            # Upstream sources are excluded: a row lists the sources it reads.
            upstream = {u for u in self._upstream_of(step) if u not in self.dag["sources"]}
            computed = ind.get("status", "computed") == "computed"
            if own & changed_set or (computed and upstream & changed_set):
                indicators.append(ind["id"])
        return {"steps": [s for s in self.topo_order() if s in hit], "indicators": indicators}

    def _upstream_of(self, step: str) -> set[str]:
        """Every source, step, and assumption that feeds a step's inputs."""
        out: set[str] = set()
        for i in self.dag["steps"][step].get("inputs", []):
            out.add(i)
            if i in self.dag["steps"]:
                out |= set(self.dag["steps"][i].get("assumptions", []))
                out |= self._upstream_of(i)
        return out

    # ---- execution -----------------------------------------------------
    def run(self, only: list[str] | None = None, force: bool = False) -> dict[str, str]:
        result: dict[str, str] = {}
        for s in self.topo_order():
            if only and s not in only:
                continue
            for a in self.dag["steps"][s].get("assumptions", []):
                self.assumption(a)  # raises on unknown or retired
            out = self.output_dir(s)
            manifest = out / "manifest.json"
            if manifest.exists() and not force:
                result[s] = "cached"
                self._write_latest(s)
                continue
            out.mkdir(parents=True, exist_ok=True)
            spec = self.dag["steps"][s]
            module = self._load_module(spec["module"], s)
            ctx = StepContext(self.root, out, spec.get("params", {}), self, s)
            module.run(ctx)
            manifest.write_text(
                json.dumps(
                    {
                        "step": s,
                        "hash": self.step_hash(s),
                        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "inputs": {i: self.node_hash(i) for i in spec.get("inputs", [])},
                        "assumptions": {a: self.fingerprint(a) for a in spec.get("assumptions", [])},
                        "params": spec.get("params", {}),
                    },
                    indent=2,
                )
            )
            self._log_run(s)
            self._write_latest(s)
            result[s] = "ran"
        return result

    def _write_latest(self, step: str) -> None:
        latest = self.root / "data" / "derived" / step / "LATEST"
        prev = latest.read_text().strip() if latest.exists() else None
        cur = self.step_hash(step)
        if prev != cur:
            if prev:
                (latest.parent / "PREVIOUS").write_text(prev + "\n")
            latest.write_text(cur + "\n")

    def _log_run(self, step: str) -> None:
        log = self.root / "data" / "derived" / "runs.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a") as f:
            f.write(
                json.dumps(
                    {
                        "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "step": step,
                        "hash": self.step_hash(step),
                    }
                )
                + "\n"
            )

    def _load_module(self, rel: str, name: str):
        path = self.root / rel
        spec = importlib.util.spec_from_file_location(f"step_{name}", path)
        if spec is None or spec.loader is None:
            raise ImportError(f"cannot load step module {path}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
