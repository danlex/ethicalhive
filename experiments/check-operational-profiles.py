#!/usr/bin/env python3
"""Check ontology/operational-profiles-v1.json against the registry, its vocabularies and the incident study."""
import importlib.util
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
doc = json.loads((ROOT / 'ontology/operational-profiles-v1.json').read_text())
modes = {m['id']: m for m in yaml.load((ROOT / 'ontology/ethical-ai.yaml').read_text(), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))['modes']}
results = json.loads((ROOT / 'experiments/aiid/results.json').read_text())
codes = [json.loads(l) for l in (ROOT / 'experiments/aiid/codes.jsonl').read_text().splitlines()]

spec = importlib.util.spec_from_file_location('builder', ROOT / 'experiments/build-operational-profiles.py')
builder = importlib.util.module_from_spec(spec); spec.loader.exec_module(builder)
assert (ROOT / 'ontology/operational-profiles-v1.json').read_text() == builder.generated(), 'file differs from its builder'

vocab = doc['vocabularies']
ids = [p['id'] for p in doc['profiles']]
assert len(ids) == len(set(ids)), 'duplicate profile'
assert set(ids) == {r['id'] for r in results['records_any_coder']}, 'profiles must cover exactly the records used in the incident study'
sampled = {c['incident_id'] for c in codes}
for p in doc['profiles']:
    m = modes.get(p['id'])
    assert m and m.get('ai_failure') is True, (p['id'], 'not an AI failure record')
    assert p['severity'] in vocab['severity'], p['id']
    for key in ('settings', 'detection', 'likely_cause'):
        assert p[key] and len(p[key]) == len(set(p[key])) and set(p[key]) <= set(vocab[key]), (p['id'], key)
    assert p['mitigation'] and all(isinstance(x, str) and x.strip() for x in p['mitigation']), p['id']
    assert p['rationale'].strip(), p['id']
    assert p['review']['status'] in ('proposed', 'accepted', 'revised', 'rejected'), p['id']
    if p['review']['status'] != 'proposed':
        assert p['review'].get('reviewed_by'), (p['id'], 'a reviewed profile names its reviewer')
    for link in p['incident_links']:
        assert link['incident_id'] in sampled, (p['id'], link['incident_id'])
links = sum(len(p['incident_links']) for p in doc['profiles'])
print(f"PASS: {len(ids)} operational profiles, {links} incident links, "
      f"{sum(p['review']['status'] == 'proposed' for p in doc['profiles'])} still proposed")
