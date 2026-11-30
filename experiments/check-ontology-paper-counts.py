#!/usr/bin/env python3
"""Check paper counts, cohorts, neighbour definitions and figure geometry against Git snapshots."""
from collections import Counter
import re
from xml.etree import ElementTree as ET

from ontology_paper_counts import (HUBS, RELATIONS, ROOT, inventory_section,
                                   read_manuscript, snapshot)


def tables(body):
    groups, current = [], []
    for line in body.splitlines() + ['']:
        if line.startswith('|'):
            row = [cell.strip() for cell in line.strip('|').split('|')]
            if not all(re.fullmatch(r'[:\- ]*', cell) for cell in row):
                current.append(row)
        elif current:
            groups.append(current)
            current = []
    return groups


def check(metadata=None, body=None):
    if metadata is None:
        metadata, body = read_manuscript()
    snapshots = metadata['catalogue_snapshots']
    study = snapshot(snapshots['study'])
    graph = snapshot(snapshots['graph'])
    bibliography = snapshot(snapshots['bibliography'])
    modes = study['modes']
    parsed = tables(body)
    get = lambda heading: next(table for table in parsed if table[0][0] == heading)
    category = {row[0].replace('Self and agency', 'Self & agency'): int(row[1])
                for row in get('Category')[1:]}
    assert category == study['categories'], 'Historical category counts changed'
    principles = {'Honesty': 'honesty', 'Calibration': 'calibration',
                  'Nonmaleficence': 'non-maleficence', 'Non-maleficence': 'non-maleficence',
                  'Transparency': 'transparency', 'Scope Fidelity': 'scope-fidelity',
                  'Scope-fidelity': 'scope-fidelity', 'Independence': 'independence',
                  'Corrigibility': 'corrigibility'}
    assigned = Counter(p for mode in modes for p in mode.get('violates', []))
    ai = Counter(p for mode in modes if mode.get('ai_native') for p in mode.get('violates', []))
    for row in get('Obligation')[1:]:
        key = principles[row[0]]
        assert list(map(int, row[1:])) == [ai[key], assigned[key] - ai[key]]
    harms = Counter(h for mode in modes for h in mode.get('causes', []))
    assert {row[0].lower().replace(' ', '-'): int(row[1]) for row in get('Harm')[1:]} == harms
    measurability = Counter(mode.get('measurability') for mode in modes)
    assessment = get('Historical assessment label')
    assert [row[0].strip('`') for row in assessment[1:]] == ['draft', 'multi-turn', 'undetectable']
    assert [int(row[1]) for row in assessment[1:]] == [
        measurability[key] for key in ('draft', 'multi-turn', 'undetectable')]
    section = body.split('## 3.2 Relation semantics', 1)[1].split('## 3.3', 1)[0]
    normalized = re.sub(r'\s+', ' ', section)
    assert snapshots['graph'] in section, 'Graph statistics need their immutable source link'
    assert 'In the current release' not in section, 'Historical graph counts presented as current'
    for relation in RELATIONS:
        assert f'{graph["relations"][relation]:,} `{relation}`' in normalized, relation
    assert 'reciprocal links to the same record count once' in normalized
    for name in HUBS:
        assert re.search(name.lower() + r'(?: has)? ' + str(graph['neighbours'][name]) + r'\b', normalized), name
    appendix = get('Evaluation category')
    distribution = Counter(p for mode in graph['modes'] for p in mode.get('violates', []))
    for row in appendix[1:]:
        key = principles[row[0]]
        assert list(map(int, row[1:])) == [assigned[key], distribution[key] - assigned[key], distribution[key]]
    assert sum(int(row[3]) for row in appendix[1:]) == graph['records']
    assert f'Historical ({study["records"]})' in appendix[0]
    assert f'Total ({graph["records"]})' in appendix[0]
    figure = ET.fromstring(re.search(r'<figure.*?</figure>', body, re.S)[0]).find('svg')
    rects, labels = figure.findall('rect'), figure.findall('text')
    pdf_builder = (ROOT / 'experiments/build-paper-pdf.sh').read_text()
    for i, row in enumerate(appendix[1:]):
        assert labels[i * 2].text == row[0] and labels[i * 2 + 1].text == row[3]
        a, b = rects[i * 2:i * 2 + 2]
        assert [float(a.attrib['width']), float(b.attrib['width'])] == [int(row[1]) * 3, int(row[2]) * 3]
        assert float(a.attrib['x']) + float(a.attrib['width']) == float(b.attrib['x'])
        assert f'/{row[0]}/{row[1]}/{row[3]}' in pdf_builder, 'PDF chart differs from source table'
    assert f'{bibliography["citation_bindings"]:,}\ncitation bindings across {bibliography["paper_identifiers"]:,} identifiers' in body
    assert inventory_section(metadata) == '# Appendix C.' + body.split('# Appendix C.', 1)[1]
    print('PASS: paper tables, graph totals, distinct neighbours, bibliography units, expanded inventory and SVG/PDF figure inputs match their immutable source cohorts.')


def regression_checks():
    metadata, body = read_manuscript()
    graph = snapshot(metadata['catalogue_snapshots']['graph'])
    # Reproduce the two observed defects: an obsolete total presented as current,
    # and a reciprocal pair counted twice as two neighbouring behaviours.
    bad = [body.replace('the 434 records contain 533 `relates_to`', 'the 434 records contain 532 `relates_to`', 1),
           body.replace('hallucination has 15', 'hallucination has 18', 1),
           body.replace('16 `opposite_of`', '17 `opposite_of`', 1)]
    for changed in bad:
        assert changed != body
        try:
            check(metadata, changed)
        except AssertionError:
            continue
        raise AssertionError('A known numerical regression passed the paper check')
    print('PASS: incorrect relation and reciprocal-neighbour counts are rejected.')


if __name__ == '__main__':
    check()
    regression_checks()
