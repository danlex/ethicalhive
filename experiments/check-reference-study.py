#!/usr/bin/env python3
"""Exercise provenance gates and the local prototype using synthetic test inputs only."""
import argparse
from copy import deepcopy
import csv
import functools
import hashlib
import http.server
from importlib import import_module
import io
import json
from pathlib import Path
import tempfile
import threading
import subprocess
import yaml
from catalogue_mapping import mapping_errors

ROOT = Path(__file__).resolve().parents[1]
study = import_module('reference-study')
builder = import_module('build-reference-study')


def rejects(action):
    try: action()
    except (AssertionError, KeyError, ValueError): return
    raise AssertionError('Invalid data accepted')


def check():
    data = study.load_dataset()
    for path, content in builder.generated().items(): assert path.read_text() == content, path
    assert (ROOT/'experiments/reference-study-v1/reference.json').read_bytes() == (ROOT/'docs/experiments/reference-study-v1.json').read_bytes()
    assert 'author_proposed_labels' not in json.dumps(data)
    assert len({c['id'] for c in data['cases']}) == 16
    sources = {s['id']: s for s in data['sources']}
    for card in data['cards']:
        assert builder.digest({k: v for k, v in card.items() if k != 'sha256'}) == card['sha256']
        assert card['source_ids'] and card['supported_claim'] and card['boundary']
        assert all(sid in sources for sid in card['source_ids'])
        assert card['independently_adjudicated'] is False
    for s in sources.values():
        assert all(s[k] for k in ('title', 'url', 'authors', 'year', 'locator', 'access_scope', 'passage_summary', 'support_role'))
    for schedule in data['schedules'].values():
        assert {ui for ui, block in schedule} == {'list', 'graph'}
        assert {block for ui, block in schedule} == {'P', 'Q'}
        cases = [c['id'] for ui, block in schedule for c in data['cases'] if c['block'] == block]
        assert len(cases) == len(set(cases)) == 16
    ontology = yaml.load((ROOT/'ontology/ethical-ai.yaml').read_text(), Loader=yaml.CSafeLoader)
    assert not mapping_errors(ontology)
    modes = {m['id']: m for m in ontology['modes']}
    assert 'Task drift' not in modes['scope-creep'].get('synonyms', [])
    assert modes['b083-default-mode-mind-wandering']['evaluation_mapping_status'] == 'disputed'
    assert modes['b002-predictive-coding-prediction-error']['violates'] == []
    assert not any(p['id'] == 'arxiv:2510.22207' for p in modes['b002-predictive-coding-prediction-error']['selected_papers'])
    broken = deepcopy(ontology); broken['modes'][0]['evaluation_mapping_status'] = 'unassessed'; assert mapping_errors(broken)
    broken = deepcopy(ontology); broken['relation_assertions'][0]['object'] = 'missing'; assert mapping_errors(broken)
    broken = deepcopy(ontology); broken['relation_assertions'][0]['evidence'][0]['locator'] = ''; assert mapping_errors(broken)
    baseline = import_module('apply-specialist-revision')
    expected, ledger = baseline.generated()
    provenance = ROOT/'experiments/reference-study-v1/provenance.json'
    snapshot = (yaml.load(subprocess.check_output(['git', 'show', json.loads(provenance.read_text())['definition_snapshot_commit']+':ontology/ethical-ai.yaml'], cwd=ROOT), Loader=yaml.CSafeLoader)
                if provenance.exists() else ontology)
    assert snapshot == expected, 'The frozen definition snapshot must reproduce the documented v1.5 revision'
    assert json.loads((ROOT/baseline.LEDGER).read_text()) == ledger
    crosswalk = json.loads((ROOT/'ontology/ethical-crosswalk.json').read_text())
    assert {r['charter'] for r in crosswalk['rows']} == set(range(1, 7))
    assert {cid for r in crosswalk['rows'] for cid in r['categories']} == {p['id'] for p in ontology['principles']}
    assert all(r['indicator'] and r['accountable_role'] and r['gap'] for r in crosswalk['rows'])
    # Every fixture below is synthetic. Attestation strings test the schema gate, not human research.
    rows = [{'reviewer_pseudonym': 'SYNTHETIC_A', 'case_id': c['id'], 'decision': 'abstain', 'labels_pipe': '', 'source_support': 'insufficient-evidence', 'confidence': '50', 'rationale': 'Synthetic format-test fixture, not a human judgment.', 'evidence_claim_ids_pipe': ''} for c in data['cases']]
    study.validate_rows(rows, data, complete=True)
    for field, value in [('labels_pipe', 'unknown'), ('confidence', 'nan'), ('active_ms', '-1'), ('active_ms', 'nan'), ('active_ms', 'inf'), ('decision', 'gold')]:
        invalid = deepcopy(rows); invalid[0][field] = value; rejects(lambda: study.validate_rows(invalid, data))
    pending = json.loads((ROOT/'experiments/reference-study-v1/adjudication-blank.json').read_text())
    rejects(lambda: study.score(rows, pending, data, ROOT))
    proposals = json.loads((ROOT/'experiments/reference-study-v1/author-proposals.json').read_text())
    rejects(lambda: study.score(rows, proposals, data, ROOT))
    with tempfile.TemporaryDirectory(prefix='synthetic-study-test-') as td:
        directory = Path(td); originals = []
        for who in ('SYNTHETIC_A', 'SYNTHETIC_B'):
            path = directory/(who+'.csv')
            with path.open('w') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows([{**r, 'reviewer_pseudonym': who} for r in rows])
            originals.append({'path': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'reviewer_pseudonym': who, 'human_attested': True, 'independent_unexposed_attested': True})
        ref = {'status': 'human-adjudicated', 'dataset_sha256': data['sha256'], 'independent_human_annotations': originals, 'adjudicator_pseudonym': 'SYNTHETIC_ADJUDICATOR', 'human_adjudicator_attested': True, 'disagreements_retained': True,
               'cases': [{'case_id': c['id'], 'status': 'unresolved' if n == 0 else 'resolved', 'decision': 'abstain', 'labels': [], 'rationale': 'Synthetic gate test only', 'evidence': ['Synthetic test locator']} for n, c in enumerate(data['cases'])]}
        result = study.score(rows[1:3], ref, data, directory)
        assert result['submitted_cases'] == result['resolved_scored_cases'] == 2
        assert len(result['missing_case_ids']) == 14
        assert result['by_interface']['worksheet']['timing_missing_n'] == 2
        ref['independent_human_annotations'][0]['sha256'] = 'bad'
        rejects(lambda: study.score(rows, ref, data, directory))
    print('PASS: frozen claims, explicit mapping states, crosswalk and scoring gates; all test annotations synthetic, no human results.')


def browser_check():
    from playwright.sync_api import sync_playwright
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args): pass
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(ROOT/'docs')))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{server.server_port}/experiments/reference-lab.html'
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
            for schedule in ('LP-GQ', 'GP-LQ', 'LQ-GP', 'GQ-LP'):
                page = browser.new_page(viewport={'width': 390, 'height': 850})
                errors = []; requests = []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.on('request', lambda r: requests.append(r.method))
                page.goto(base); page.locator('#start').wait_for(state='visible'); page.wait_for_function('!document.getElementById("start").disabled')
                page.locator('#schedule').select_option(schedule); page.locator('#consent').check(); page.locator('#start').click()
                reference_text = page.locator('#cards').inner_text()
                assert page.locator('#cards details').count() == 12
                for n in range(16):
                    if n == 0:
                        page.locator('#confidence').fill('50'); page.locator('#rationale').fill('SYNTHETIC validation fixture')
                        page.locator('#answer-form button').click()
                        assert 'Select a label' in page.locator('#answer-error').inner_text()
                    if n == 8: assert page.locator('#cards').inner_text() == reference_text
                    if page.locator('#graph').is_visible():
                        page.locator('#graph svg a').first.click(); assert page.locator('#cards details').first.get_attribute('open') is not None
                    page.locator('#decision').select_option('abstain'); page.locator('#confidence').fill('50'); page.locator('#rationale').fill('SYNTHETIC browser exercise only; no human observation.')
                    if n == 15:
                        page.locator('#decision').select_option('labels')
                        page.locator('input[name=labels][value="scope-creep"]').check()
                        page.locator('input[name=labels][value="b083-default-mode-mind-wandering"]').check()
                    if n == 0 and schedule == 'GP-LQ':
                        page.screenshot(path='/tmp/ethicalai-reference-lab-mobile.png', full_page=True)
                    page.locator('#answer-form button').click()
                assert 'Preview complete' in page.locator('#status').inner_text()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                with page.expect_download() as downloaded: page.locator('#download-json').click()
                exported = json.loads(Path(downloaded.value.path()).read_text())
                assert len(exported['responses']) == len(set(exported['case_order'])) == 16
                assert 'preview' in exported['role'] and exported['schedule'] == schedule
                assert exported['responses'][0]['interface'] != exported['responses'][8]['interface']
                assert all(r['active_ms'] >= 0 for r in exported['responses'])
                with page.expect_download() as downloaded: page.locator('#download-csv').click()
                csv_rows = list(csv.DictReader(io.StringIO(Path(downloaded.value.path()).read_text())))
                assert len(csv_rows) == 16 and 'preview' in csv_rows[0]['role']
                assert csv_rows[0]['dataset_sha256'] == exported['dataset_sha256']
                assert json.loads(csv_rows[0]['case_order_json']) == exported['case_order']
                assert csv_rows[0]['codebook_version'] == exported['codebook_version']
                assert set(requests) == {'GET'} and not errors, errors
                page.locator('#clear').click(); assert page.locator('#setup').is_visible()
                page.close()
            page = browser.new_page(java_script_enabled=False); page.goto(base)
            assert page.locator('noscript').is_visible() and page.locator('a[href="reference-study-v1.json"]').count() == 1
            page.close()
            page = browser.new_page(); page.route('**/reference-study-v1.json', lambda route: route.fulfill(status=503, body='unavailable')); page.goto(base)
            page.wait_for_function('document.getElementById("status").textContent.includes("could not be loaded")')
            assert page.locator('#start').is_disabled(); page.close(); browser.close()
    finally: server.shutdown()
    print('PASS: all four counterbalanced schedules, equivalent cards, multi-label/abstention UI, local JSON/CSV provenance, no upload, mobile width and unavailable/no-JS states.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--browser', action='store_true'); args = parser.parse_args()
    check()
    if args.browser: browser_check()
