"""Validate the authored protocol vocabulary and links without claiming empirical validity."""
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


def protocol_errors(ontology):
    errors = []
    meta = ontology.get('meta', {}).get('assessment_protocol_catalogue')
    if not meta: return errors
    if meta.get('path') != 'ontology/assessment-protocols-v1.json' or meta.get('public_path') != 'assessment-protocols-v1.json':
        return ['Unknown assessment protocol sidecar path']
    spec = json.loads((ROOT/meta['path']).read_text())
    modes = {m['id'] for m in ontology['modes']}
    ids = set(); facts = set(); linked = set(); sources = {s['id'] for s in spec['sources']}
    if len(sources) != len(spec['sources']): errors.append('Duplicate protocol source ID')
    for s in spec['sources']:
        if not all(s.get(k) for k in ('title', 'url', 'role', 'locator', 'access')) or urlsplit(s.get('url', '')).scheme not in {'http', 'https'}:
            errors.append('Protocol source lacks scoped provenance')
    for p in spec['protocols']:
        if not p.get('id') or p['id'] in ids or p.get('mode_id') not in modes or p['mode_id'] in linked: errors.append('Invalid or duplicate protocol/record link')
        ids.add(p.get('id')); linked.add(p.get('mode_id'))
        if not all(p.get(k) for k in ('question', 'boundary', 'normative_relevance', 'requirements', 'source_ids')) or not set(p.get('source_ids', [])) <= sources:
            errors.append('Protocol lacks source scope or conditions')
        local = {}
        for r in p.get('requirements', []):
            if not all(isinstance(r.get(k), str) and r[k].strip() for k in ('fact', 'question', 'artifact')) or type(r.get('expected')) is not bool or type(r.get('cost_order')) is not int or r.get('cost_order', 0) <= 0:
                errors.append('Invalid protocol requirement')
            if r.get('fact') in facts: errors.append('Duplicate protocol fact')
            facts.add(r.get('fact')); local[r.get('fact')] = r
        contrast = p.get('contrast', {}); rule = local.get(contrast.get('change_fact'))
        if not rule or contrast.get('from') is not rule['expected'] or type(contrast.get('to')) is not bool or contrast['to'] is contrast['from'] or not contrast.get('expected_change'):
            errors.append('Contrast must change one stated condition')
    if set(spec.get('states', [])) != {'supported-under-protocol', 'not-supported-under-protocol', 'insufficient-evidence', 'conflicting-evidence'}:
        errors.append('Unknown protocol state vocabulary')
    return errors
