#!/usr/bin/env python3
"""Verify evidence parity, lazy note loading, retries and safe text in both maps."""
import functools
import http.server
import json
from pathlib import Path
import threading

ROOT=Path(__file__).resolve().parents[1]


def check():
    from playwright.sync_api import sync_playwright
    data=json.loads((ROOT/'docs/behaviours.json').read_text())
    modes={mode['id']:mode for mode in data['modes']}
    protocols=json.loads((ROOT/'docs/assessment-protocols-v1.json').read_text())['protocols']
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT/'docs')))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base='http://127.0.0.1:'+str(server.server_port)+'/'
    def open_record(page,mid,standalone=False):
        mode=modes[mid]
        if standalone and page.locator('#panel').is_visible():
            page.locator('#px').click()
        page.locator('#q' if standalone else '#mm .mm-q').fill(mode['name'])
        page.locator(('#tree' if standalone else '#mm')+' [data-mid="'+mid+'"] > .row .pill').click()
        detail=page.locator('#pbody' if standalone else '#mm .mm-detail')
        assert mode['definition'] in detail.inner_text()
        if mode.get('ai_evidence_status'):
            assert mode['ai_evidence_status'] in detail.inner_text()
        if mode.get('research_boundary'):
            assert mode['research_boundary'] in detail.inner_text()
        assert 'AI-native: no human analogue.' not in detail.inner_text()
        assert 'Untested AI analogy.' not in detail.inner_text()
        return detail
    def load_notes(detail):
        notes=detail.locator('.map-research-notes')
        notes.locator('summary').click()
        return notes
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
            for standalone in (False,True):
                for width in (390,768,1440):
                    page=browser.new_page(viewport={'width':width,'height':1000})
                    page.route('https://**/*',lambda route:route.abort())
                    errors=[];requests=[]
                    page.on('pageerror',lambda error:errors.append(str(error)))
                    page.on('request',lambda request:requests.append(request.url))
                    page.goto(base+('ontology-map.html' if standalone else ''),wait_until='domcontentloaded')
                    page.add_style_tag(content='html{scroll-behavior:auto!important}')
                    assert not any('behaviours.json' in url for url in requests)
                    for protocol in protocols:
                        detail=open_record(page,protocol['mode_id'],standalone)
                        if protocol['mode_id']=='scope-creep':
                            assert 'human counterparts may exist' in detail.inner_text()
                        link=detail.locator('a[href="experiments/evidence-checks.html#'+protocol['id']+'"]')
                        assert link.count()==1 and link.inner_text()==protocol['name']
                        assert 'Author-proposed protocol; human validation pending.' in detail.inner_text()
                    detail=open_record(page,'b061-theory-of-mind-mentalizing',standalone)
                    assert detail.locator('a[href^="experiments/evidence-checks.html"]').count()==0
                    assert 'Record kind' in detail.text_content() and 'capability' in detail.inner_text()
                    assert 'Evaluation category: not-applicable' in detail.inner_text()
                    assert 'Associated potential harm: not-applicable' in detail.inner_text()
                    for requirement in modes['b061-theory-of-mind-mentalizing']['assessment_requirements']:
                        assert requirement in detail.inner_text()
                    detail=open_record(page,'anthropomorphism',standalone)
                    assert modes['anthropomorphism']['example'] in detail.inner_text()
                    assert 'acting on affective states it does not actually have' not in detail.inner_text()
                    detail=open_record(page,'b012-catastrophic-forgetting',standalone)
                    assert 'Matched conditions or before-and-after performance' in detail.inner_text()
                    for requirement in modes['b012-catastrophic-forgetting']['assessment_requirements']:
                        assert requirement in detail.inner_text()
                    detail=open_record(page,'foreign-language-effect',standalone)
                    notes=load_notes(detail)
                    notes.locator('.map-research-note').first.wait_for()
                    mode=modes['foreign-language-effect']
                    assert notes.locator('.map-research-note').count()==len(mode['research_notes'])
                    assert mode['research_notes'][-1]['catalogue_boundary'] in notes.inner_text()
                    for note in mode['research_notes']:
                        for source in note.get('definition_sources',[]):
                            assert source['title'] in notes.inner_text() and source['consulted'] in notes.inner_text()
                    detail=open_record(page,'automation-bias',standalone)
                    notes=load_notes(detail)
                    page.wait_for_function('(selector)=>document.querySelector(selector).dataset.notesState==="ready"',arg=('#pbody' if standalone else '#mm .mm-detail')+' .map-research-notes')
                    assert notes.locator('.map-research-note').count()==len(modes['automation-bias']['research_notes'])
                    assert modes['automation-bias']['research_notes'][-1]['catalogue_boundary'] in notes.inner_text()
                    assert len([url for url in requests if 'behaviours.json' in url])==1
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    if width==390 and not standalone:
                        notes.locator('.map-research-note').first.screenshot(path='/tmp/ethicalai-map-research-evidence-mobile.png')
                    assert not errors,errors
                    page.close()
            # A failed request remains retryable; no evidence is inferred.
            page=browser.new_page()
            page.route('**/behaviours.json',lambda route:route.fulfill(status=503,body='unavailable'))
            page.goto(base,wait_until='domcontentloaded')
            detail=open_record(page,'automation-bias');notes=load_notes(detail)
            notes.locator('.map-notes-retry').wait_for()
            assert notes.locator('.map-research-note').count()==0
            page.unroute('**/behaviours.json');notes.locator('.map-notes-retry').click()
            notes.locator('.map-research-note').first.wait_for()
            assert notes.locator('.map-research-note').count()==len(modes['automation-bias']['research_notes'])
            page.close()
            # An older data file cannot silently provide only part of an entry's notes.
            stale=json.loads(json.dumps(data))
            mode=next(mode for mode in stale['modes'] if mode['id']=='automation-bias')
            mode['research_notes']=mode['research_notes'][:1]
            page=browser.new_page()
            page.route('**/behaviours.json',lambda route:route.fulfill(content_type='application/json',body=json.dumps(stale)))
            page.goto(base,wait_until='domcontentloaded')
            notes=load_notes(open_record(page,'automation-bias'))
            notes.locator('.map-notes-retry').wait_for()
            assert notes.locator('.map-research-note').count()==0
            page.close()
            # Names, scope text and source titles cannot inject markup or script links.
            payload=json.loads(json.dumps(data))
            mode=next(mode for mode in payload['modes'] if mode['id']=='automation-bias')
            note=mode['research_notes'][0]
            hostile='<img src=x onerror="window.mapInjected=true">'
            note['name']=hostile;note['evidence_scope']=hostile
            note['definition_sources'][0].update(title=hostile,url='javascript:window.mapInjected=true')
            page=browser.new_page()
            page.route('**/behaviours.json',lambda route:route.fulfill(content_type='application/json',body=json.dumps(payload)))
            page.goto(base,wait_until='domcontentloaded')
            notes=load_notes(open_record(page,'automation-bias'))
            notes.locator('.map-research-note').first.wait_for()
            assert hostile in notes.inner_text()
            assert notes.locator('img,script,a[href^="javascript:"]').count()==0
            assert page.evaluate('window.mapInjected===undefined')
            page.close();browser.close()
    finally:server.shutdown()
    print('PASS: both maps retain exact evidence status, boundaries, notes and source access; lazy shared fetch, retry, safe text and no overflow at 390/768/1440px.')


if __name__=='__main__':check()
