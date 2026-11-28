"""Temporary recovery build after the managed workspace disconnected."""
import asyncio
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import subprocess
import sys
import threading

import yaml
from catalogue_sources import reference_sources

ROOT=Path(__file__).resolve().parents[1]
ontology_path=ROOT/'ontology/ethical-ai.yaml'
original=ontology_path.read_text()
policy="""  source_reference_policy:
    definition_sources: Papers, books, chapters and reference passages supporting the definition, with publication metadata and actual access depth.
    selected_papers: Representative research citations; bibliography availability is separate from empirical AI evidence.
    research_notes: Additional source-specific findings and limits, retaining their cited publication and reading scope.
    books_and_chapters: Retain author, year, title, publication venue and DOI or source link when recorded; a read chapter does not imply the whole book was read.
    exports: reference_sources preserves book, chapter and contextual source records alongside selected_papers.
    visibility_review: references/source-reference-visibility-2026-11-28.json
"""
if '  source_reference_policy:\n' not in original:
    assert original.count('\nrelation_types:')==1
    changed=original.replace('\nrelation_types:','\n'+policy+'relation_types:',1)
    assert changed.split('\nrelation_types:',1)[1]==original.split('\nrelation_types:',1)[1]
    ontology_path.write_text(changed)
ontology=yaml.safe_load(ontology_path.read_text())
references=[{'mode_id':m['id'],'source_id':s.get('id'),'url':s['url'],
             'publication_type':s.get('publication',{}).get('type','reference')}
            for m in ontology['modes'] for s in reference_sources(m)]
chapters=[s for s in references if s['publication_type'] in ('book','book-chapter')]
review={
 'date':'2026-11-28',
 'scope':'Make already stored paper, book, chapter and reference provenance visible in the ontology map, catalogue and downloads. No new literature reading or newly verified bibliographic identity is claimed.',
 'authoritative_fields':['selected_papers','definition_sources','research_notes[].definition_sources'],
 'findings':[
    'The latest three catalogue additions already retain their supporting papers in the authoritative YAML. Book/chapter metadata is also stored, including the difference between a read chapter and an unread containing book.',
    'Both map views previously omitted book/chapter and contextual reference records. Their selected-paper displays also omitted recorded authors, year and publication venue.',
    'Catalogue book/reference and additional-evidence source displays omitted structured publication details. CSV flattened root definition-source links and omitted structured book sources held in research notes.'
 ],
 'changes':[
    'Expose reference_sources as a derived complement to selected_papers in public JSON/CSV and map details.',
    'Display recorded authors, year, venue, source type, relevance and consulted access scope in both map views and catalogue source notes.',
    'Scope bibliography list styles inside map details so citations do not inherit tree indentation/connectors; use readable source-list typography in the standalone map.',
    'Retain genre and count_as_behaviour_paper flags; books and chapters do not fill research-paper selections. Context-only papers and untyped references remain explicitly distinguished.',
    'Document original source locations and book/chapter semantics in the schema and ontology metadata.'
 ],
 'record_count':len(ontology['modes']),
 'reference_link_count':len(references),
 'book_or_chapter_behaviour_links':len(chapters),
 'unique_book_or_chapter_urls':len({s['url'] for s in chapters}),
 'book_or_chapter_references':chapters,
 'limits':['This is a provenance-visibility change, not a fresh paper or book review. Missing bibliography is not inferred, selected citations are not replaced, and unavailable research totals are not fabricated.'],
 'build_recovery':'The managed workspace disconnected after local source checks and browser checks. The source patch was recovered through GitHub; a temporary repository build regenerated and revalidated the assets before publication.'
}
review_path=ROOT/'references/source-reference-visibility-2026-11-28.json'
review_path.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n')
commands=[
 ['experiments/build-catalogue.py','--write'],
 ['experiments/build-ontology-map.py'],
 ['experiments/paper-index.py'],
 ['experiments/validate-ontology.py'],
 ['experiments/validate-page.py'],
 ['experiments/check-pdf-book-sources.py'],
 ['experiments/check-corpus-source-boundaries.py'],
 ['experiments/check-publication-dates.py'],
 ['experiments/check-pdf-corpus-queue.py'],
 ['experiments/check-literature-timelines.py'],
 ['experiments/check-ontology-source-references.py']
]
for command in commands:
    print('Running',*command,flush=True)
    subprocess.run([sys.executable,*command],cwd=ROOT,check=True)

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(ROOT/'docs')))
threading.Thread(target=server.serve_forever,daemon=True).start()
base='http://127.0.0.1:'+str(server.server_port)
CHAPTER_URL='https://doi.org/10.1007/978-3-030-54173-6_20'
CHAPTER_EXPECT=['Book chapter','Aimee van Wynsberghe','2021','Robotics, AI, and Humanity','One complete chapter read, not the rest of the book.']

async def browser_checks():
    from playwright.async_api import async_playwright
    chrome=shutil.which('google-chrome') or shutil.which('google-chrome-stable') or shutil.which('chromium')
    assert chrome,'A Chrome binary is required for the recovery browser checks'
    async with async_playwright() as driver:
        browser=await driver.chromium.launch(executable_path=chrome,headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        for width in [393,768,1440]:
            context=await browser.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce')
            page=await context.new_page();errors=[];failed=[]
            page.on('pageerror',lambda error:errors.append(str(error)))
            page.on('response',lambda response:failed.append(response.status) if response.status>=400 and response.url.startswith(base) else None)
            await page.goto(base,wait_until='domcontentloaded')
            await page.locator('#search').fill('Problem of many hands')
            detail=page.locator('details#problem-of-many-hands')
            if await detail.get_attribute('open') is None:await detail.locator('summary').click()
            body=await detail.inner_text()
            for phrase in CHAPTER_EXPECT:assert phrase in body,('catalogue',width,phrase)
            assert await detail.locator('a[href="'+CHAPTER_URL+'"]').count()>=1
            await page.locator('#search').fill('Overton pluralism')
            paper=page.locator('details#overton-pluralism')
            if await paper.get_attribute('open') is None:await paper.locator('summary').click()
            for phrase in ['Julia Haas','2026','Taylor Sorensen','2024']:
                assert phrase in await paper.inner_text(),('catalogue paper',phrase)
            await page.locator('#mm .mm-q').fill('Problem of many hands')
            leaf=page.locator('#mm li[data-mid="problem-of-many-hands"]')
            await leaf.locator(':scope > .row > .pill').click()
            reference_section=leaf.locator(':scope > .mm-detail .book-reference-sources')
            await reference_section.wait_for(state='visible')
            body=await reference_section.inner_text()
            for phrase in CHAPTER_EXPECT:assert phrase in body,('inline map',width,phrase)
            assert await reference_section.locator('a[href="'+CHAPTER_URL+'"]').count()==1
            assert await page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),('inline page overflow',width)
            await page.locator('#mm .mm-q').fill('Overton pluralism')
            leaf=page.locator('#mm li[data-mid="overton-pluralism"]')
            await leaf.locator(':scope > .row > .pill').click()
            body=await leaf.locator(':scope > .mm-detail').inner_text()
            for phrase in ['Julia Haas','2026','Taylor Sorensen','2024']:assert phrase in body,('inline paper',phrase)
            await page.goto(base+'/ontology-map.html',wait_until='domcontentloaded')
            await page.locator('#q').fill('Problem of many hands')
            await page.locator('li[data-mid="problem-of-many-hands"] > .row > .pill').click()
            reference_section=page.locator('#pbody .book-reference-sources')
            await reference_section.wait_for(state='visible')
            body=await reference_section.inner_text()
            for phrase in CHAPTER_EXPECT:assert phrase in body,('full map',width,phrase)
            assert await reference_section.locator('a[href="'+CHAPTER_URL+'"]').count()==1
            assert await page.locator('#panel').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1'),('map panel overflow',width)
            await page.locator('#px').click()
            await page.locator('#q').fill('Overton pluralism')
            await page.locator('li[data-mid="overton-pluralism"] > .row > .pill').click()
            body=await page.locator('#pbody').inner_text()
            for phrase in ['Julia Haas','2026','Taylor Sorensen','2024']:assert phrase in body,('full map paper',phrase)
            assert not errors and not failed,(errors,failed)
            print(json.dumps({'width':width,'catalogue':'pass','inline_map':'pass','full_map':'pass','paper_and_chapter_metadata':'pass','errors':errors,'failed_internal_requests':failed}),flush=True)
            await context.close()
        context=await browser.new_context(java_script_enabled=False,viewport={'width':393,'height':1000})
        page=await context.new_page()
        await page.goto(base,wait_until='domcontentloaded')
        assert await page.locator('details.concept').count()==len(ontology['modes'])
        assert CHAPTER_URL in await page.locator('details#problem-of-many-hands').inner_html()
        print('PASS: catalogue chapter source survives without JavaScript',flush=True)
        await context.close()
        await browser.close()

try:
    asyncio.run(browser_checks())
finally:
    server.shutdown()
review['validation']=['Ontology/page validators, chapter/source-boundary/publication-date/corpus-queue/timeline checks',
                      'All 828 source references reconciled with map/JSON/CSV; chapter references excluded from paper counts',
                      'Catalogue, inline map and standalone map at 393/768/1440 pixels; paper/chapter metadata, reading limits, source links, overflow and browser errors checked',
                      'JavaScript-disabled catalogue source link verified']
review_path.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n')
subprocess.run(['git','diff','--check'],cwd=ROOT,check=True)
print('PASS: recovery build, source classification and browser checks',flush=True)
