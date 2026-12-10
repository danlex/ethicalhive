#!/usr/bin/env python3
"""Check lossless registry coverage and independent controls for the two tables."""
import argparse
import copy
import csv
import functools
import hashlib
import http.server
import json
from pathlib import Path
import subprocess
import sys
import threading

import yaml
from catalogue_scope import failure_view
from catalogue_sources import reference_sources
from supporting_concepts import supporting_view, collection_role

ROOT = Path(__file__).resolve().parents[1]
csv.field_size_limit(16 * 1024 * 1024)


def check_records():
    registry = yaml.load((ROOT/'ontology/ethical-ai.yaml').read_text(), Loader=yaml.CSafeLoader)
    before = copy.deepcopy(registry)
    failures, context = failure_view(registry), supporting_view(registry)
    assert registry == before, 'Building either collection must not mutate source records'
    source = {m['id']: m for m in registry['modes']}
    selected = {m['id'] for m in failures['modes']}
    related = {m['id'] for m in context['modes']}
    assert not selected & related and selected | related == source.keys()
    public = json.loads((ROOT/'docs/supporting-concepts.json').read_text())
    assert public['meta'] == context['meta']
    expected = [{**m, 'reference_sources': reference_sources(m)}
                for m in sorted(context['modes'], key=lambda m: m['num'])]
    assert public['modes'] == expected
    rows = list(csv.DictReader((ROOT/'docs/supporting-concepts.csv').open()))
    assert len(rows) == len(expected)
    for mode, row in zip(expected, rows):
        # All original source fields, including nested provenance, survive both downloads.
        for key, value in source[mode['id']].items():
            assert mode[key] == value, (mode['id'], key)
        for key, value in mode.items():
            if isinstance(value, (dict, list)):
                assert json.loads(row[key]) == value, (mode['id'], key)
            else:
                assert row[key] == (str(value) if value is not None else ''), (mode['id'], key)
    assert collection_role({'name': 'Theory of mind'})['kind_reviewed'] is False
    assert collection_role({'tag': 'analogy'})['kind_reviewed'] is False
    assert collection_role({'record_kind': 'capability'})['id'] == 'capability'
    assert collection_role({'record_kind': 'failure-pattern'})['id'] == 'failure-pattern'
    # Main downloads remain exactly the operational selection.
    active = json.loads((ROOT/'docs/behaviours.json').read_text())
    assert active['modes'] == [{**m, 'reference_sources': reference_sources(m)}
                               for m in sorted(failures['modes'], key=lambda m: m['num'])]
    return registry, failures, context


def check_rebuild():
    paths = [ROOT/'ontology/ethical-ai.yaml', ROOT/'ontology/failure-catalogue.json',
             ROOT/'CITATION.cff', ROOT/'docs/index.html', ROOT/'docs/sitemap.xml']
    paths += [ROOT/'docs'/name for name in ('behaviours.json', 'behaviours.csv',
        'supporting-concepts.json', 'supporting-concepts.csv', 'source-coverage.json',
        'source-coverage.csv', 'failure-literature-timelines.json', 'failure-literature-timelines.csv')]
    before = {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
    subprocess.run([sys.executable, 'experiments/build-catalogue.py', '--write'], cwd=ROOT, check=True)
    assert {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in paths} == before, 'Rebuild must be byte-stable'


def check_browser(registry, failures, context):
    from playwright.sync_api import sync_playwright
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0),
        functools.partial(Handler, directory=str(ROOT/'docs')))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{server.server_port}/'
    source_ids = {m['id'] for m in registry['modes']}
    context_ids = {m['id'] for m in context['modes']}
    full_data = json.loads((ROOT/'docs/literature-timelines.json').read_text())
    measured = next(r for r in full_data['records']
                    if r['id'] in context_ids and r['status'] == 'complete' and r['total'] > 0)
    missing = next(r for r in full_data['records'] if r['id'] in context_ids and r['status'] != 'complete')
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
            for width in (390, 768, 1440):
                page = browser.new_page(viewport={'width': width, 'height': 1000})
                page.route('https://**/*', lambda route: route.abort())
                errors, requests = [], []
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.on('request', lambda request: requests.append(request.url))
                page.goto(base, wait_until='domcontentloaded')
                assert page.locator('#catalogue .concept').count() == len(failures['modes'])
                assert page.locator('#supporting-concepts .context-record').count() == len(context['modes'])
                ids = page.locator('.concept,.context-record').evaluate_all('(rows)=>rows.map(r=>r.id)')
                assert len(ids) == len(set(ids)) and set(ids) == source_ids
                assert page.locator('.context-record > summary .num').count() == 0
                layouts = page.locator('.context-record > summary > .head').evaluate_all(
                    '(rows)=>rows.map(r=>Array.from(r.children,n=>n.tagName==="H2"?"name":n.className))')
                assert all(len(row) == 4 and row[:3] == ['name', 'one', 'fam']
                           and row[3].startswith('pcount') for row in layouts)
                assert page.locator('.context-record > .body .meta > dt:first-child').all_text_contents() == ['Reference ID'] * len(context['modes'])
                section = page.locator('#supporting-concepts')
                section.locator('#supporting-title').evaluate('(node)=>node.scrollIntoView({block:"start",behavior:"instant"})')
                if width == 390:
                    page.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
                    title_box = section.locator('#supporting-title').bounding_box()
                    assert 0 <= title_box['y'] < 1000, title_box
                    page.screenshot(path='/tmp/ethicalai-related-concepts-mobile.png')
                section.locator('#context-search').fill('caregiving')
                assert section.locator('#caregiving').is_visible()
                assert page.locator('.concept:visible').count() == len(failures['modes'])
                # Typing a slash in the second search must not steal focus.
                section.locator('#context-search').press('End')
                section.locator('#context-search').press('/')
                assert section.locator('#context-search').evaluate('(n)=>n===document.activeElement')
                section.locator('#context-search').fill('')
                section.locator('#context-role').select_option('capability')
                capability_ids = [m['id'] for m in context['modes'] if m['collection_role']['id'] == 'capability']
                assert section.locator('.context-record:visible').evaluate_all('(rows)=>rows.map(r=>r.id)') == capability_ids
                section.locator('#context-expand').click()
                assert section.locator('.context-record[open]:visible').count() == len(capability_ids)
                section.locator('#context-expand').click()
                assert section.locator('.context-record[open]:visible').count() == 0
                # A stable deep link resets only the supporting filters and opens the record.
                page.evaluate('location.hash="caregiving"')
                page.wait_for_function('document.getElementById("caregiving").open')
                assert section.locator('#context-role').input_value() == 'all'
                assert 'Unreviewed' in section.locator('#caregiving .meta').inner_text()
                page.locator('#search').fill('caregiving')
                assert page.locator('.concept:visible').count() == 0
                assert section.locator('.context-record:visible').count() == len(context['modes'])
                page.locator('#search').fill('')
                # Context graphs use the full retained snapshot; the aggregate remains failures only.
                page.evaluate('(id)=>location.hash=id', measured['id'])
                widget = page.locator('[data-timeline-term="'+measured['id']+'"]')
                widget.scroll_into_view_if_needed()
                page.wait_for_function('(id)=>document.querySelector("[data-timeline-term="+id+"]").dataset.timelineState==="ready"', arg=measured['id'])
                assert widget.get_attribute('data-timeline-dataset') == 'literature-timelines.json'
                assert widget.locator('.timeline-bar').count() > 0
                page.locator('#research-timeline').scroll_into_view_if_needed()
                page.wait_for_function('document.getElementById("research-timeline").dataset.overviewState==="ready"')
                assert len([u for u in requests if u.endswith('/literature-timelines.json')]) == 1
                assert len([u for u in requests if u.endswith('/failure-literature-timelines.json')]) == 1
                page.evaluate('(id)=>location.hash=id', missing['id'])
                unavailable = page.locator('[data-timeline-term="'+missing['id']+'"]')
                unavailable.scroll_into_view_if_needed()
                page.wait_for_function('(id)=>document.querySelector("[data-timeline-term="+id+"]").dataset.timelineState==="unavailable"', arg=missing['id'])
                assert unavailable.locator('.timeline-bar').count() == 0
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), width
                assert not errors, errors
                page.close()
            # Failure to load the companion snapshot is retryable, without fabricating a zero graph.
            page = browser.new_page()
            page.route('**/literature-timelines.json', lambda route: route.fulfill(status=503, body='unavailable'))
            page.goto(base+'#'+measured['id'], wait_until='domcontentloaded')
            widget = page.locator('[data-timeline-term="'+measured['id']+'"]')
            widget.scroll_into_view_if_needed()
            page.wait_for_function('(id)=>document.querySelector("[data-timeline-term="+id+"]").dataset.timelineState==="error"', arg=measured['id'])
            assert widget.locator('.timeline-bar').count() == 0
            page.unroute('**/literature-timelines.json')
            widget.locator('.timeline-retry').click()
            page.wait_for_function('(id)=>document.querySelector("[data-timeline-term="+id+"]").dataset.timelineState==="ready"', arg=measured['id'])
            page.close()
            # Original source definitions and links remain accessible without JavaScript.
            page = browser.new_page(java_script_enabled=False)
            page.goto(base, wait_until='domcontentloaded')
            assert page.locator('.concept,.context-record').count() == len(registry['modes'])
            row = page.locator('#caregiving')
            row.locator('summary').click()
            original = next(m for m in registry['modes'] if m['id'] == 'caregiving')
            assert row.locator('.def').inner_text() == original['definition']
            assert row.locator('.research-papers a').count() > 0
            assert row.locator('a[href="literature-timelines.json"]').count() > 0
            page.close()
            browser.close()
    finally:
        server.shutdown()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', action='store_true')
    parser.add_argument('--rebuild', action='store_true')
    args = parser.parse_args()
    registry, failures, context = check_records()
    if args.rebuild:
        check_rebuild()
    if args.browser:
        check_browser(registry, failures, context)
    print(f'PASS: {len(failures["modes"])} failures + {len(context["modes"])} related records '
          f'cover all {len(registry["modes"])} source IDs; original fields and citations retained'
          + ('; independent filters, deep links, graphs, retry, mobile and no-JS verified.' if args.browser else '.'))
