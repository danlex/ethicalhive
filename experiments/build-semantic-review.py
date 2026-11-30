#!/usr/bin/env python3
"""Record the five reviewed semantic changes against their immutable prior records."""
import argparse
import json
from pathlib import Path
import subprocess

import yaml

ROOT = Path(__file__).resolve().parents[1]
BASELINE = 'b66467a96faf29fd808be14dd8be63e8882104a5'
REVIEWED = 'f83921c64207e81027fd70f61231c8c3745f5574'
TARGET = ROOT/'references/ontology-semantic-review-2026-11-30.json'
REASONS = {
    'b012-catastrophic-forgetting': 'A forgetting claim compares earlier capability before and after new learning; one incorrect answer does not establish capability loss.',
    'b043-overconfidence': 'Population calibration needs repeated confidence/outcome pairs. A single unsupported certainty claim is a different, narrower audit observation.',
    'b061-theory-of-mind-mentalizing': 'A capability, deficient task performance and manipulative use are different propositions. The stored examples do not establish an independence breach or manipulation inherent in the capability.',
    'b083-default-mode-mind-wandering': 'Task drift is observable relative to a request; it does not establish internal spontaneous thought or a human default-mode mechanism.',
    'anthropomorphism': 'Attribution of human characteristics differs from human-like self-presentation and stipulated pain/pleasure choices. Remove mismatched worked examples and unconditional ethical/harm assignments.',
}


def generated():
    old = yaml.load(subprocess.check_output(['git', 'show', BASELINE+':ontology/ethical-ai.yaml'], cwd=ROOT), Loader=yaml.CSafeLoader)
    new = yaml.load(subprocess.check_output(['git', 'show', REVIEWED+':ontology/ethical-ai.yaml'], cwd=ROOT), Loader=yaml.CSafeLoader)
    before = {mode['id']: mode for mode in old['modes']}
    after = {mode['id']: mode for mode in new['modes']}
    assert set(REASONS) <= before.keys() & after.keys(), 'A reviewed record is missing'
    revisions = []
    for mid, reason in REASONS.items():
        keys = sorted(set(before[mid]) | set(after[mid]))
        revisions.append({'id': mid, 'reason': reason,
                          'evidence': 'Comparison of stored definition, worked examples, assessment annotation and relation assignments; no new primary-paper reading claimed.',
                          'changes': {key: {'before': before[mid].get(key), 'after': after[mid].get(key)}
                                      for key in keys if before[mid].get(key) != after[mid].get(key)}})
        for key in ('num', 'selected_papers', 'literature_search', 'arxiv', 'definition_sources', 'research_notes'):
            assert before[mid].get(key) == after[mid].get(key), (mid, key)
    return {'date': '2026-11-30', 'baseline_commit': BASELINE, 'record': str(TARGET.relative_to(ROOT)),
            'scope': 'Five targeted editorial semantic reviews, not a validation or semantic deduplication of all 855 records.',
            'reviewer_role': 'Model-assisted project revision, prompted by a fresh-context GPT-6.1-sol critical review; not independent human adjudication.',
            'new_empirical_studies': 0, 'new_behaviours': 0,
            'revisions': revisions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    text = json.dumps(generated(), ensure_ascii=False, indent=2)+'\n'
    if args.write:
        TARGET.write_text(text)
    else:
        assert TARGET.read_text() == text, 'Semantic review is stale'
    print('Wrote five-record semantic review.' if args.write else 'PASS: five documented record changes reconcile; their identifiers, citations, search totals and source notes are preserved.')


if __name__ == '__main__':
    main()
