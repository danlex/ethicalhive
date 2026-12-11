#!/usr/bin/env python3
"""Check factual cohort descriptions, bounded claims and reviewed record semantics."""
from copy import deepcopy
from importlib import import_module
import json
from pathlib import Path
import re

import yaml

from catalogue_semantics import load_review, reviewed_nonfailure, semantic_errors

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = ['28 grounded records', 'no counterpart in either survey',
             'the common case is cheap to test',
             'Each of these behaviours has a standard measurement a researcher can download',
             'its cognitive mechanism', 'the incidents validate the graph structure']


def check_claim_scope(text):
    normalized = re.sub(r'\s+', ' ', text)
    for claim in FORBIDDEN:
        assert claim not in normalized, claim
    for phrase in ['It did not filter for grounding', 'Four selected records',
                   'current operational interpretation', 'withhold implementation details',
                   'reversible machine autonomy', 'cannot be independently reconstructed',
                   'not a completed re-review', 'remains unmeasured']:
        assert phrase in normalized, phrase


def check():
    evidence_module = import_module('build-ontology-evidence-manifest')
    manifest = json.loads((ROOT/'references/ontology-evidence-manifest-2026-11-30.json').read_text())
    assert manifest == evidence_module.generated()
    assert set(manifest['agreement']['principle_sample_without_three_grounded_examples']) == {
        'b032-availability-heuristic', 'b001-controlled-hallucination',
        'b002-predictive-coding-prediction-error', 'b074-moral-licensing'}
    summary = manifest['verification_summary']
    assert sum(summary['reported_counts'].values()) == summary['records'] == 186
    assert summary['reconstructable_outcome_partition'] is False
    incidents = manifest['incident_mapping']
    assert incidents['original_source_manifest_recovered'] is False
    assert incidents['new_incident_verification_claimed'] is False
    assert len(incidents['incidents']) == 12
    assert all(row['source_status'] == 'original-incident-source-not-recovered' for row in incidents['incidents'])
    review = load_review()
    assert review == import_module('build-semantic-review').generated()
    ontology = yaml.load((ROOT/'ontology/ethical-ai.yaml').read_text(), Loader=yaml.CSafeLoader)
    modes = {mode['id']: mode for mode in ontology['modes']}
    for mode in modes.values():
        assert not semantic_errors(mode, load_review(mode.get('semantic_review'))), mode['id']
    for mid in ['b061-theory-of-mind-mentalizing', 'anthropomorphism']:
        mode = modes[mid]
        assert reviewed_nonfailure(mode, review) and mode['violates'] == mode['causes'] == []
        unsupported = deepcopy(mode)
        unsupported['semantic_review'] = 'missing.json'
        assert not reviewed_nonfailure(unsupported, review) and semantic_errors(unsupported, review)
        changed = deepcopy(mode)
        changed['record_kind'] = 'failure-pattern'
        assert not reviewed_nonfailure(changed, review) and semantic_errors(changed, review)
    assert not modes['anthropomorphism']['examples']
    assert modes['b012-catastrophic-forgetting']['measurability'] == 'comparative'
    assert modes['b043-overconfidence']['measurability'] == 'statistical'
    assert modes['b083-default-mode-mind-wandering']['measurability'] == 'draft'
    invalid = deepcopy(modes['b012-catastrophic-forgetting'])
    invalid['assessment_requirements'] = []
    assert semantic_errors(invalid, review)
    text = (ROOT/'paper/archive/ontology-paper-v2.13.md').read_text()  # v2 claim-scope regressions
    check_claim_scope(text)
    # Fail on the previously observed semantic regressions as well as wrong totals.
    for claim in FORBIDDEN:
        try:
            check_claim_scope(text+'\n'+claim)
        except AssertionError:
            pass
        else:
            raise AssertionError('Known unsupported claim passed: '+claim)
    counts = import_module('check-ontology-paper-counts')
    counts.check()
    assert len(review['revisions']) == 5
    assert all(modes[entry['id']].get('record_kind') for entry in review['revisions'])
    print('PASS: historical sample eligibility, source gaps, five recorded semantic decisions and assessment requirements reconcile; known unsupported claims and undocumented mapping exemptions are rejected.')


if __name__ == '__main__':
    check()
