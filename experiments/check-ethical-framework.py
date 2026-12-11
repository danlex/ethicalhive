#!/usr/bin/env python3
"""Check the supplied ethical wording across the paper, website and data exports."""
import argparse
import functools
import hashlib
from html import unescape
import http.server
import json
from pathlib import Path
import re
import subprocess
import threading
from urllib.request import Request, urlopen

import yaml
from catalogue_scope import failure_view
from ethical_framework import CARTA_CROSSWALK, ROOT, carta, evaluation_counts, framework

PUBLIC = ['index.html', 'ethical-ai-carta.html', 'ethical-carta-crosswalk.json', 'paper/ontology-paper.html', 'paper.pdf', 'behaviours.json',
          'research/100-behaviours.json', 'research/behaviour-candidates.json']


def plain(text):
    return ' '.join(unescape(re.sub(r'<[^>]+>', ' ', text)).split())


def check_content():
    ethical, categories = framework()
    articles = carta()
    ontology = yaml.safe_load((ROOT/'ontology/ethical-ai.yaml').read_text())
    mode_ids = {m['id'] for m in ontology['modes']}
    catalogue = failure_view(ontology)
    public_ids = {m['id'] for m in catalogue['modes']}
    browsing_categories = {m['category'] for m in catalogue['modes']}
    unassigned=sum(not mode.get('violates') for mode in ontology['modes'])
    assert sum(p['count'] for p in categories) + unassigned == len(mode_ids)
    counts, missing=evaluation_counts([{'id':'assigned','violates':['honesty']},
        {'id':'unassigned','violates':[]}],{'honesty'})
    assert counts=={'honesty':1} and missing==1
    for labels in (['unknown'],['honesty','honesty']):
        try:evaluation_counts([{'id':'invalid','violates':labels}],{'honesty'})
        except ValueError:pass
        else:raise AssertionError('Unknown or multiple primary assignments were accepted')
    md = (ROOT/'paper/ontology-paper.md').read_text()
    home_source = (ROOT/'docs/index.html').read_text()
    home = plain(home_source)
    article = plain((ROOT/'docs/paper/ontology-paper.html').read_text())
    raw = subprocess.check_output(['pdftotext', str(ROOT/'docs/paper.pdf'), '-'], text=True)
    # A statement can cross a page boundary. Remove only the matching page footer,
    # which pdftotext otherwise inserts inside its sentence; retain body numbers.
    pages = []
    for number, page in enumerate(raw.split('\f'), 1):
        lines = page.rstrip().splitlines()
        if lines and lines[-1].strip() == str(number): lines.pop()
        pages.append('\n'.join(lines))
    raw = '\n'.join(pages)
    pdf = ' '.join(re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', raw).split())
    for p in ethical + categories:
        assert p['statement'] in ' '.join(md.split()), p['name']
        for label, text in [('article', article), ('PDF', pdf)]:
            assert p['statement'] in text, (label, p['name'])
    for p in articles + categories:
        assert p['statement'] in home, ('homepage', p['name'])
    principles = re.search(r'<section class="cx-sec" id="principles">(.*?)</section>', home_source, re.S)[1]
    assert [plain(h) for h in re.findall(r'<h3>(.*?)</h3>', principles)] == [p['name'] for p in articles]
    for p in categories:
        assert f"**{p['name']}.**" in md
    evaluation = re.search(r'<section class="cx-sec" id="evaluation-categories">(.*?)</section>', home_source, re.S)[1]
    assert re.findall(r'<h3>(.*?)</h3>', evaluation) == [p['name'] for p in categories]
    crosswalk = json.loads(CARTA_CROSSWALK.read_bytes())
    assert [row['charter'] for row in crosswalk['rows']] == list(range(1, len(articles) + 1))
    assert all(row['ontology_modes'] and set(row['ontology_modes']) <= mode_ids for row in crosswalk['rows'])
    assert (ROOT/'docs/ethical-carta-crosswalk.json').read_bytes() == CARTA_CROSSWALK.read_bytes()
    assert [plain(h) for h in re.findall(r'<th scope="row">(.*?)</th>', evaluation)] == [p['name'] for p in articles]
    for path in ('behaviours.json', 'research/100-behaviours.json', 'research/behaviour-candidates.json'):
        data = json.loads((ROOT/'docs'/path).read_text())
        assert data['principles'] == [{k:p[k] for k in ('id','name','statement')} for p in categories]
        assert {m['id'] for m in data['modes']} == public_ids
        assert {m['category'] for m in data['modes']} == browsing_categories
    info = subprocess.check_output(['pdfinfo', str(ROOT/'docs/paper.pdf')], text=True)
    assert hashlib.sha256(md.encode()).hexdigest() in info
    assert (ROOT/'docs/paper.pdf').read_bytes() == (ROOT/'paper/ontology-paper.pdf').read_bytes()
    assert '273-record failure catalogue' in re.sub(r'\s+', ' ', pdf)
    assert 'Appendix B. Evaluation categories in the failure catalogue' in article
    print('PASS: Carta and crosswalk agree with the homepage. Paper wording, catalogue metadata and PDF source hash verified.')


def check_browser():
    from playwright.sync_api import sync_playwright
    _, categories = framework()
    articles = carta()
    catalogue = failure_view(yaml.safe_load((ROOT/'ontology/ethical-ai.yaml').read_text()))
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args): pass
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(ROOT/'docs')))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
            for width in (390, 768, 1440):
                page = browser.new_page(viewport={'width':width,'height':1000}, java_script_enabled=False)
                page.route('https://**/*', lambda r:r.abort())
                page.goto(f'http://127.0.0.1:{server.server_port}/', wait_until='domcontentloaded')
                assert page.locator('#principles .cx-card h3').all_text_contents() == [p['name'] for p in articles]
                assert page.locator('#evaluation-categories .cx-card h3').all_text_contents() == [p['name'] for p in categories]
                assert page.locator('.concept').count() == len(catalogue['modes'])
                assert not re.search(r'\b\d+\b', page.locator('.cx-hero .cx-lede').inner_text())
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                if width == 390:
                    page.locator('#principles').scroll_into_view_if_needed()
                    page.screenshot(path='/tmp/ethical-framework-mobile.png')
                crosswalk = page.locator('#evaluation-categories .charter-crosswalk')
                crosswalk.locator('summary').click()
                assert crosswalk.locator('tbody').is_visible()
                assert crosswalk.locator('tbody th').all_text_contents() == [p['name'] for p in articles]
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.get_by_role('link', name='Read the Carta and Integrity Contract').click()
                assert page.get_by_role('heading', name='Ethical AI Carta and Integrity Contract', exact=True).is_visible()
                assert page.locator('article[aria-labelledby="ethical-ai-carta"] h3[id^="article-"]').count() == len(articles)
                contract = page.locator('article[aria-labelledby="ai-integrity-contract"]')
                assert contract.locator('h4').count() == 14
                assert contract.locator('table tbody tr').count() == 4
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                contents = page.get_by_role('navigation', name='On this page')
                for link in contents.locator('a[href^="#"]').all():
                    target = link.get_attribute('href')
                    link.click()
                    assert page.url.endswith(target)
                    assert page.locator(f'[id="{target[1:]}"]').is_visible()
                page.goto(f'http://127.0.0.1:{server.server_port}/paper/ontology-paper.html', wait_until='domcontentloaded')
                assert page.locator('h1').count() == 1
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                assert page.request.get(f'http://127.0.0.1:{server.server_port}/paper.pdf').body().startswith(b'%PDF-')
                page.close()
            browser.close()
    finally:
        server.shutdown()
    print('PASS: homepage and Carta and Contract page render without JS or overflow at 390/768/1440px.')


def check_live(base):
    for name in PUBLIC:
        local = (ROOT/'docs'/name).read_bytes()
        digest = hashlib.sha256(local).hexdigest()
        request = Request(base.rstrip('/')+'/'+name+'?framework='+digest[:16], headers={'Cache-Control':'no-cache'})
        with urlopen(request, timeout=45) as response:
            assert response.status == 200
            assert hashlib.sha256(response.read()).hexdigest() == digest, name
    print(f'PASS: all {len(PUBLIC)} live publication files match the checked local files over HTTPS.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', action='store_true')
    parser.add_argument('--live', metavar='HTTPS_URL')
    args = parser.parse_args()
    check_content()
    if args.browser: check_browser()
    if args.live:
        assert args.live.startswith('https://')
        check_live(args.live)
