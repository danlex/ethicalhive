#!/usr/bin/env python3
"""Check that every contract clause, its judge and its catalogue record point at each other."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('builder', ROOT / 'experiments/build-judge-crosswalk.py')
builder = importlib.util.module_from_spec(spec); spec.loader.exec_module(builder)
path = ROOT / 'ontology/judge-crosswalk.json'
assert path.read_text() == builder.generated(), 'judge crosswalk differs from its sources; run the builder with --write'
doc = json.loads(path.read_text())
rows = doc['clauses']
judge_files = sorted(p.name for p in (ROOT / 'judges').glob('*.md'))
assert sorted(r['judge']['file'].split('/')[-1] for r in rows) == judge_files, 'each judge file serves exactly one clause'
for r in rows:
    ids = [x['id'] for x in r['rules']]
    assert len(ids) >= 2 and all(i.startswith(r['clause'] + '-') for i in ids), r['clause']
    assert r['judge']['emits'] == sorted(ids), (r['clause'], 'judge must emit exactly the contract rule IDs', r['judge']['emits'], ids)
    assert len(r['catalogue_records']) == 1, (r['clause'], 'needs exactly one catalogue record with this contract_clause')
c = doc['coverage']
print(f"PASS: {len(rows)} clauses linked to judges and catalogue records; "
      f"{c['ai_failures_with_judge']} of {c['ai_failures']} AI failures and "
      f"{len(c['incident_linked_with_judge'])} of {c['incident_linked_failures']} incident-linked failures have a judge")
