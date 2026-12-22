"""Print a full research-agent prompt for one task.

    python tools/build_prompt.py R-01            # prints to stdout
    python tools/build_prompt.py R-01 --write    # also writes research/prompts/R-01.md
    python tools/build_prompt.py --all --write   # every task

Paste the output into Perplexity, hand it to a Claude subagent, or pass it to
tools/ask_perplexity.py.
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def build(task: dict) -> str:
    pre = (ROOT / "research" / "prompts" / "_preamble.md").read_text()
    bullets = lambda xs: "\n".join(f"- {x}" for x in xs) or "- none"
    return pre.format(
        root=ROOT,
        task=task["id"],
        title=task["title"],
        question=task["question"],
        indicators=", ".join(task["indicators"]) or "context only",
        assumptions=", ".join(task["assumptions"]) or "none",
        targets=bullets(task["targets"]),
        start_with=bullets(task["start_with"]),
        deliverable=task["deliverable"],
    )


def main(argv: list[str]) -> int:
    tasks = {t["id"]: t for t in yaml.safe_load((ROOT / "research" / "tasks.yaml").read_text())["tasks"]}
    write = "--write" in argv
    ids = list(tasks) if "--all" in argv else [a for a in argv if not a.startswith("--")]
    if not ids:
        print(__doc__)
        return 1
    for tid in ids:
        text = build(tasks[tid])
        if write:
            (ROOT / "research" / "prompts" / f"{tid}.md").write_text(text)
            print(f"wrote research/prompts/{tid}.md")
        else:
            print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
