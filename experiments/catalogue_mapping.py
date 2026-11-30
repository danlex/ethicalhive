"""Validate explicit concept mappings and scoped reviewed relation assertions."""
STATES = {'legacy-association', 'reviewed-association', 'unassessed', 'not-applicable', 'disputed'}


def mapping_errors(data):
    errors = []
    modes = {m['id']: m for m in data['modes']}
    assertions = data.get('relation_assertions', [])
    aids = set()
    for m in modes.values():
        for field, edge in [('evaluation_mapping_status', 'violates'), ('harm_mapping_status', 'causes')]:
            state = m.get(field)
            if state not in STATES:
                errors.append(f'{m["id"]}: missing or unknown {field}')
            if state in {'legacy-association', 'reviewed-association', 'disputed'} and not m.get(edge):
                errors.append(f'{m["id"]}: {state} requires stored {edge} edges')
            if state in {'unassessed', 'not-applicable'} and m.get(edge):
                errors.append(f'{m["id"]}: {state} conflicts with stored {edge} edges')
            if state in {'reviewed-association', 'disputed', 'not-applicable'} and not m.get('mapping_rationale'):
                errors.append(f'{m["id"]}: non-legacy decision needs a rationale')
            if state == 'reviewed-association' and not any(a.get('subject') == m['id'] and a.get('predicate') == edge and a.get('status') == state for a in assertions):
                errors.append(f'{m["id"]}: reviewed mapping needs relation provenance')
    for a in assertions:
        if not a.get('id') or a['id'] in aids:
            errors.append('Duplicate or missing assertion id')
        aids.add(a.get('id'))
        subject = modes.get(a.get('subject'), {})
        predicate = a.get('predicate')
        domain = {'relates_to': set(modes), 'violates': {p['id'] for p in data['principles']}, 'causes': {h['id'] for h in data['harm_types']}}
        if predicate not in domain or a.get('object') not in domain.get(predicate, set()) or a.get('object') not in subject.get(predicate, []):
            errors.append(f'{a.get("id")}: assertion does not match a valid stored edge')
        expected_type = {'relates_to': 'mode', 'violates': 'evaluation-category', 'causes': 'potential-harm'}.get(predicate)
        if a.get('target_type') != expected_type or a.get('scope') != 'concept-level' or a.get('status') not in STATES:
            errors.append(f'{a.get("id")}: invalid assertion type, scope or status')
        if not all(a.get(k) for k in ('conditions', 'rationale', 'evidence')):
            errors.append(f'{a.get("id")}: missing scoped provenance')
        for e in a.get('evidence', []):
            if e.get('type') not in {'curation-comparison', 'normative-basis', 'empirical-finding'} or not e.get('source') or not e.get('locator'):
                errors.append(f'{a.get("id")}: incomplete evidence binding')
    return errors
