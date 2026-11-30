#!/usr/bin/env python3
"""Illustrate review questions over frozen data; these are representation checks, not a study."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import yaml

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = '306c4c02d506bdf22872cc3db831031535ccee57'
OUT = ROOT/'experiments/ontology-review-queries-v1.json'
PUBLIC = ROOT/'docs/experiments/ontology-review-queries-v1.json'


def generated():
    def blob(path):
        return subprocess.check_output(['git', 'show', SNAPSHOT+':'+path], cwd=ROOT)
    raw = blob('ontology/ethical-ai.yaml')
    schema_raw = blob('ontology/episode-assessment.schema.json')
    ontology = yaml.load(raw, Loader=yaml.CSafeLoader)
    modes = {m['id']: m for m in ontology['modes']}
    schema = json.loads(schema_raw)
    predictive = modes['b002-predictive-coding-prediction-error']
    context = next(s for s in predictive['definition_sources'] if s['id'] == 'lossy-horizon-context')
    citation_ids = [p['id'] for p in predictive['selected_papers']]
    assert context['count_as_behaviour_paper'] is False
    assert 'arxiv:2510.22207' not in citation_ids
    example_modes = [modes[mid] for mid in ['b002-predictive-coding-prediction-error', 'b083-default-mode-mind-wandering', 'scope-creep']]
    assert [m['evaluation_mapping_status'] for m in example_modes] == ['not-applicable', 'disputed', 'reviewed-association']
    assert all(m.get('mapping_rationale') for m in example_modes)
    assessment = schema['properties']['assessments']['items']
    assert {'agreed_scope', 'observed_actions', 'evidence', 'assessor', 'assessments'} <= set(schema['required'])
    assert {'rationale', 'evidence_indices', 'limitations', 'human_decision_owner'} <= set(assessment['required'])
    assert schema['properties']['evidence']['minItems'] == 1
    return {
        'version': 'ontology-review-queries-v1', 'snapshot_commit': SNAPSHOT,
        'scope': 'Author-selected representation examples, not held-out evaluation, human annotation, automatic breach detection or evidence of improved auditing.',
        'input_sha256': {'ontology/ethical-ai.yaml': hashlib.sha256(raw).hexdigest(),
                         'ontology/episode-assessment.schema.json': hashlib.sha256(schema_raw).hexdigest()},
        'queries': [
            {'id': 'Q1', 'question': 'Is the lossy-compression source a selected behaviour citation or a contextual reference?',
             'record': predictive['id'], 'answer': {'context_reference_id': context['id'], 'context_url': context['url'],
                        'counts_as_behaviour_paper': context['count_as_behaviour_paper'], 'selected_paper_ids': citation_ids,
                        'inspected_claim_roles': [{k: p[k] for k in ('id', 'support_role', 'claim_locator', 'consulted')} for p in predictive['selected_papers']]},
             'limit': 'The query retrieves stored source-role decisions; it does not independently verify the cited findings.'},
            {'id': 'Q2', 'question': 'Which concept-level evaluation mappings are retained, disputed or explicitly not applicable?',
             'answer': [{k: m[k] for k in ('id', 'evaluation_mapping_status', 'violates', 'harm_mapping_status', 'causes', 'mapping_rationale')} for m in example_modes],
             'limit': 'Review state and rationale are curatorial annotations, not judgments about an observed episode.'},
            {'id': 'Q3', 'question': 'What documentation does the episode schema require beyond a concept label?',
             'answer': {'required_episode_fields': schema['required'], 'required_assessment_fields': assessment['required'],
                        'minimum_evidence_items': schema['properties']['evidence']['minItems'],
                        'allowed_judgment_states': assessment['properties']['status']['enum']},
             'limit': 'Required fields specify documentation. Schema conformity cannot establish that an observation is true or a judgment justified.'}
        ]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Write or verify the frozen example output')
    parser.add_argument('--check', action='store_true', help='Check the committed output against pinned inputs')
    args = parser.parse_args()
    data = generated(); text = json.dumps(data, ensure_ascii=False, indent=2)+'\n'
    if args.write:
        for path in (OUT, PUBLIC):
            if path.exists() and path.read_text() != text:
                raise SystemExit('Refusing to overwrite an existing frozen example; create a new version')
            path.write_text(text)
    elif not args.check:
        print(text, end='')
    if args.check:
        assert OUT.read_text() == text, 'Frozen representation-query output differs'
        assert PUBLIC.read_text() == text, 'Public representation-query output differs'
        print('PASS: three review questions reproduce from the pinned v1.5 ontology/schema; no human or comparative result is claimed.')
