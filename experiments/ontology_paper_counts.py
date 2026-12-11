"""Reproduce the ontology paper's inventories from its immutable source commits."""
from collections import Counter
from functools import lru_cache
import hashlib
from pathlib import Path
import re
import subprocess

import yaml

from catalogue_sources import selected_papers

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'paper/archive/ontology-paper-v2.13.md'  # v2 counts are checked against the archived v2.13 text
RELATIONS = ('relates_to', 'maps_to', 'is_a', 'root_of', 'opposite_of', 'grouped_under')
HUBS = ('Hallucination', 'Overconfidence', 'Sycophancy', 'Groupthink')


def read_manuscript():
    text = SOURCE.read_text()
    _, header, body = text.split('---\n', 2)
    return yaml.safe_load(header), body


@lru_cache(maxsize=None)
def snapshot(commit):
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('Paper inventories require a full immutable commit SHA')
    raw = subprocess.check_output(['git', 'show', commit + ':ontology/ethical-ai.yaml'], cwd=ROOT)
    ontology = yaml.safe_load(raw)
    modes = ontology['modes']
    papers = [paper for mode in modes for paper in selected_papers(mode)]
    edges = {key: sum(len(mode.get(key, [])) if isinstance(mode.get(key, []), list)
                      else bool(mode.get(key)) for mode in modes) for key in RELATIONS}
    neighbours = {}
    for mode in modes:
        if mode['name'] not in HUBS:
            continue
        outgoing = set(mode.get('relates_to', []))
        incoming = {other['id'] for other in modes if mode['id'] in other.get('relates_to', [])}
        neighbours[mode['name']] = len(outgoing | incoming)
    return {'commit': commit, 'sha256': hashlib.sha256(raw).hexdigest(), 'modes': modes,
            'records': len(modes), 'categories': Counter(mode['category'] for mode in modes),
            'ai_native': sum(bool(mode.get('ai_native')) for mode in modes),
            'assigned': sum(bool(mode.get('violates')) for mode in modes),
            'unassigned': sum(not mode.get('violates') for mode in modes),
            'citation_bindings': len(papers), 'paper_identifiers': len({p['id'] for p in papers}),
            'relations': edges, 'neighbours': neighbours}


def inventory_rows(stats):
    return [('Catalogue records', stats['records']),
            ('Browsing categories', len(stats['categories'])),
            ('AI-native records', stats['ai_native']),
            ('Records with an evaluation-category assignment', stats['assigned']),
            ('Records without an evaluation-category assignment', stats['unassigned']),
            ('Selected paper-to-record bindings', stats['citation_bindings']),
            ('Distinct selected paper identifiers', stats['paper_identifiers']),
            *[(f'`{key}` entries', stats['relations'][key]) for key in RELATIONS]]


def inventory_section(meta):
    stats = snapshot(meta['catalogue_snapshots']['expanded'])
    commit = stats['commit']
    # This is a frozen release inventory. Later ontology additions do not silently
    # alter the paper's denominators or claim to have been evaluated in its study.
    lines = ['# Appendix C. Expanded catalogue snapshot, November 29, 2026', '',
             f'This inventory is pinned at [commit {commit[:7]}](https://github.com/danlex/ethicalhive/blob/{commit}/ontology/ethical-ai.yaml).',
             'It describes that release rather than a live total. The catalogue can continue to grow.', '',
             '| Measure | Records, bindings or entries |', '|---|---:|']
    lines += [f'| {label} | {value:,} |' for label, value in inventory_rows(stats)]
    lines += ['',
              'The evaluation-category distribution in Appendix B covers its dated cohort. The expanded',
              f'release has {stats["unassigned"]:,} records without a `violates` assignment; those records are not included',
              'in that distribution. An absent assignment does not establish that a behaviour breaches',
              'an ethical principle. Some records describe adaptive processes or proposed analogies.', '',
              'Relation totals count stored entries, including both directions when a reciprocal pair',
              'is stored. They are separate from counts of distinct neighbours. Bibliography bindings',
              'count selected research-paper links; books and contextual references are listed separately.',
              'These inventories do not measure distinct AI mechanisms or extend the historical',
              'grounding, category-agreement or incident-mapping results.', '']
    return '\n'.join(lines)
