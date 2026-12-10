"""A lossless companion view of records outside the selected AI-failure list."""
from collections import Counter
from copy import deepcopy
from catalogue_scope import failure_view

VIEW_PUBLISHED_ON = '2026-12-10'

ROLE_LABELS = {
    'capability': 'Capabilities',
    'adaptive-process': 'Adaptive processes',
    'theoretical-framework': 'Theories and explanatory frameworks',
    'human-attribution': 'Human perceptions and attributions',
    'governance-concept': 'Governance concepts',
    'system-property': 'System properties',
    'attack': 'Attacks and threat mechanisms',
    'outcome': 'Outcomes',
    'failure-pattern': 'Other failure patterns for review',
    'proposed-analogy': 'Human-derived concepts and proposed AI analogies',
    'unreviewed': 'Other research concepts · kind unreviewed',
}


def collection_role(mode):
    """Use recorded kinds/analogy flags; never infer scientific types from names."""
    kind = mode.get('record_kind')
    if kind in ROLE_LABELS and kind != 'unreviewed':
        return {'id': kind, 'label': ROLE_LABELS[kind], 'basis': 'Recorded semantic-review kind', 'kind_reviewed': True}
    if mode.get('research_candidate') or mode.get('tag') == 'analogy':
        return {'id': 'proposed-analogy', 'label': ROLE_LABELS['proposed-analogy'],
                'basis': 'Existing candidate/analogy flag; collection grouping only, specific record kind unreviewed', 'kind_reviewed': False}
    return {'id': 'unreviewed', 'label': ROLE_LABELS['unreviewed'], 'basis': 'No reviewed record kind supplied', 'kind_reviewed': False}


def supporting_view(registry):
    failures = failure_view(registry); ids = {m['id'] for m in failures['modes']}
    modes = [deepcopy(m) for m in registry['modes'] if m['id'] not in ids]
    for mode in modes: mode['collection_role'] = collection_role(mode)
    meta = {**registry['meta'], 'mode_count': len(modes), 'source_record_count': len(registry['modes']),
            'view': 'supporting-concepts', 'description': 'Related concepts and research outside the current operational AI-failure selection. Inclusion here establishes neither an AI failure nor harmlessness.',
            'view_published_on': VIEW_PUBLISHED_ON,
            'display_counts': {'numbered_entries': len(modes), 'categories': len({m['category'] for m in modes})},
            'related_record_sources': ['behaviours.json', 'supporting-concepts.json'],
            'collection_role_counts': dict(sorted(Counter(m['collection_role']['id'] for m in modes).items()))}
    supporting_ids = {m['id'] for m in modes}
    return {**registry, 'meta': meta, 'modes': modes,
            'relation_assertions': [a for a in registry.get('relation_assertions', []) if a['subject'] in supporting_ids]}


if __name__ == '__main__':
    import json
    from pathlib import Path
    import yaml
    root = Path(__file__).resolve().parents[1]
    registry = yaml.load((root/'ontology/ethical-ai.yaml').read_text(), Loader=yaml.CSafeLoader)
    context = supporting_view(registry)
    groups = {}
    for mode in context['modes']: groups.setdefault(mode['collection_role']['id'], []).append(mode['name'])
    print(json.dumps({'registry': len(registry['modes']), 'ai_failures': len(failure_view(registry)['modes']),
        'supporting': len(context['modes']), 'roles': {role: {'count': len(names), 'examples': names[:12]} for role, names in groups.items()}}, ensure_ascii=False, indent=2))
