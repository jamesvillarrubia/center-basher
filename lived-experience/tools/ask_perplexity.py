"""Send one research question to the Perplexity API and save the answer as a lead.

    PERPLEXITY_API_KEY must be set in the environment (never printed).
    python tools/ask_perplexity.py R-01 "What was the KFF average worker contribution for family coverage in 1999?"
    python tools/ask_perplexity.py R-01 --task       # sends the whole task prompt

The raw response (answer text plus Perplexity's citation URLs) is saved to
research/leads/<task>/<timestamp>.json. Per assumption A-018 a lead is not a
source: a research agent must open each cited page and confirm the figure there
before it goes into research/findings/.

Model: PERPLEXITY_MODEL env var, default "sonar-pro". Check Perplexity's model
list if the default is retired.
"""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

URL = "https://api.perplexity.ai/chat/completions"
SYSTEM = (
    "You are a research assistant locating primary sources for US economic statistics. "
    "For every number, give the publishing agency or organization, the table or report name, "
    "the year of the figure, and a direct URL. Say plainly when you cannot find a figure."
)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 1
    key = os.environ.get("PERPLEXITY_API_KEY")
    if not key:
        print("PERPLEXITY_API_KEY is not set; add it to the environment and rerun.", file=sys.stderr)
        return 2
    task = argv[0]
    if argv[1] == "--task":
        from build_prompt import build
        import yaml

        tasks = {t["id"]: t for t in yaml.safe_load((ROOT / "research" / "tasks.yaml").read_text())["tasks"]}
        question = build(tasks[task])
    else:
        question = " ".join(argv[1:])
    model = os.environ.get("PERPLEXITY_MODEL", "sonar-pro")
    r = requests.post(
        URL,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": model, "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]},
        timeout=180,
    )
    r.raise_for_status()
    body = r.json()
    out_dir = ROOT / "research" / "leads" / task
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    record = {
        "task": task,
        "model": model,
        "asked": stamp,
        "question": question,
        "answer": body["choices"][0]["message"]["content"],
        "citations": body.get("citations") or body.get("search_results") or [],
        "status": "lead, unverified (A-018)",
    }
    path = out_dir / f"{stamp}.json"
    path.write_text(json.dumps(record, indent=2))
    print(record["answer"])
    print(f"\nsaved {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
