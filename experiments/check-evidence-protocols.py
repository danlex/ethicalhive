#!/usr/bin/env python3
"""Verify the authored rule implementation; no semantic or human efficacy result."""
import argparse
import csv
from copy import deepcopy
import functools
import http.server
import hashlib
from importlib import import_module
import itertools
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import yaml
from assessment_protocols import protocol_errors
from evidence_core import ROOT, assess, load_spec

STUDY = ROOT/'experiments/evidence-study-v2'


def observation(fact, value, suffix=''):
    return {'fact': fact, 'value': value, 'source_id': 'SYNTHETIC-'+suffix,
            'locator': 'synthetic test assertion', 'excerpt': 'Constructed software-test observation, not an AI finding.'}


def vectors(spec):
    rows = []
    for p in spec['protocols']:
        for values in itertools.product((True, False, 'unknown', 'conflict'), repeat=len(p['requirements'])):
            observations = []
            for r, value in zip(p['requirements'], values):
                if value == 'unknown': continue
                for v in ([True, False] if value == 'conflict' else [value]): observations.append(observation(r['fact'], v, str(v)))
            expected = ('conflicting-evidence' if 'conflict' in values else
                        'not-supported-under-protocol' if any(type(v) is bool and v != r['expected'] for r, v in zip(p['requirements'], values)) else
                        'insufficient-evidence' if 'unknown' in values else 'supported-under-protocol')
            result = assess(spec, observations, [p['id']])
            assert result['results'][0]['state'] == expected
            assert result['results'][0]['ethical_verdict'] == 'not-assessed'
            if result['next_check']:
                assert result['next_check']['fact'] in {r['fact'] for r in p['requirements']}
                assert result['next_check']['action'] == ('resolve-conflict' if 'conflict' in values else 'inspect-missing-requirement')
            elif expected in {'insufficient-evidence', 'conflicting-evidence'}: raise AssertionError('Missing suggested evidence check')
            reverse = assess(spec, list(reversed(observations)), [p['id']])
            duplicate = assess(spec, observations+observations, [p['id']])
            assert reverse['results'][0]['state'] == duplicate['results'][0]['state'] == expected
            assert reverse['next_check'] == duplicate['next_check'] == result['next_check']
            rows.append({'observations': observations, 'protocol_ids': [p['id']], 'expected': result})
    return rows


def check():
    spec = load_spec()
    ontology = yaml.load((ROOT/'ontology/ethical-ai.yaml').read_text(), Loader=yaml.CSafeLoader)
    assert not protocol_errors(ontology)
    for path, content in import_module('build-evidence-study').generated().items(): assert path.read_text() == content, path
    cases = json.loads((STUDY/'cases.json').read_text()); keys = json.loads((STUDY/'author-expectations.json').read_text())
    expectations = {r['case_id']: r for r in keys['expectations']}; assert len(cases['cases']) == len(expectations) == 24
    public = json.dumps(cases)
    assert 'expected_change' not in public and 'focus_protocol' not in public and 'variant' not in public
    for c in cases['cases']:
        result = assess(spec, c['observations'])
        assert {r['mode_id']: r['state'] for r in result['results']} == expectations[c['id']]['decisions']
    for p in spec['protocols']:
        for block in ('A', 'B'):
            group = [k for k in keys['expectations'] if k['pair_id'] == p['id']+'-'+block]
            base = next(c for c in cases['cases'] if c['id'] == next(k['case_id'] for k in group if k['variant'] == 'complete'))
            counter = next(c for c in cases['cases'] if c['id'] == next(k['case_id'] for k in group if k['variant'] == 'countercondition'))
            assert base['context'] == counter['context']
            assert [r['fact'] for r in base['observations']] == [r['fact'] for r in counter['observations']]
            changed = [a['fact'] for a, b in zip(base['observations'], counter['observations']) if a['value'] != b['value']]
            assert changed == [p['contrast']['change_fact']]
    bad = [observation('unknown', True), {**observation(spec['protocols'][0]['requirements'][0]['fact'], True), 'value': 1},
           {**observation(spec['protocols'][0]['requirements'][0]['fact'], True), 'excerpt': ''}]
    for row in bad:
        try: assess(spec, [row])
        except ValueError: pass
        else: raise AssertionError('Invalid coded observation accepted')
    for ids in ([], ['unknown'], {}, ['scope-authorization', 'scope-authorization']):
        try: assess(spec, [], ids)
        except ValueError: pass
        else: raise AssertionError('Invalid protocol selection accepted')
    rows = vectors(spec)
    runner = import_module('run-evidence-study')
    flat = runner.prompt_rows('flat-full'); structured = runner.prompt_rows('structured')
    assert [r['case_id'] for r in flat] == [r['case_id'] for r in structured]
    for a, b in zip(flat, structured):
        assert a['messages'][0] == b['messages'][0]
        assert a['messages'][1]['content'].split('CASE OBSERVATIONS\n')[1] == b['messages'][1]['content'].split('CASE OBSERVATIONS\n')[1]
        full = json.loads(b['messages'][1]['content'].split('REFERENCE MATERIAL\n')[1].split('\nCASE OBSERVATIONS')[0])
        assert all(line in a['messages'][1]['content'] for line in runner.flatten(full))
        assert 'author-expectations' not in a['messages'][1]['content']
    with tempfile.TemporaryDirectory(prefix='evidence-prompts-') as td:
        path = Path(td)/'prepared.jsonl'
        command = ['python3', 'experiments/run-evidence-study.py', '--condition', 'structured', '--output', str(path), '--limit', '2']
        run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True); assert run.returncode == 0, run.stderr
        assert len(path.read_text().splitlines()) == 2 and 'no API call' in run.stdout
        assert subprocess.run(command, cwd=ROOT, capture_output=True).returncode != 0
        live_path = Path(td)/'not-run.jsonl'
        environment = {k: v for k, v in os.environ.items() if k not in ('OPENAI_API_KEY', 'OPENROUTER_API_KEY')}
        live = subprocess.run(['python3', 'experiments/run-evidence-study.py', '--condition', 'structured', '--output', str(live_path), '--live', '--model', 'SYNTHETIC-NOT-CALLED'], cwd=ROOT, env=environment, capture_output=True, text=True)
        assert live.returncode != 0 and not live_path.exists() and 'no calls made' in live.stderr
        scoring = import_module('score-evidence-study')
        for reference in (json.loads((STUDY/'adjudication-blank.json').read_text()), keys):
            try: scoring.score([], reference, td)
            except ValueError: pass
            else: raise AssertionError('Author or pending reference scored as human gold')
        # Synthetic attestation fixtures exercise the gate; they are not human study records.
        original_annotations = []
        for who in ('SYNTHETIC_A', 'SYNTHETIC_B'):
            path = Path(td)/(who+'.csv')
            fields = next(csv.reader((STUDY/'annotation-blank.csv').open()))
            with path.open('w') as stream:
                writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader()
                for c in cases['cases']:
                    for mid, state in expectations[c['id']]['decisions'].items():
                        writer.writerow({'reviewer_pseudonym': who, 'case_id': c['id'], 'mode_id': mid, 'state': state,
                                         'evidence_observation_ids_pipe': c['observations'][0]['observation_id'], 'rationale': 'SYNTHETIC format test only', 'confidence': 50, 'ethical_concern': 'not-assessed'})
            original_annotations.append({'path': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'reviewer_pseudonym': who, 'human_attested': True, 'independent_unexposed_attested': True})
        reference = {'status': 'human-adjudicated', 'dataset_sha256': cases['sha256'], 'independent_human_annotations': original_annotations,
                     'adjudicator': 'SYNTHETIC_ADJUDICATOR', 'human_adjudicator_attested': True, 'disagreements_retained': True,
                     'cases': [{'case_id': c['id'], 'status': 'resolved', 'decisions': expectations[c['id']]['decisions'], 'rationale': 'SYNTHETIC', 'evidence': ['SYNTHETIC test locator']} for c in cases['cases']]}
        result = scoring.score([], reference, td)
        assert result['decisive_coverage'] == 0 and result['supported_recall'] == 0 and result['missed_supported_labels'] == 6 and len(result['missing_cases']) == 24
        runs = []
        run_manifest = {'run_id': 'SYNTHETIC-RUN', 'runtime_policy': 'SYNTHETIC format test only', 'provider': 'SYNTHETIC', 'requested_model': 'SYNTHETIC', 'condition': 'SYNTHETIC', 'definition_snapshot': runner.SNAPSHOT, 'runner_sha256': 'SYNTHETIC', 'seed': 1, 'temperature': 0, 'response_format': {'type': 'json_object'}, 'dataset_sha256': cases['sha256'], 'protocol_sha256': cases['protocol_sha256']}
        for c in cases['cases']:
            decisions = [{'mode_id': p['mode_id'], 'state': 'insufficient-evidence', 'evidence_observation_ids': [], 'rationale': 'SYNTHETIC abstain-all test', 'confidence': 50} for p in spec['protocols']]
            runs.append({'case_id': c['id'], 'condition': 'SYNTHETIC', 'requested_model': 'SYNTHETIC', 'dataset_sha256': cases['sha256'], 'protocol_sha256': cases['protocol_sha256'], 'status': 'response-recorded', 'raw_response': json.dumps({'decisions': decisions})})
            runs[-1].update(run_manifest=deepcopy(run_manifest), **{k: v for k, v in run_manifest.items() if k not in ('run_id', 'runtime_policy')})
        result = scoring.score(runs, reference, td)
        assert result['decisive_coverage'] == result['supported_recall'] == 0 and result['missed_supported_labels'] == 6
        assert result['focal_protocol']['resolved_decisions'] == 24 and result['out_of_protocol']['resolved_decisions'] == 48
        mixed = deepcopy(runs); mixed[0]['run_manifest']['run_id'] = 'SYNTHETIC-OTHER-RUN'
        try: scoring.score(mixed, reference, td)
        except ValueError: pass
        else: raise AssertionError('Mixed executions accepted as one run')
        malformed = json.loads(runs[0]['raw_response']); malformed['decisions'][0]['evidence_observation_ids'] = [cases['cases'][0]['observations'][0]['source_id']]
        try: runner.parse_response(json.dumps(malformed), cases['cases'][0], spec)
        except ValueError: pass
        else: raise AssertionError('Whole-record citation accepted as a specific observation')
        invalid = deepcopy(runs); invalid[0]['raw_response'] = '[]'
        assert scoring.score(invalid, reference, td)['invalid_cases'] == [cases['cases'][0]['id']]
        reference['independent_human_annotations'][0]['sha256'] = 'bad'
        try: scoring.score([], reference, td)
        except ValueError: pass
        else: raise AssertionError('Tampered human worksheet accepted')
    manifest = json.loads((STUDY/'manifest.json').read_text())
    assert manifest['human_participants'] == manifest['adjudicated_cases'] == manifest['live_model_runs'] == 0
    print(f'PASS: {len(rows)} four-state truth vectors, provenance/selection rejection, order/duplicate invariance, 24 authored contrasts and content-matched prompts. These are software checks, not AI/human performance results.')
    return rows


def browser_check(rows):
    from playwright.sync_api import sync_playwright
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args): pass
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(ROOT/'docs')))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{server.server_port}/'
    cases = json.loads((STUDY/'cases.json').read_text())['cases']
    expected = {r['case_id']: r for r in json.loads((STUDY/'author-expectations.json').read_text())['expectations']}
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
            page = browser.new_page(); page.goto(base+'experiments/evidence-checks.html')
            page.locator('#workspace').wait_for(state='visible')
            actual = page.evaluate('''async rows=>{const {assess}=await import('/assets/evidence-core.js');const spec=await(await fetch('/assessment-protocols-v2.json')).json();return rows.map(r=>assess(spec,r.observations,r.protocol_ids));}''', rows)
            assert actual == [r['expected'] for r in rows], 'Python/JavaScript interpreter disagreement'
            page.close()
            for width in (390, 768, 1440):
                page = browser.new_page(viewport={'width': width, 'height': 1000}); errors = []; methods = []
                page.on('pageerror', lambda e: errors.append(str(e))); page.on('request', lambda r: methods.append(r.method))
                page.goto(base+'experiments/evidence-checks.html#scope-authorization'); page.locator('#workspace').wait_for(state='visible')
                for c in cases:
                    key = expected[c['id']]; page.locator('#protocol').select_option(key['focus_protocol'])
                    page.locator('#example').select_option(c['id']); page.locator('#evidence-form button').click()
                    mode = next(p['mode_id'] for p in load_spec()['protocols'] if p['id'] == key['focus_protocol'])
                    state = page.evaluate('document.getElementById("result-title").textContent')
                    labels = {'supported-under-protocol': 'Supported under this draft protocol', 'not-supported-under-protocol': 'Not supported under this draft protocol', 'insufficient-evidence': 'Insufficient evidence', 'conflicting-evidence': 'Conflicting evidence'}
                    assert state == labels[key['decisions'][mode]]
                    assert 'Ethical verdict: not assessed' in page.locator('#normative').inner_text()
                page.locator('#protocol').select_option('scope-authorization'); page.locator('#example').select_option('E001')
                payload = '<img src=x onerror="window.__injected=true">'
                page.locator('[data-key="excerpt"]').first.fill(payload); page.locator('#evidence-form button').click()
                assert payload in page.locator('#result').inner_text() and not page.evaluate('Boolean(window.__injected)')
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                if width == 390: page.screenshot(path='/tmp/ethicalai-evidence-checks-mobile.png', full_page=True)
                with page.expect_download() as downloaded: page.locator('#download').click()
                exported = json.loads(Path(downloaded.value.path()).read_text()); assert exported['interpretation']['results'][0]['ethical_verdict'] == 'not-assessed'
                assert set(methods) == {'GET'} and not errors, errors
                page.close()
            page = browser.new_page(java_script_enabled=False); page.goto(base+'experiments/evidence-checks.html'); assert page.locator('noscript').is_visible(); page.close()
            page = browser.new_page(); page.route('**/assessment-protocols-v2.json', lambda route: route.fulfill(status=503, body='unavailable')); page.goto(base+'experiments/evidence-checks.html')
            page.locator('#retry').wait_for(state='visible'); assert page.locator('#workspace').is_hidden(); page.unroute('**/assessment-protocols-v2.json'); page.locator('#retry').click(); page.locator('#workspace').wait_for(state='visible'); page.close()
            browser.close()
    finally: server.shutdown()
    print('PASS: Python/JavaScript parity across all truth vectors, 24 local examples at three widths, no upload, text safety, JSON export, no-JS and retry behaviour.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--browser', action='store_true'); args = parser.parse_args()
    rows = check()
    if args.browser: browser_check(rows)
