"""Contract tests for the hashed pipeline (pipeline/core.py).

Each test builds a toy project in a temp dir: one raw source, two steps (a -> b),
two assumptions, one indicator. The tests pin the behaviors the spec promises:
content-addressed caching, assumption-scoped invalidation, and impact reports.
"""
import json
import textwrap
from pathlib import Path

import yaml

from pipeline.core import Project

STEP_A = textwrap.dedent(
    """
    def run(ctx):
        n = int(ctx.input("src1").read_text().strip())
        factor = ctx.assumption("A-1")
        (ctx.out_dir / "output.txt").write_text(str(n * factor))
        log = ctx.root / "calls.log"
        log.write_text(log.read_text() + "a\\n" if log.exists() else "a\\n")
    """
)
STEP_B = textwrap.dedent(
    """
    def run(ctx):
        n = int((ctx.input("a") / "output.txt").read_text())
        (ctx.out_dir / "output.txt").write_text(str(n + ctx.assumption("A-2")))
        log = ctx.root / "calls.log"
        log.write_text(log.read_text() + "b\\n" if log.exists() else "b\\n")
    """
)


def make_project(tmp_path: Path, a1: int = 2, a2: int = 10, src: str = "5") -> Path:
    (tmp_path / "pipeline").mkdir()
    (tmp_path / "steps").mkdir()
    (tmp_path / "assumptions").mkdir()
    (tmp_path / "config").mkdir()
    (tmp_path / "data" / "raw").mkdir(parents=True)
    (tmp_path / "steps" / "a.py").write_text(STEP_A)
    (tmp_path / "steps" / "b.py").write_text(STEP_B)
    dag = {
        "sources": {"src1": {"fetcher": "manual", "file": "src1.txt"}},
        "steps": {
            "a": {"module": "steps/a.py", "inputs": ["src1"], "assumptions": ["A-1"]},
            "b": {"module": "steps/b.py", "inputs": ["a"], "assumptions": ["A-2"]},
        },
    }
    (tmp_path / "pipeline" / "dag.yaml").write_text(yaml.safe_dump(dag))
    write_register(tmp_path, a1, a2)
    indicators = {
        "indicators": [
            {"id": "I-1", "subject": "Toy", "step": "b", "sources": ["src1"], "assumptions": ["A-2"]}
        ]
    }
    (tmp_path / "config" / "indicators.yaml").write_text(yaml.safe_dump(indicators))
    write_source(tmp_path, src)
    return tmp_path


def write_register(root: Path, a1: int, a2: int) -> None:
    reg = {
        "assumptions": [
            {"id": "A-1", "statement": "factor", "parameter": a1, "status": "active"},
            {"id": "A-2", "statement": "offset", "parameter": a2, "status": "active"},
        ]
    }
    (root / "assumptions" / "register.yaml").write_text(yaml.safe_dump(reg))


def write_source(root: Path, content: str) -> None:
    (root / "data" / "raw" / "src1.txt").write_text(content)


def calls(root: Path) -> list[str]:
    log = root / "calls.log"
    return log.read_text().split() if log.exists() else []


def test_run_computes_outputs_in_dependency_order(tmp_path):
    root = make_project(tmp_path)
    result = Project(root).run()
    assert result == {"a": "ran", "b": "ran"}
    assert calls(root) == ["a", "b"]
    assert (Project(root).output_dir("b") / "output.txt").read_text() == "20"


def test_second_run_uses_cache(tmp_path):
    root = make_project(tmp_path)
    Project(root).run()
    result = Project(root).run()
    assert result == {"a": "cached", "b": "cached"}
    assert calls(root) == ["a", "b"]


def test_downstream_assumption_change_reruns_only_downstream_step(tmp_path):
    root = make_project(tmp_path)
    p = Project(root)
    p.run()
    a_hash, b_hash = p.step_hash("a"), p.step_hash("b")
    write_register(root, a1=2, a2=11)
    p2 = Project(root)
    assert p2.step_hash("a") == a_hash
    assert p2.step_hash("b") != b_hash
    assert p2.run() == {"a": "cached", "b": "ran"}
    assert (p2.output_dir("b") / "output.txt").read_text() == "21"


def test_upstream_assumption_change_reruns_both_steps(tmp_path):
    root = make_project(tmp_path)
    Project(root).run()
    write_register(root, a1=3, a2=10)
    assert Project(root).run() == {"a": "ran", "b": "ran"}
    assert (Project(root).output_dir("b") / "output.txt").read_text() == "25"


def test_source_change_invalidates_downstream(tmp_path):
    root = make_project(tmp_path)
    Project(root).run()
    write_source(root, "6")
    assert Project(root).run() == {"a": "ran", "b": "ran"}


def test_old_outputs_stay_on_disk_under_their_hash(tmp_path):
    root = make_project(tmp_path)
    p = Project(root)
    p.run()
    old_dir = p.output_dir("b")
    write_register(root, a1=2, a2=11)
    p2 = Project(root)
    p2.run()
    assert old_dir.exists() and old_dir != p2.output_dir("b")
    manifest = json.loads((p2.output_dir("b") / "manifest.json").read_text())
    assert manifest["assumptions"].keys() == {"A-2"}
    assert manifest["inputs"]["a"] == p2.step_hash("a")


def test_impact_of_assumption_lists_steps_and_indicators(tmp_path):
    root = make_project(tmp_path)
    impact = Project(root).impact(["A-1"])
    assert impact["steps"] == ["a", "b"]
    assert impact["indicators"] == ["I-1"]


def test_impact_of_downstream_assumption_skips_upstream_step(tmp_path):
    root = make_project(tmp_path)
    impact = Project(root).impact(["A-2"])
    assert impact["steps"] == ["b"]
    assert impact["indicators"] == ["I-1"]


def test_impact_rejects_unknown_key(tmp_path):
    root = make_project(tmp_path)
    try:
        Project(root).impact(["A-99"])
    except KeyError as e:
        assert "A-99" in str(e)
    else:
        raise AssertionError("expected KeyError for an unknown assumption id")


def test_retired_assumption_cannot_be_read(tmp_path):
    root = make_project(tmp_path)
    reg = yaml.safe_load((root / "assumptions" / "register.yaml").read_text())
    reg["assumptions"][0]["status"] = "retired"
    (root / "assumptions" / "register.yaml").write_text(yaml.safe_dump(reg))
    try:
        Project(root).run()
    except ValueError as e:
        assert "A-1" in str(e) and "retired" in str(e)
    else:
        raise AssertionError("expected ValueError for a retired assumption")


def test_source_impact_reaches_only_indicators_that_list_it(tmp_path):
    root = make_project(tmp_path)
    ind = yaml.safe_load((root / "config" / "indicators.yaml").read_text())
    ind["indicators"].append({"id": "I-2", "subject": "Toy", "step": "b", "sources": [], "assumptions": [], "status": "pending"})
    ind["indicators"][0]["status"] = "computed"
    (root / "config" / "indicators.yaml").write_text(yaml.safe_dump(ind))
    assert Project(root).impact(["src1"])["indicators"] == ["I-1"]
    # an upstream step's assumption reaches computed rows only
    assert Project(root).impact(["A-1"])["indicators"] == ["I-1"]
