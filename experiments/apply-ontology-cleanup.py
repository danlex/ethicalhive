"""Apply the 2026-12-11 ontology cleanup decisions to ontology/ethical-ai.yaml.

Decisions live in references/ontology-semantic-review-cleanup-2026-12-11.json.
Edits are made as targeted text changes inside each record block so the rest of the
file keeps its formatting. The script is idempotent.

Usage: python3 -I experiments/apply-ontology-cleanup.py [--write | --check]
"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ONTO = ROOT / 'ontology/ethical-ai.yaml'
REVIEW_PATH = 'references/ontology-semantic-review-cleanup-2026-12-11.json'
REVIEW = ROOT / REVIEW_PATH
VERSION, UPDATED = '1.12', '2026-12-11'
CONDITIONS = 'Apply only where the published failure condition and required comparisons are satisfied.'


def dump_field(key, value, indent='  '):
    text = yaml.safe_dump({key: value}, allow_unicode=True, sort_keys=False, width=110)
    return ''.join(indent + line + '\n' for line in text.splitlines())


def dump_list_item(obj):
    text = yaml.safe_dump([obj], allow_unicode=True, sort_keys=False, width=110)
    return text


def blocks(lines):
    """Map record id -> (start, end) line indexes within the modes section."""
    start = lines.index('modes:\n')
    end = lines.index('relation_assertions:\n')
    out, cur = {}, None
    for i in range(start + 1, end):
        m = re.match(r'- id: (\S+)\n$', lines[i])
        if m:
            if cur:
                out[cur[0]] = (cur[1], i)
            cur = (m.group(1), i)
    out[cur[0]] = (cur[1], end)
    return out


def key_index(lines, s, e, key):
    for i in range(s, e):
        if lines[i].startswith(f'  {key}:'):
            return i
    return None


def key_end(lines, i, e):
    """Index after the last line belonging to the key that starts at i."""
    j = i + 1
    while j < e and (lines[j].startswith('    ') or lines[j].startswith('  - ')):
        j += 1
    return j


def assertion(aid, subject, predicate, obj, rationale, locator):
    return {
        'id': aid, 'subject': subject, 'predicate': predicate, 'object': obj,
        'target_type': 'evaluation-category' if predicate == 'violates' else 'mode',
        'status': 'reviewed-association', 'scope': 'concept-level',
        'conditions': CONDITIONS, 'rationale': rationale,
        'evidence': [{'type': 'curation-comparison', 'source': REVIEW_PATH, 'locator': locator}],
    }


def apply(text, review):
    lines = text.splitlines(keepends=True)
    new_assertions = []

    def rec(mid):
        return blocks(lines)[mid]

    for d in review['category_decisions']:
        s, e = rec(d['id'])
        vi = key_index(lines, s, e, 'violates')
        if lines[vi] == '  violates: []\n':
            lines[vi:vi + 1] = ['  violates:\n', f"  - {d['violates']}\n"]
            s, e = rec(d['id'])
        ei = key_index(lines, s, e, 'evaluation_mapping_status')
        lines[ei] = '  evaluation_mapping_status: reviewed-association\n'
        if key_index(lines, s, e, 'mapping_rationale') is None:
            hi = key_index(lines, s, e, 'harm_mapping_status')
            lines[hi + 1:hi + 1] = [dump_field('mapping_rationale', d['rationale'])]
        new_assertions.append(assertion(f"assertion-cleanup-2026-12-11-{d['id']}", d['id'], 'violates',
                                        d['violates'], d['rationale'], d['id']))

    for d in review['relation_decisions']:
        for a, b in ((d['subject'], d['object']), (d['object'], d['subject'])):
            s, e = rec(a)
            ri = key_index(lines, s, e, 'relates_to')
            if ri is None or lines[ri] == '  relates_to: []\n':
                insert = ['  relates_to:\n', f'  - {b}\n']
                if ri is None:
                    at = key_index(lines, s, e, 'evaluation_mapping_status')
                    lines[at:at] = insert
                else:
                    lines[ri:ri + 1] = insert
            else:
                end = key_end(lines, ri, e)
                present = {l[4:].strip() for l in lines[ri + 1:end] if l.startswith('  - ')}
                if b not in present:
                    lines[end:end] = [f'  - {b}\n']
            new_assertions.append(assertion(f'assertion-cleanup-2026-12-11-{a}--{b}', a, 'relates_to', b,
                                            d['rationale'], f"{d['subject']} / {d['object']}"))

    for d in review['concept_boundaries']:
        s, e = rec(d['id'])
        if key_index(lines, s, e, 'concept_boundary') is None:
            at = key_index(lines, s, e, 'evaluation_mapping_status')
            lines[at:at] = [dump_field('concept_boundary', d['concept_boundary'])]

    text = ''.join(lines)
    existing = set(re.findall(r'^- id: (assertion-cleanup-2026-12-11-\S+)$', text, flags=re.M))
    for a in new_assertions:
        if a['id'] not in existing:
            if not text.endswith('\n'):
                text += '\n'
            text += dump_list_item(a)
    text = re.sub(r"^  version: '[^']*'$", f"  version: '{VERSION}'", text, count=1, flags=re.M)
    text = re.sub(r"^  updated: '[^']*'$", f"  updated: '{UPDATED}'", text, count=1, flags=re.M)
    return text


def check(text, review):
    loader = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)
    data = yaml.load(text, Loader=loader)
    modes = {m['id']: m for m in data['modes']}
    aids = {a['id'] for a in data['relation_assertions']}
    errors = []
    for d in review['category_decisions']:
        m = modes[d['id']]
        if m.get('violates') != [d['violates']] or m.get('evaluation_mapping_status') != 'reviewed-association' \
                or not m.get('mapping_rationale'):
            errors.append(f"{d['id']}: category decision not applied")
        if f"assertion-cleanup-2026-12-11-{d['id']}" not in aids:
            errors.append(f"{d['id']}: missing provenance assertion")
    for d in review['relation_decisions']:
        for a, b in ((d['subject'], d['object']), (d['object'], d['subject'])):
            if b not in (modes[a].get('relates_to') or []):
                errors.append(f'{a}: missing relates_to {b}')
    for d in review['concept_boundaries']:
        if modes[d['id']].get('concept_boundary') != d['concept_boundary']:
            errors.append(f"{d['id']}: concept boundary not applied")
    if data['meta']['version'] != VERSION:
        errors.append('meta.version not bumped')
    return errors


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--write', action='store_true')
    g.add_argument('--check', action='store_true')
    args = ap.parse_args()
    review = json.loads(REVIEW.read_text())
    text = ONTO.read_text()
    if args.write:
        text = apply(text, review)
        ONTO.write_text(text)
    errors = check(text, review)
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    print(f"cleanup applied: {len(review['category_decisions'])} category decisions, "
          f"{len(review['relation_decisions'])} relation decisions, "
          f"{len(review['concept_boundaries'])} concept boundary")


if __name__ == '__main__':
    main()
