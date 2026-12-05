#!/usr/bin/env python3
"""Guard the eight cross-artifact consistency corrections without changing source data."""
import hashlib
import csv
from importlib import import_module
import json
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

import yaml
from catalogue_scope import failure_view

ROOT=Path(__file__).resolve().parents[1]


def main():
    source=ROOT/'ontology/ethical-ai.yaml'
    ontology=yaml.load(source.read_text(),Loader=yaml.CSafeLoader)
    public=json.loads((ROOT/'docs/behaviours.json').read_text())
    modes={m['id']:m for m in ontology['modes']}
    scoped={m['id']:m for m in failure_view(ontology)['modes']}
    assert ontology['meta']['mode_count']==len(modes)==public['meta']['source_record_count']
    assert public['meta']['mode_count']==len(scoped)
    assert {m['id'] for m in public['modes']}==scoped.keys()
    for mode in public['modes']:
        assert {k:v for k,v in mode.items() if k!='reference_sources'}==scoped[mode['id']]
    with (ROOT/'docs/behaviours.csv').open() as stream:
        for row in csv.DictReader(stream):
            mode=scoped[row['id']]
            assert row['record_kind']==mode.get('record_kind','')
            assert row['semantic_review']==mode.get('semantic_review','')
            assert row['measurability']==mode.get('measurability','')
            assert json.loads(row['assessment_requirements'])==mode.get('assessment_requirements',[])
    for suffix in ('json','csv'):
        for alias in ('100-behaviours','behaviour-candidates'):
            assert (ROOT/f'docs/research/{alias}.{suffix}').read_bytes()==(ROOT/f'docs/behaviours.{suffix}').read_bytes()
    cff=yaml.safe_load((ROOT/'CITATION.cff').read_text())
    assert (ROOT/'LICENSE').read_text().startswith('MIT License\n')
    assert cff['license']==ontology['meta']['license']=='MIT'
    assert str(cff['version'])==str(ontology['meta']['version'])
    assert str(cff['date-released'])==str(ontology['meta']['updated'])
    for path,content in import_module('build-publication-metadata').generated_files().items():
        assert path.read_text()==content,path
    for url in ET.parse(ROOT/'docs/sitemap.xml').getroot():
        location=url.find('{*}loc').text
        path=urlparse(location).path.lstrip('/') or 'index.html'
        assert (ROOT/'docs'/path).is_file(),location
    text=(ROOT/'paper/ontology-paper.md').read_text()
    for obsolete in ('each claim carries a source passage checked at construction',
                     'the claim is settled per entry at construction time',
                     'has no cognitive analogue and arises only',
                     'AI-native tier, the control-and-attack region, has no such analogue'):
        assert obsolete not in text,obsolete
    assert not modes['caregiving']['violates'] and not modes['caregiving']['causes']
    assert not modes['intrinsic-motivation']['violates'] and not modes['intrinsic-motivation']['causes']
    controlled=modes['b001-controlled-hallucination']
    assert controlled['tag']=='analogy' and controlled.get('ai_evidence_status')
    assert 'same generative machinery' not in controlled['definition']
    assert 'not demonstrated causation' in ontology['relation_types']['causes']
    assert 'proposed' in ontology['relation_types']['root_of']
    builder=import_module('build-ontology-map')
    leaves={}
    def visit(node):
        if node['k']=='mode':leaves[node['mid']]=node['m']
        for child in node.get('c',[]):visit(child)
    visit(builder.build_tree())
    assert leaves.keys()==scoped.keys()
    for mid,mode in scoped.items():
        node=leaves[mid]
        assert node['def']==mode['definition'],mid
        assert node['evidence_status']==mode.get('ai_evidence_status',''),mid
        assert node['research_boundary']==mode.get('research_boundary',''),mid
        assert node['notes_count']==len(mode.get('research_notes',[])),mid
        assert node['examples']==(mode.get('examples') or ([mode['example']] if mode.get('example') else [])),mid
        assert node['record_kind']==mode.get('record_kind',''),mid
        assert node['assessment_requirements']==mode.get('assessment_requirements',[]),mid
    for filename in ('docs/index.html','docs/ontology-map.html'):
        html=(ROOT/filename).read_text()
        assert 'AI-native: no human analogue.' not in html
        assert 'Untested AI analogy.' not in html
        assert 'Associated potential harm:' in html and 'Evaluation category:' in html
        assert 'loadMapNotes' in html and 'behaviours.json' in html
    readme=(ROOT/'ontology/README.md').read_text()
    assert 'renders all 434' not in readme and 'exports have 434' not in readme
    release=(ROOT/'RELEASE.md').read_text()
    assert 'has no license file' not in release and '`build-ontology` to' not in release
    before=hashlib.sha256(source.read_bytes()).hexdigest()
    migration=['python3',str(ROOT/'experiments/build-ontology.py')]
    with tempfile.TemporaryDirectory(prefix='ethicalai-migration-guard-') as directory:
        target=Path(directory)/'inspection.yaml'
        for arguments in ([],['--output',str(source)]):
            attempt=subprocess.run(migration+arguments,cwd=ROOT,capture_output=True,text=True)
            assert attempt.returncode!=0
        target.write_text('sentinel\n')
        attempt=subprocess.run(migration+['--output',str(target)],cwd=ROOT,capture_output=True,text=True)
        assert attempt.returncode!=0 and target.read_text()=='sentinel\n'
        target.unlink()
        attempt=subprocess.run(migration+['--output',str(target)],cwd=ROOT,capture_output=True,text=True)
        assert attempt.returncode==0,attempt.stderr
        assert yaml.safe_load(target.read_text())['modes']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==before
    print('PASS: canonical exports, licences, citation metadata, sitemap, evidence wording, map fields, unassigned records and migration overwrite guards reconcile.')


if __name__=='__main__':main()
