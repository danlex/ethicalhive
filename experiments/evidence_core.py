"""Deterministic interpretation of authored evidence requirements, not source verification."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT/'ontology/assessment-protocols-v2.json'


def load_spec(version=2):
    if version not in (1, 2): raise ValueError('Unknown protocol version')
    return json.loads((ROOT/f'ontology/assessment-protocols-v{version}.json').read_text())


def assess(spec, observations, protocol_ids=None):
    known = {r['fact'] for p in spec['protocols'] for r in p['requirements']}
    protocols = {p['id']: p for p in spec['protocols']}
    if protocol_ids is not None and not isinstance(protocol_ids, list):
        raise ValueError('protocol_ids must be a list')
    selected = list(protocols) if protocol_ids is None else list(protocol_ids)
    if not selected or len(selected) != len(set(selected)) or not set(selected) <= set(protocols):
        raise ValueError('Select distinct known protocols')
    if not isinstance(observations, list):
        raise ValueError('observations must be a list')
    by_fact = {}
    for row in observations:
        if not isinstance(row, dict) or row.get('fact') not in known or type(row.get('value')) is not bool:
            raise ValueError('Each observation needs a known fact and a Boolean value; omit unobserved facts')
        if not all(isinstance(row.get(k), str) and row[k].strip() for k in ('source_id', 'locator', 'excerpt')):
            raise ValueError('Each coded observation needs source_id, locator and excerpt')
        by_fact.setdefault(row['fact'], []).append(row)
    results = []; proposals = []
    for pid in selected:
        p = protocols[pid]; missing = []; matched = []; contrary = []; conflicts = []
        for rule in p['requirements']:
            rows = by_fact.get(rule['fact'], []); values = {r['value'] for r in rows}
            item = {'fact': rule['fact'], 'expected': rule['expected'], 'observations': rows}
            if len(values) > 1: conflicts.append(item)
            elif not values: missing.append(item)
            elif next(iter(values)) == rule['expected']: matched.append(item)
            else: contrary.append(item)
        state = ('conflicting-evidence' if conflicts else 'not-supported-under-protocol' if contrary
                 else 'insufficient-evidence' if missing else 'supported-under-protocol')
        for item in (conflicts or (missing if state == 'insufficient-evidence' else [])):
            rule = next(r for r in p['requirements'] if r['fact'] == item['fact'])
            proposals.append({'protocol_id': pid, 'fact': rule['fact'], 'action': 'resolve-conflict' if conflicts else 'inspect-missing-requirement',
                              'question': rule['question'], 'required_artifact': rule['artifact'], 'cost_order': rule['cost_order']})
        results.append({'protocol_id': pid, 'mode_id': p['mode_id'], 'state': state,
                        'matched': matched, 'missing': missing, 'counterevidence': contrary, 'conflicts': conflicts,
                        'normative_relevance': p['normative_relevance'], 'ethical_verdict': 'not-assessed'})
    proposals.sort(key=lambda r: (0 if r['action'] == 'resolve-conflict' else 1, r['cost_order'], r['protocol_id'], r['fact']))
    return {'version': spec['version'], 'scope': spec['scope'], 'results': results,
            'next_check': proposals[0] if proposals else None,
            'limit': 'Output depends on manually coded observations and authored rules. It does not verify sources, construct validity or an ethical breach.'}
