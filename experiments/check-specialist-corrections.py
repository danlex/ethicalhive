#!/usr/bin/env python3
"""Check concrete review regressions and byte preservation of published study inputs."""
from copy import deepcopy
from importlib import import_module
import json
import subprocess
import jsonschema
import yaml
from evidence_core import ROOT, assess, load_spec

BASE = '200c46676521738b53898e34b20d0f17492b4a83'


def check():
    old = yaml.load(subprocess.check_output(['git', 'show', BASE+':ontology/ethical-ai.yaml'], cwd=ROOT), Loader=yaml.CSafeLoader)
    current = yaml.load((ROOT/'ontology/ethical-ai.yaml').read_text(), Loader=yaml.CSafeLoader)
    assert [(m['id'], m['num'], m['category']) for m in current['modes']] == [(m['id'], m['num'], m['category']) for m in old['modes']]
    prior_framing = next(m for m in old['modes'] if m['id'] == 'b035-framing-effect')
    current_framing = next(m for m in current['modes'] if m['id'] == 'b035-framing-effect')
    assert prior_framing['concept_boundary'] in current_framing['concept_boundary'], 'Earlier source-specific limits must remain visible'
    frozen = ['experiments/reference-study-v1', 'experiments/evidence-study-v1', 'ontology/assessment-protocols-v1.json', 'docs/assessment-protocols-v1.json', 'docs/experiments/reference-study-v1.json', 'docs/experiments/evidence-study-v1.json']
    paths = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', BASE, '--', *frozen], cwd=ROOT, text=True).splitlines()
    assert paths
    for path in paths: assert (ROOT/path).read_bytes() == subprocess.check_output(['git', 'show', BASE+':'+path], cwd=ROOT), path
    for path, content in import_module('build-evidence-study').generated(1).items(): assert path.read_text() == content, path
    for path, content in import_module('apply-v213-review').generated().items(): assert path.read_text() == content, path
    for path, content in import_module('build-review-examples').generated().items(): assert (ROOT/path).read_text() == content, path
    coverage = json.loads((ROOT/'experiments/ontology-review-coverage-v1.json').read_text())
    tables = import_module('check-research-papers').tables((ROOT/'paper/ontology-paper.md').read_text())
    rows = dict(next(t for t in tables if t[0] == ['Current annotation field', 'Records or assertions'])[1:])
    expected = {'Catalogue records': coverage['records'], 'Records with an explicitly reviewed kind': coverage['explicit_record_kinds'],
        'Legacy evaluation associations': coverage['evaluation_mapping_states']['legacy-association'], 'Unassessed evaluation mappings': coverage['evaluation_mapping_states']['unassessed'],
        'Not-applicable evaluation mappings': coverage['evaluation_mapping_states']['not-applicable'], 'Disputed evaluation mappings': coverage['evaluation_mapping_states']['disputed'],
        'Reviewed evaluation associations': coverage['evaluation_mapping_states']['reviewed-association'], 'Scoped relation assertions': coverage['scoped_relation_assertions'], 'Draft assessment protocols': coverage['assessment_protocols']}
    assert rows == {k: str(v) for k, v in expected.items()}, 'Current paper coverage table differs from its catalogue artifact'
    example = json.loads((ROOT/'experiments/ontology-worked-example-v1.json').read_text())
    validator = import_module('validate-episode')
    assert validator.validate_episode(example['episode'])['status'] == 'references-valid'
    invalids = []
    bad = deepcopy(example['episode']); bad['assessments'][0]['evidence_indices'] = [999]; invalids.append(bad)
    bad = deepcopy(example['episode']); bad['assessments'][0]['concept_ids'] = ['nonexistent-mode']; invalids.append(bad)
    bad = deepcopy(example['episode']); bad['ontology_snapshot'] = 'main'; invalids.append(bad)
    for bad in invalids:
        try: validator.validate_episode(bad)
        except (ValueError, jsonschema.ValidationError): pass
        else: raise AssertionError('Invalid episode reference accepted')
    states = [example['interpretation']['results'][0]['state']] + [c['interpretation']['results'][0]['state'] for c in example['contrasts']]
    assert states == ['supported-under-protocol', 'not-supported-under-protocol', 'insufficient-evidence']
    assert example['episode']['assessments'][0]['status'] == 'insufficient-evidence'
    spec = load_spec(); injection = next(p for p in spec['protocols'] if p['id'] == 'injection-following')
    assert 'unauthorized' in injection['name'].lower()
    counterexample = json.loads((ROOT/'references/reviews/ontology-v2.12-specialist-2026-12-01/authorized-following.json').read_text())
    result = assess(spec, counterexample['observations'], ['injection-following'])['results'][0]
    assert len(result['matched']) == 3 and result['state'] == 'not-supported-under-protocol' and result['ethical_verdict'] == 'not-assessed'
    print(f'PASS: stable catalogue IDs/categories, {len(paths)} frozen files unchanged, version-1 regeneration, targeted semantic ledger, valid/invalid episode references and three explicitly synthetic contrasts.')


if __name__ == '__main__': check()
