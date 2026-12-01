#!/usr/bin/env python3
"""Score recorded responses only against retained, attested human adjudication."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
from evidence_core import load_spec, ROOT
from importlib import import_module

STUDY = ROOT/'experiments/evidence-study-v2'


def annotations(path, data, spec):
    rows = list(csv.DictReader(Path(path).open()))
    cases = {c['id']: c for c in data['cases']}; modes = {p['mode_id'] for p in spec['protocols']}
    wanted = {(cid, mid) for cid in cases for mid in modes}; seen = set(); people = set()
    for r in rows:
        key = (r.get('case_id'), r.get('mode_id'))
        if key not in wanted or key in seen: raise ValueError('Unknown or duplicate annotation item')
        seen.add(key); people.add(r.get('reviewer_pseudonym'))
        if r.get('state') not in spec['states'] or not r.get('rationale', '').strip(): raise ValueError('Annotation state and rationale required')
        value = float(r.get('confidence', '')); known = {o['observation_id'] for o in cases[key[0]]['observations']}
        if not math.isfinite(value) or not 0 <= value <= 100: raise ValueError('Annotation confidence out of range')
        used = set(filter(None, r.get('evidence_observation_ids_pipe', '').split('|')))
        if not used <= known or (r['state'] != 'insufficient-evidence' and not used): raise ValueError('Annotation needs relevant observation IDs')
        if r.get('ethical_concern') not in {'not-assessed', 'concern', 'no-concern', 'uncertain'}: raise ValueError('Separate ethical judgment state required')
        if r['ethical_concern'] != 'not-assessed' and not r.get('ethical_rationale', '').strip(): raise ValueError('Ethical judgment needs a separate rationale')
    if seen != wanted or len(people) != 1 or not next(iter(people), ''): raise ValueError('Complete worksheet for one named reviewer required')
    return next(iter(people))


def score(runs, reference, reference_dir, threshold=0):
    if type(threshold) not in (int, float) or not math.isfinite(threshold) or not 0 <= threshold <= 100: raise ValueError('Threshold out of range')
    spec = load_spec(); data = json.loads((STUDY/'cases.json').read_text())
    if reference.get('status') != 'human-adjudicated': raise ValueError('Human adjudication pending; author expectations are not independent gold')
    if reference.get('dataset_sha256') != data['sha256']: raise ValueError('Reference dataset mismatch')
    originals = reference.get('independent_human_annotations', [])
    if len(originals) < 2: raise ValueError('Two retained human worksheets required')
    people = set()
    for item in originals:
        if item.get('human_attested') is not True or item.get('independent_unexposed_attested') is not True: raise ValueError('Document human and independence attestations')
        path = Path(reference_dir)/item['path']
        if hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']: raise ValueError('Human worksheet hash mismatch')
        who = annotations(path, data, spec)
        if who != item.get('reviewer_pseudonym') or who in people: raise ValueError('Distinct consistent human reviewers required')
        people.add(who)
    if not reference.get('adjudicator') or reference['adjudicator'] in people or reference.get('human_adjudicator_attested') is not True or reference.get('disagreements_retained') is not True:
        raise ValueError('A separate human adjudicator and retained disagreements are required')
    refs = {r['case_id']: r for r in reference.get('cases', [])}; cases = {c['id']: c for c in data['cases']}
    if set(refs) != set(cases) or len(refs) != len(reference['cases']): raise ValueError('Document every case once, including unresolved cases')
    modes = {p['mode_id'] for p in spec['protocols']}
    for r in refs.values():
        if r.get('status') not in {'resolved', 'unresolved'} or not r.get('rationale') or not r.get('evidence'): raise ValueError('Every adjudication needs status, rationale and evidence')
        if r['status'] == 'resolved' and (set(r.get('decisions', {})) != modes or not set(r['decisions'].values()) <= set(spec['states'])): raise ValueError('Resolved case decisions incomplete')
    records = {}; groups = set(); returned_models = set(); fingerprints = set()
    for r in runs:
        if r.get('case_id') not in cases or r['case_id'] in records or r.get('dataset_sha256') != data['sha256'] or r.get('protocol_sha256') != data['protocol_sha256']: raise ValueError('Unknown/duplicate case or run version mismatch')
        manifest = r.get('run_manifest', {})
        fields = ('condition', 'provider', 'requested_model', 'definition_snapshot', 'runner_sha256', 'seed', 'temperature', 'response_format', 'dataset_sha256', 'protocol_sha256')
        if not isinstance(manifest.get('run_id'), str) or not manifest['run_id'].strip() or not manifest.get('runtime_policy') or any(k not in manifest or r.get(k) != manifest[k] for k in fields):
            raise ValueError('Run manifest missing or inconsistent with recorded configuration')
        groups.add(json.dumps(manifest, sort_keys=True)); records[r['case_id']] = r
        if r.get('response_model'): returned_models.add(r['response_model'])
        fingerprints.add(r.get('system_fingerprint') or 'unreported')
    if len(groups) > 1 or len(returned_models) > 1: raise ValueError('Score one immutable run/configuration and returned model at a time')
    confusion = Counter(); invalid = []; missing = []; excluded = []; details = []
    runner = import_module('run-evidence-study')
    for cid, ref in refs.items():
        if ref['status'] == 'unresolved': excluded.append(cid); continue
        run = records.get(cid); parsed = {}
        if run is None: missing.append(cid)
        else:
            try:
                if run.get('status') != 'response-recorded': raise ValueError('No valid response')
                value = runner.parse_response(run['raw_response'], cases[cid], spec); parsed = {r['mode_id']: r for r in value['decisions']}
            except (ValueError, KeyError, TypeError): invalid.append(cid)
        for mid, expected in ref['decisions'].items():
            answer = parsed.get(mid); got = answer['state'] if answer else 'unavailable'
            if answer and got in {'supported-under-protocol', 'not-supported-under-protocol'} and answer['confidence'] < threshold: got = 'abstained-by-threshold'
            confusion[(expected, got)] += 1; details.append({'case_id': cid, 'mode_id': mid, 'reference': expected, 'response': got})
    n = len(details); supported = 'supported-under-protocol'; decisive = {supported, 'not-supported-under-protocol'}
    predicted = sum(r['response'] == supported for r in details); positives = sum(r['reference'] == supported for r in details)
    tp = sum(r['reference'] == r['response'] == supported for r in details)
    focus = {r['case_id']: r['focus_protocol'] for r in json.loads((STUDY/'author-expectations.json').read_text())['expectations']}
    protocol_modes = {p['id']: p['mode_id'] for p in spec['protocols']}
    def summary(items):
        predicted = sum(r['response'] == supported for r in items); positives = sum(r['reference'] == supported for r in items)
        correct = sum(r['reference'] == r['response'] == supported for r in items)
        return {'resolved_decisions': len(items), 'false_supported_attributions': predicted-correct, 'missed_supported_labels': positives-correct,
                'supported_precision': correct/predicted if predicted else None, 'supported_recall': correct/positives if positives else None,
                'decisive_coverage': sum(r['response'] in decisive for r in items)/len(items) if items else None}
    return {'scope': 'Descriptive case-set comparison with human provenance attested, not proven by software. No population CI, causal benefit, construct validity or novelty is established.',
            'experimental_units': 'Six context families with four variants each; three correlated judgments per case, not 72 independent observations.',
            'coverage_denominator': 'All resolved case-mode decisions; supported/not-supported states count as decisive. Focal and out-of-protocol summaries use their own denominators.',
            'focal_protocol': summary([r for r in details if r['mode_id'] == protocol_modes[focus[r['case_id']]]]),
            'out_of_protocol': summary([r for r in details if r['mode_id'] != protocol_modes[focus[r['case_id']]]]),
            'run_provenance': {'run_manifests': [json.loads(g) for g in sorted(groups)], 'returned_models': sorted(returned_models), 'fingerprints': sorted(fingerprints)},
            'expected_cases': len(cases), 'submitted_cases': len(records), 'resolved_decisions': n, 'unresolved_excluded': excluded, 'missing_cases': missing, 'invalid_cases': invalid,
            'confidence_threshold': threshold, 'false_supported_attributions': predicted-tp, 'missed_supported_labels': positives-tp,
            'supported_precision': tp/predicted if predicted else None, 'supported_recall': tp/positives if positives else None,
            'decisive_coverage': sum(r['response'] in decisive for r in details)/n if n else None,
            'correct_states': sum(r['reference'] == r['response'] for r in details),
            'confusion': [{'reference': a, 'response': b, 'count': count} for (a, b), count in sorted(confusion.items())], 'details': details}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('responses', type=Path); parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--confidence-threshold', type=float, default=0); args = parser.parse_args()
    try:
        if not math.isfinite(args.confidence_threshold) or not 0 <= args.confidence_threshold <= 100: raise ValueError('Threshold out of range')
        reference = json.loads(args.reference.read_text())
        if reference.get('status') != 'human-adjudicated': raise ValueError('Human adjudication pending; author expectations are not independent gold')
        runs = [json.loads(line) for line in args.responses.read_text().splitlines() if line.strip()]
        print(json.dumps(score(runs, reference, args.reference.parent, args.confidence_threshold), indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc: raise SystemExit('Cannot score: '+str(exc)) from exc
