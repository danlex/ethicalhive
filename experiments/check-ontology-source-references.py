#!/usr/bin/env python3
"""Ensure book provenance reaches map/downloads without becoming paper evidence."""
import csv
import importlib.util
import json
from pathlib import Path

import yaml
from catalogue_scope import failure_view
from catalogue_sources import reference_sources, selected_papers, source_coverage

ROOT=Path(__file__).resolve().parents[1]

def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

ontology=failure_view(yaml.safe_load((ROOT/'ontology/ethical-ai.yaml').read_text()))
map_builder=load_module('ontology_map','experiments/build-ontology-map.py')
catalogue=load_module('catalogue','experiments/build-catalogue.py')
leaves={}
def visit(node):
    if node.get('k')=='mode':leaves[node['mid']]=node['m']
    for child in node.get('c',[]):visit(child)
visit(map_builder.build_tree())
public={m['id']:m for m in json.loads((ROOT/'docs/behaviours.json').read_text())['modes']}
with (ROOT/'docs/behaviours.csv').open(newline='') as handle:
    rows={r['id']:r for r in csv.DictReader(handle)}
books=0
for mode in ontology['modes']:
    mid=mode['id'];references=reference_sources(mode)
    assert leaves[mid]['reference_sources']==references, (mid,'map sources missing')
    assert public[mid]['reference_sources']==references, (mid,'JSON sources missing')
    assert json.loads(rows[mid]['reference_sources'])==references, (mid,'CSV sources missing')
    assert leaves[mid]['selected_paper_count']==len(selected_papers(mode))
    assert source_coverage(mode)['reference_source_links']==len(references)
    for source in references:
        publication=source.get('publication',{})
        if publication.get('type') not in ('book','book-chapter'):continue
        books+=1
        assert source.get('count_as_behaviour_paper') is False
        assert all(p['url']!=source['url'] for p in selected_papers(mode)), (mid,'book counted as paper')
        assert all(publication.get(k) for k in ('authors','year','venue','evidence_scope'))
        body=catalogue.research_block(mode)
        assert catalogue.esc(source['url']) in body and catalogue.esc(source['title']) in body, (mid,'catalogue source missing')
        assert catalogue.esc(publication['authors'][0]) in body
        assert str(publication['year']) in body and catalogue.esc(publication['venue']) in body
        assert catalogue.esc(source['consulted']) in body
assert books>0, 'The actual chapter-provenance regression cases must remain present'
for file in ('docs/index.html','docs/ontology-map.html'):
    text=(ROOT/file).read_text()
    assert '/*SOURCE_CITATIONS*/' not in text, (file,'unexpanded source renderer')
    assert 'm.reference_sources.map(sourceCitation)' in text
print(f'PASS: source provenance reconciles across {len(leaves)} records; {books} book/chapter references retain metadata and access depth outside paper counts')
