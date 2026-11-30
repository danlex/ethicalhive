#!/usr/bin/env python3
"""Validate human worksheets; score only against documented human adjudication."""
import argparse
from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT/'experiments/reference-study-v1'


def load_dataset():
    data = json.loads((STUDY/'reference.json').read_text())
    from importlib import import_module
    digest = import_module('build-reference-study').digest
    expected = data['sha256']
    assert digest({k: v for k, v in data.items() if k != 'sha256'}) == expected, 'Dataset hash mismatch'
    return data


def validate_rows(rows, data, complete=False):
    ids = {c['id'] for c in data['cases']}; labels = {c['id'] for c in data['cards']}
    seen = set()
    for r in rows:
        cid = r.get('case_id'); assert cid in ids and cid not in seen, 'Unknown or duplicate case'
        seen.add(cid)
        selected = set(filter(None, r.get('labels_pipe', '').split('|')))
        assert selected <= labels, 'Unknown label'
        assert r.get('decision') in {'labels', 'abstain', 'no-suitable-label'}, 'Missing decision'
        assert bool(selected) == (r['decision'] == 'labels'), 'Decision conflicts with selected labels'
        assert r.get('source_support') in data['codebook']['support_options'], 'Missing source support judgment'
        confidence = float(r.get('confidence', '')); assert 0 <= confidence <= 100, 'Confidence out of range'
        assert r.get('reviewer_pseudonym', '').strip() and r.get('rationale', '').strip(), 'Reviewer and rationale required'
        claims = set(filter(None, r.get('evidence_claim_ids_pipe', '').split('|')))
        assert claims <= {'claim-'+mid for mid in labels}, 'Unknown evidence claim'
        if selected:
            assert {'claim-'+mid for mid in selected} <= claims, 'Each selected label needs its claim locator; add passage reasoning in rationale'
        if r.get('dataset_sha256'):
            assert r['dataset_sha256'] == data['sha256'], 'Annotation dataset hash mismatch'
        if r.get('active_ms') not in (None, ''):
            elapsed = float(r['active_ms'])
            assert math.isfinite(elapsed) and elapsed >= 0, 'Timing must be finite and nonnegative'
    if complete:
        assert seen == ids, 'Complete annotation required'
    assert len({r['reviewer_pseudonym'] for r in rows}) == 1, 'One reviewer per worksheet'
    return rows


def read_rows(path, data, complete=False):
    path = Path(path)
    if path.suffix == '.json':
        session = json.loads(path.read_text())
        assert session['dataset_sha256'] == data['sha256'], 'Session dataset hash mismatch'
        rows = [{**r, 'reviewer_pseudonym': session['participant'], 'labels_pipe': '|'.join(r['labels']),
                 'evidence_claim_ids_pipe': '|'.join(r['evidence_claim_ids'])} for r in session['responses']]
    else:
        rows = list(csv.DictReader(path.open()))
        for r in rows:
            r.setdefault('reviewer_pseudonym', r.get('participant', ''))
    return validate_rows(rows, data, complete)


def score(rows, reference, data, reference_dir):
    assert reference.get('status') == 'human-adjudicated', 'Independent human adjudication is pending; author proposals cannot be scored as gold'
    assert reference.get('dataset_sha256') == data['sha256'], 'Reference dataset hash mismatch'
    annotations = reference.get('independent_human_annotations', [])
    assert len(annotations) >= 2, 'At least two retained independent human worksheets required'
    people = set()
    for item in annotations:
        assert item.get('human_attested') is True and item.get('independent_unexposed_attested') is True, 'Document human provenance and lack of exposure to author proposals'
        path = Path(reference_dir)/item['path']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'], 'Human worksheet hash mismatch'
        judged = read_rows(path, data, complete=True)
        who = judged[0]['reviewer_pseudonym']; assert who == item['reviewer_pseudonym'] and who not in people, 'Distinct consistent human reviewers required'
        people.add(who)
    assert reference.get('adjudicator_pseudonym') and reference['adjudicator_pseudonym'] not in people, 'Separate adjudicator required'
    assert reference.get('human_adjudicator_attested') is True and reference.get('disagreements_retained') is True, 'Human adjudication and retained disagreements required'
    refs = {r['case_id']: r for r in reference.get('cases', [])}
    assert len(refs) == len(data['cases']) and set(refs) == {c['id'] for c in data['cases']}, 'Document every case, including unresolved cases'
    valid_labels = {c['id'] for c in data['cards']}
    for r in refs.values():
        assert r.get('rationale') and r.get('evidence'), 'Adjudication needs rationale and evidence locators'
        assert r.get('status') in {'resolved', 'unresolved'}, 'Explicit resolution status required'
        if r['status'] == 'resolved':
            assert r.get('decision') in {'labels', 'no-suitable-label', 'abstain'}, 'Unknown reference decision'
            assert set(r.get('labels', [])) <= valid_labels, 'Unknown reference labels'
            assert bool(r.get('labels')) == (r['decision'] == 'labels'), 'Reference decision/label conflict'
    results = []; excluded = []
    for r in rows:
        ref = refs[r['case_id']]
        if ref['status'] == 'unresolved': excluded.append(r['case_id']); continue
        got = set(filter(None, r['labels_pipe'].split('|'))); expected = set(ref.get('labels', []))
        results.append({'case_id': r['case_id'], 'interface': r.get('interface', 'worksheet'),
                        'exact': r['decision'] == ref['decision'] and got == expected,
                        'extra_labels': len(got-expected), 'missed_labels': len(expected-got),
                        'active_ms': float(r['active_ms']) if r.get('active_ms') not in (None, '') else None})
    groups = defaultdict(list)
    for r in results: groups[r['interface']].append(r)
    return {'scope': 'Descriptive case-set comparison only. Human independence is attested, not proven by software. No population CI or causal interface effect.',
            'expected_cases': len(data['cases']), 'submitted_cases': len(rows),
            'missing_case_ids': sorted({c['id'] for c in data['cases']}-{r['case_id'] for r in rows}),
            'resolved_scored_cases': len(results), 'unresolved_excluded': excluded,
            'by_interface': {ui: {'n': len(rs), 'exact': sum(r['exact'] for r in rs),
                                  'extra_labels': sum(r['extra_labels'] for r in rs), 'missed_labels': sum(r['missed_labels'] for r in rs),
                                  'timing_observed_n': sum(r['active_ms'] is not None for r in rs),
                                  'timing_missing_n': sum(r['active_ms'] is None for r in rs),
                                  'median_active_ms': median([r['active_ms'] for r in rs if r['active_ms'] is not None]) if any(r['active_ms'] is not None for r in rs) else None} for ui, rs in groups.items()},
            'cases': results}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('validate-kit')
    p = sub.add_parser('validate-annotations'); p.add_argument('annotations'); p.add_argument('--complete', action='store_true')
    p = sub.add_parser('score'); p.add_argument('annotations'); p.add_argument('--reference', required=True)
    args = parser.parse_args()
    try:
        data = load_dataset()
        if args.command == 'validate-kit':
            assert len(data['cards']) == 12 and len(data['cases']) == 16
            manifest = json.loads((STUDY/'manifest.json').read_text())
            assert manifest['human_participants'] == manifest['adjudicated_cases'] == 0
            print('PASS: frozen development kit; independent human annotations and adjudication pending.')
        elif args.command == 'validate-annotations':
            rows = read_rows(args.annotations, data, args.complete); print(f'PASS: {len(rows)} annotation rows; this validates format, not human provenance or correctness.')
        else:
            rows = read_rows(args.annotations, data)
            reference = json.loads(Path(args.reference).read_text())
            print(json.dumps(score(rows, reference, data, Path(args.reference).parent), indent=2))
    except (AssertionError, KeyError, ValueError, OSError) as exc:
        raise SystemExit('Cannot proceed: '+str(exc)) from exc
