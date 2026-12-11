#!/usr/bin/env python3
"""Label every registry record as an AI failure or not.

Writes `ai_failure: true` or `ai_failure: false` on each record in
ontology/ethical-ai.yaml, directly after its `category:` line, so that the
whole registry stays in one file and each record says whether it belongs to
the AI-failure catalogue. The source of truth for the decision remains
ontology/failure-catalogue.json (the admission list with each failure
condition); this label mirrors it on the record.

Text insertion keeps the file's existing formatting; no YAML re-dump.

Usage:
  python3 experiments/label-ai-failure.py           # report counts
  python3 experiments/label-ai-failure.py --write   # add or update the labels
  python3 experiments/label-ai-failure.py --check   # verify labels match the catalogue
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ONTOLOGY = ROOT / "ontology" / "ethical-ai.yaml"
SELECTION = ROOT / "ontology" / "failure-catalogue.json"
Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def failure_ids():
    return {r["id"] for r in json.loads(SELECTION.read_text())["records"]}


def labelled_text(text, keep):
    lines = text.split("\n")
    start = lines.index("modes:")
    out, current, in_modes = [], None, False
    for i, line in enumerate(lines):
        if i == start:
            in_modes = True
        elif in_modes and line and not line.startswith((" ", "-")):
            in_modes = False  # next top-level key ends the modes list
        if in_modes and line.startswith("- id: "):
            current = line[len("- id: "):].strip().strip("'\"")
        if in_modes and current and line.startswith("  ai_failure:"):
            continue  # drop an existing label; re-emitted after category
        out.append(line)
        if in_modes and current and re.match(r"  category: ", line):
            out.append(f"  ai_failure: {'true' if current in keep else 'false'}")
    return "\n".join(out)


def check(text, keep):
    modes = yaml.load(text, Loader=Loader)["modes"]
    ids = {m["id"] for m in modes}
    assert keep <= ids, f"catalogue lists unknown IDs: {sorted(keep - ids)[:5]}"
    bad = [m["id"] for m in modes if m.get("ai_failure") is not (m["id"] in keep)]
    assert not bad, f"ai_failure label disagrees with failure-catalogue.json: {bad[:5]}"
    return sum(m["ai_failure"] for m in modes), len(modes)


def main():
    keep = failure_ids()
    text = ONTOLOGY.read_text()
    new = labelled_text(text, keep)
    if "--write" in sys.argv:
        ONTOLOGY.write_text(new)
        text = new
    if "--check" in sys.argv:
        assert new == text, "labels missing or out of place; run with --write"
    n_fail, n = check(text if "--write" in sys.argv or "--check" in sys.argv else new, keep)
    print(f"PASS: {n} records labelled; ai_failure true {n_fail}, false {n - n_fail}; matches failure-catalogue.json.")


if __name__ == "__main__":
    main()
