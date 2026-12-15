#!/usr/bin/env python3
"""Build ontology/judge-crosswalk.json: each integrity-contract clause, its judge, rule IDs and catalogue record.

Everything is parsed from the repository, so the file cannot drift silently:
- contracts/ai-integrity-contract.md Section 8 gives each clause, its rule IDs, rule text and auditor;
- judges/<auditor>.md gives the judge's model tier and the rule IDs it emits;
- ontology/ethical-ai.yaml gives the record whose `contract_clause` names the clause.
It also reports which failure records seen in real incidents (ontology/operational-profiles-v1.json)
have a judge, so audit coverage gaps are visible.

Usage: python3 experiments/build-judge-crosswalk.py [--write]   (without --write it checks)
"""
import argparse
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'ontology/judge-crosswalk.json'
CONTRACT = ROOT / 'contracts/ai-integrity-contract.md'


def clauses():
    text = CONTRACT.read_text()
    found = []
    for m in re.finditer(r'^### (8\.\d+) (.+?) \((INT-[A-Z]+)\)\. Auditor: (\S+)\n(.*?)(?=^### |\Z)', text, re.M | re.S):
        section, name, prefix, auditor, body = m.groups()
        rules = []
        for r in re.finditer(r'^- \*\*(' + prefix + r'-\d+)\*\* (.*?)(?=^- |\Z)', body, re.M | re.S):
            rules.append({'id': r[1], 'text': ' '.join(r[2].split())})
        found.append({'section': section, 'name': name, 'prefix': prefix, 'auditor': auditor, 'rules': rules})
    return found


def judge(name):
    path = ROOT / 'judges' / f'{name}.md'
    text = path.read_text()
    model = re.search(r'^model: *(\S+)', text.split('---')[1], re.M)  # agent front matter is not strict YAML
    return {'file': f'judges/{name}.md', 'model': model[1] if model else None,
            'emits': sorted(set(re.findall(r'INT-[A-Z]+-\d+', text)))}


def generated():
    modes = yaml.load((ROOT / 'ontology/ethical-ai.yaml').read_text(), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))['modes']
    by_clause = {}
    for m in modes:
        if m.get('contract_clause'):
            by_clause.setdefault(m['contract_clause'], []).append(m)
    rows = []
    for c in clauses():
        records = by_clause.get(c['prefix'], [])
        rows.append({'clause': c['prefix'], 'name': c['name'], 'contract_section': c['section'],
                     'rules': c['rules'], 'judge': judge(c['auditor']),
                     'catalogue_records': [{'id': m['id'], 'name': m['name'], 'num': m['num'],
                                            'violates': m.get('violates', [])} for m in records]})
    judged = {r['id'] for row in rows for r in row['catalogue_records']}
    profiles = json.loads((ROOT / 'ontology/operational-profiles-v1.json').read_text())['profiles']
    incident = [p['id'] for p in profiles]
    failures = [m['id'] for m in modes if m.get('ai_failure')]
    doc = {'version': 'judge-crosswalk-v1', 'contract': 'contracts/ai-integrity-contract.md',
           'note': 'Parsed from the contract, the judge files and the registry by experiments/build-judge-crosswalk.py; edit those sources, not this file.',
           'clauses': rows,
           'coverage': {'ai_failures': len(failures), 'ai_failures_with_judge': len(judged & set(failures)),
                        'incident_linked_failures': len(incident),
                        'incident_linked_with_judge': sorted(i for i in incident if i in judged),
                        'incident_linked_without_judge': sorted(i for i in incident if i not in judged)}}
    return json.dumps(doc, ensure_ascii=False, indent=2) + '\n'


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    text = generated()
    if a.write:
        OUT.write_text(text); print(f'wrote {OUT.relative_to(ROOT)}')
    else:
        assert OUT.read_text() == text, 'judge crosswalk differs from its sources; run with --write'
        print('PASS: judge crosswalk reproduces from contract, judges and registry')
