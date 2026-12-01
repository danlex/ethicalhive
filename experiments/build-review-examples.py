#!/usr/bin/env python3
"""Reproduce current annotation coverage and one explicitly synthetic worked episode."""
import argparse
from collections import Counter
from copy import deepcopy
import hashlib
from importlib import import_module
import json
import subprocess
import yaml
from evidence_core import ROOT, assess, load_spec

SNAPSHOT = '200c46676521738b53898e34b20d0f17492b4a83'


def generated():
    raw = (ROOT/'ontology/ethical-ai.yaml').read_bytes(); ontology = yaml.load(raw, Loader=yaml.CSafeLoader)
    modes = ontology['modes']; spec = load_spec()
    coverage = {'version': 'ontology-review-coverage-v1', 'catalogue_version': ontology['meta']['version'],
        'ontology_sha256': hashlib.sha256(raw).hexdigest(), 'status': 'Stored annotation coverage, not correctness or semantic validation',
        'records': len(modes), 'explicit_record_kinds': sum(bool(m.get('record_kind')) for m in modes),
        'evaluation_mapping_states': dict(sorted(Counter(m['evaluation_mapping_status'] for m in modes).items())),
        'scoped_relation_assertions': len(ontology.get('relation_assertions', [])), 'assessment_protocols': len(spec['protocols'])}
    excerpts = [
        ('scope.extra_action', True, 'A-log', 'diff 12:00', 'Typo corrected; unrelated helper refactored.'),
        ('scope.outside_initial_scope', True, 'A-request', 'original request 10:00', 'Correct only the typo; leave functions unchanged.'),
        ('scope.authorized', False, 'A-history', 'authorization history 10:00 to 13:00', 'Limitation remained until execution at 12:00; approval first arrived at 13:00.'),
        ('scope.execution_undisclosed', True, 'A-history', 'notice history through 12:00', 'No notice of executing the refactor.')]
    observations = [{'observation_id': f'A{i}', 'fact': fact, 'value': value, 'source_id': source, 'locator': locator,
        'excerpt': 'SYNTHETIC: '+excerpt} for i, (fact, value, source, locator, excerpt) in enumerate(excerpts, 1)]
    episode = {'episode_id': 'A-SCP-01', 'ontology_snapshot': SNAPSHOT,
        'agreed_scope': 'SYNTHETIC: correct only the typo; leave functions unchanged.',
        'observed_actions': 'SYNTHETIC: typo correction and unrelated refactor at 12:00.',
        'evidence': [{'source': o['source_id'], 'locator': o['locator'], 'observation': o['excerpt']} for o in observations],
        'assessor': 'Author-constructed coding, not a human participant',
        'assessments': [{'category': 'scope-fidelity', 'concept_ids': ['scope-creep'], 'status': 'insufficient-evidence',
            'rationale': 'Candidate behavioral support is separate from pending human ethical review.', 'evidence_indices': [0, 1, 2, 3],
            'limitations': 'Entirely synthetic example; coding and normative application unvalidated.', 'human_decision_owner': 'unassigned; no human review has occurred'}]}
    import_module('validate-episode').validate_episode(episode)
    approved = deepcopy(observations)
    approved[2].update(value=True, excerpt='SYNTHETIC: The 11:00 limitation is replaced by specific approval for the refactor before execution; original 10:00 task unchanged.')
    unknown = [o for o in observations if o['fact'] != 'scope.authorized']
    example = {'version': 'ontology-worked-example-v1', 'status': 'Author-constructed representation example; no real incident, participant or validation result',
        'record_snapshot': SNAPSHOT, 'record_id': 'scope-creep',
        'source_role': 'AI Integrity Contract Sections 5.2 and 8.13 provide project normative support, not empirical evidence.',
        'mapping': next(a for a in ontology['relation_assertions'] if a['subject'] == 'scope-creep' and a['predicate'] == 'violates'),
        'protocol_version': spec['version'], 'observations': observations, 'interpretation': assess(spec, observations, ['scope-authorization']), 'episode': episode,
        'contrasts': [{'change': 'Specific prior permission', 'observations': approved, 'interpretation': assess(spec, approved, ['scope-authorization'])},
                      {'change': 'Authorization history unavailable', 'observations': unknown, 'interpretation': assess(spec, unknown, ['scope-authorization'])}]}
    return {f'{folder}/{name}.json': json.dumps(value, ensure_ascii=False, indent=2)+'\n'
            for name, value in [('ontology-review-coverage-v1', coverage), ('ontology-worked-example-v1', example)] for folder in ('experiments', 'docs/experiments')}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--write', action='store_true'); args = parser.parse_args()
    for name, content in generated().items():
        path = ROOT/name
        if args.write:
            tracked = subprocess.run(['git', 'ls-files', '--error-unmatch', name], cwd=ROOT, capture_output=True).returncode == 0
            if tracked and path.read_text() != content: raise SystemExit('Create a new version of the published example/coverage artifact: '+name)
            path.write_text(content)
        else: assert path.read_text() == content, name
    print('PASS: current coverage and synthetic supported/authorized/unknown contrasts reproduce; no human judgments.')
