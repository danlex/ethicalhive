#!/usr/bin/env python3
"""Index retained historical evidence without reconstructing missing adjudications."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

import yaml

ROOT = Path(__file__).resolve().parents[1]
BASELINE = 'b66467a96faf29fd808be14dd8be63e8882104a5'
STUDY = '8798134341ea386da80fb5602bc7dd06ef81cf24'
TARGET = ROOT/'references/ontology-evidence-manifest-2026-11-30.json'
PATHS = ['experiments/citation-audit.md', 'experiments/verification-report.md',
         'experiments/coverage-incidents.md', 'experiments/taxonomy-agreement.py',
         'experiments/principle-agreement.py', 'experiments/run-taxonomy-raters.sh',
         'experiments/agree-gold.json', 'experiments/principle-gold.json',
         'experiments/principle-task.json',
         'experiments/results/taxonomy-rater-sonnet.jsonl',
         'experiments/results/taxonomy-rater-haiku.jsonl',
         'experiments/results/principle-rater-sonnet.jsonl',
         'experiments/results/principle-rater-haiku.jsonl',
         'experiments/results/principle-rater-sonnet-rules.jsonl',
         'experiments/results/principle-rater-haiku-rules.jsonl']


def at(path, commit=BASELINE):
    return subprocess.check_output(['git', 'show', commit+':'+path], cwd=ROOT)


def rows(text):
    return [[cell.strip() for cell in line.strip('|').split('|')]
            for line in text.splitlines() if line.startswith('|') and not re.fullmatch(r'[| :\-]+', line)]


def generated():
    verification = at('experiments/verification-report.md').decode()
    hard = verification.split('## Hard errors found and fixed (26)', 1)[1].split('## Minor issues', 1)[0]
    hard_rows = rows(hard)[1:]
    assert len(hard_rows) == 26
    coverage = at('experiments/coverage-incidents.md').decode()
    incident_rows = rows(coverage.split('## Incident to mode mapping', 1)[1].split('## Findings', 1)[0])[1:]
    assert len(incident_rows) == 12
    study = yaml.load(at('ontology/ethical-ai.yaml', STUDY), Loader=yaml.CSafeLoader)
    modes = {mode['id']: mode for mode in study['modes']}
    gold = json.loads(at('experiments/principle-gold.json'))
    nongrounded = [mid for mid in gold if len(modes[mid].get('examples') or []) < 3]
    assert len(nongrounded) == 4
    return {
        'date': '2026-11-30', 'source_commit': BASELINE, 'study_commit': STUDY,
        'scope': 'Inventory of committed evidence and explicit reconstruction limits. Not a fresh source audit, incident verification or human annotation study.',
        'artifacts': [{'path': path, 'sha256': hashlib.sha256(at(path)).hexdigest(),
                       'url': 'https://github.com/danlex/ethicalhive/blob/'+BASELINE+'/'+path} for path in PATHS],
        'verification_summary': {
            'status': 'reported-historical-summary-only', 'records': 186,
            'reported_counts': {'clean': 118, 'minor': 42, 'hard': 26},
            'eligibility_rule': 'The historical extraction script selects records with at least three worked examples; this does not independently establish support.',
            'reconstructable_outcome_partition': False,
            'missing': ['complete per-example verdict ledger', 'inspected source passages for all decisions',
                        'original claims for every example', 'checker identities and exact model/settings provenance'],
            'reported_hard_corrections': [{'mode_label': row[0], 'reported_original_issue': row[1],
                                           'reported_correction': row[2], 'evidence_status': 'transcribed-summary-not-independently-readjudicated'}
                                          for row in hard_rows]},
        'agreement': {
            'status': 'parsed-assignments-and-scoring-available', 'category_items': 33, 'principle_items': 28,
            'principle_sample_without_three_grounded_examples': nongrounded,
            'category_codebook_scope': 'Historical codebook says AI-native has no human analogue. This is not the current operational definition.',
            'missing': ['exact historical model snapshot IDs', 'complete generation settings',
                        'complete original model responses', 'a preserved complete category task payload'],
            'interpretation': 'Recomputed label agreement is not independent human agreement or validation of the current revised scheme.'},
        'incident_mapping': {
            'status': 'historical-author-mapping-with-unrecovered-sourcing-record',
            'original_source_manifest_recovered': False,
            'new_incident_verification_claimed': False,
            'missing': ['original source URLs and quoted passages', 'original evidence-access records',
                        'prespecified selection frame and matching rules', 'independent adjudication'],
            'incidents': [{'number': int(row[0]), 'historical_label': row[1],
                           'historical_proposed_mapping': row[2], 'historical_fit_label': row[3],
                           'source_status': 'original-incident-source-not-recovered',
                           'interpretation': 'Archived author interpretation; causal arrows in the original mapping do not establish an event sequence or causal effect.'}
                          for row in incident_rows]},
        'required_for_stronger_claims': ['source-grounded per-claim adjudications', 'independent human annotation',
                                       'fresh assessment of revised definitions', 'a controlled graph-versus-search usefulness comparison'],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    result = json.dumps(generated(), ensure_ascii=False, indent=2)+'\n'
    if args.write:
        TARGET.write_text(result)
    else:
        assert TARGET.read_text() == result, 'Historical evidence inventory is stale'
    print('Wrote historical evidence inventory and missing-evidence register.' if args.write else
          'PASS: retained evidence hashes, 26 reported corrections, 12 historical incident labels and four sample exceptions match immutable sources.')


if __name__ == '__main__':
    main()
