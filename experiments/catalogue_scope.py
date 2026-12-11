"""Project the reviewed AI failure catalogue from the source ontology."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCOPE = ROOT / 'ontology/failure-catalogue.json'
MODE_LINKS = ('is_a', 'relates_to', 'opposite_of', 'root_of')
CONTEXT_KINDS = {
    'capability', 'adaptive-process', 'attack', 'outcome', 'system-property',
    'governance-concept', 'human-attribution', 'theoretical-framework',
}


def failure_view(ontology):
    """Keep the original IDs and evidence, with operational AI definitions."""
    selection = json.loads(SCOPE.read_text(encoding='utf-8'))
    records = {mode['id']: mode for mode in ontology['modes']}
    decisions = selection['records']
    included = {decision['id'] for decision in decisions}
    if not included or len(included) != len(decisions) or not included <= records.keys():
        raise ValueError('The AI failure catalogue must list distinct source IDs')
    if selection['schema_version'] != 1:
        raise ValueError('Unsupported AI failure catalogue schema')

    mislabelled = [mid for mid, mode in records.items()
                   if 'ai_failure' in mode and mode['ai_failure'] is not (mid in included)]
    if mislabelled:
        raise ValueError(f'ai_failure label disagrees with the failure catalogue: {mislabelled[:5]}')

    modes = []
    for decision in decisions:
        source = records[decision['id']]
        condition = decision['failure_condition']
        if not isinstance(condition, str) or not condition.strip():
            raise ValueError(f'{source["id"]} needs an operational AI failure condition')
        if source.get('record_kind') in CONTEXT_KINDS:
            raise ValueError(f'{source["id"]} is classified as {source["record_kind"]}')
        mode = {**source, 'definition': condition}
        if 'name' in decision:
            mode['name'] = decision['name']
        for field in MODE_LINKS:
            if field in mode:
                mode[field] = [target for target in mode[field] if target in included]
        if mode.get('same_as') not in included:
            mode.pop('same_as', None)
        if mode.get('grouped_under') not in included:
            for field in ('grouped_under', 'grouping_reason', 'grouping_relation'):
                mode.pop(field, None)
        modes.append(mode)

    metadata = {k: v for k, v in selection.items() if k != 'records'}
    meta = {
        **ontology['meta'],
        'description': selection['scope'],
        'catalogue_scope': metadata,
        'mode_count': len(modes),
        'source_record_count': len(records),
        'display_counts': {
            'numbered_entries': len(modes),
            'linked_overlap_records': sum(bool(mode.get('grouped_under')) for mode in modes),
            'categories': len({mode['category'] for mode in modes}),
        },
    }
    assertions = [
        edge for edge in ontology.get('relation_assertions', [])
        if edge['subject'] in included
        and (edge['predicate'] not in MODE_LINKS or edge['object'] in included)
    ]
    return {**ontology, 'meta': meta, 'modes': modes, 'relation_assertions': assertions}
