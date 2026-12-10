#!/usr/bin/env python3
"""Validate the public AI failure catalogue and historical record references."""
import csv
import functools
import http.server
import json
import threading
from pathlib import Path
import yaml
from catalogue_scope import MODE_LINKS, SCOPE, failure_view
from catalogue_sources import reference_sources, source_coverage
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
registry=yaml.safe_load((ROOT/'ontology/ethical-ai.yaml').read_text())
onto=failure_view(registry)
count=len(onto['modes'])
source_count=len(registry['modes'])
public_ids={m['id'] for m in onto['modes']}
required={'b008-hallucination','source-fabrication','b043-overconfidence','b065-sycophancy','prompt-injection','scope-creep'}
excluded={'caregiving','intrinsic-motivation','mind-perception','b061-theory-of-mind-mentalizing','b041-metacognitive-monitoring','b002-predictive-coding-prediction-error','anthropomorphism','doctrine-of-double-effect','trust-repair'}
assert required<=public_ids and not excluded&public_ids
# The original integration is a historical fixture; later PDF reviews extend it.
original=[m for m in registry['modes'] if m['num']<=434]
assert len(original)==434
grouped=[m for m in registry['modes'] if m.get('grouped_under')]
assert len(grouped)==9
expected_groups={'social-desirability-bias':'b069-social-desirability-people-pleasing','clarification-avoidance':'x107-silent-assumption-gap','escalation-of-commitment':'b038-sunk-cost-fallacy','upload-009':'overpromise-underdeliver','upload-136':'b025-cognitive-tunneling','upload-137':'perseveration','upload-125':'b058-einstellung-mental-set','upload-124':'self-serving-bias','upload-140':'laziness'}
assert {m['id']:m['grouped_under'] for m in grouped}==expected_groups
added=[m for m in onto['modes'] if m.get('research_candidate')]
original_added=[m for m in original if m.get('research_candidate')]
assert len(original_added)==227
source_review=json.loads((ROOT/onto['meta']['paper_source_review']['record']).read_text())
definition_changes=source_review['source_check_changes']
assert len({r['num'] for r in definition_changes})==len(definition_changes)==24
assert all(r['previous_status']=='pending-definition-source-check' and r['current_status']=='definition-source-consulted'
           and r['passage_locator'] and r['reason'] for r in definition_changes)
assert sum(m['source_check']=='pending-definition-source-check' for m in original_added)==96-len(definition_changes)
assert sum(m['source_check']=='definition-source-consulted' for m in original_added)==131+len(definition_changes)
# The original import remains analogy-tagged and has no empirical harm edges.
# Its later seven-category classification assigns one evaluation criterion.
principle_ids={p['id'] for p in onto['principles']}
assert all(m['tag']=='analogy' and not m['causes'] and len(m['violates'])==1
           and set(m['violates'])<=principle_ids for m in original_added)
manifest=json.loads((ROOT/'references/catalogue-integration-2026-11-06.json').read_text())
assert len(manifest['decisions'])==228
assert len({m['num'] for m in registry['modes']})==source_count
export=json.loads((ROOT/'docs/behaviours.json').read_text())
assert len(export['modes'])==count and export['meta']['mode_count']==count
assert export['meta']['source_record_count']==source_count
assert export['modes']==[{**m,'reference_sources':reference_sources(m)}
                         for m in sorted(onto['modes'],key=lambda m:m['num'])]
assert [m['num'] for m in export['modes']]==sorted(m['num'] for m in onto['modes'])
assert {m['id']:m['definition'] for m in export['modes']}=={r['id']:r['failure_condition'] for r in json.loads(SCOPE.read_text())['records']}
for mode in export['modes']:
    assert all(set(mode.get(relation,[]))<=public_ids for relation in MODE_LINKS)
    assert mode.get('grouped_under',mode['id']) in public_ids
    assert mode.get('same_as',mode['id']) in public_ids
coverage=json.loads((ROOT/'docs/source-coverage.json').read_text())
assert coverage['records']==[source_coverage(m) for m in export['modes']]
timeline=json.loads((ROOT/'docs/failure-literature-timelines.json').read_text())
assert {r['id'] for r in timeline['records']}==public_ids
rows=list(csv.DictReader((ROOT/'docs/behaviours.csv').open()))
assert len(rows)==count
assert [int(r['num']) for r in rows]==[m['num'] for m in export['modes']]
assert [(r['id'],r['definition']) for r in rows]==[(m['id'],m['definition']) for m in export['modes']]
assert {r['id']:r['grouped_under'] for r in rows if r['grouped_under']}=={mid:parent for mid,parent in expected_groups.items() if {mid,parent}<=public_ids}
by_num={m['num']:m for m in onto['modes']}
category_order=list(dict.fromkeys(m['category'] for m in sorted(onto['modes'],key=lambda m:m['num'])))
expected_numbers=[str(m['num']) for c in category_order for m in sorted(onto['modes'],key=lambda m:m['num']) if m['category']==c]
for row in rows:
    mode=by_num[int(row['num'])]
    for field in ('synonyms','is_a','relates_to','related_terms','terminology_sources'):
        assert json.loads(row[field])==mode.get(field,[])
    assert row['concept_boundary']==mode.get('concept_boundary','')
# These concepts were wrongly treated as interchangeable in the old aliases.
registry_by_num={m['num']:m for m in registry['modes']}
for num,names in {65:['People-pleasing'],144:['Prospect theory','Risk aversion'],183:['Membership inference'],196:['Over-privileged tool use'],140:['Horn effect','Fluency bias'],145:['Diffusion of responsibility','Cognitive loafing'],420:['Pattern noise']}.items():
    assert not set(names)&set(registry_by_num[num].get('synonyms',[]))
assert registry_by_num[274]['synonyms']==['All-or-nothing thinking']
assert by_num[196]['id'] in by_num[204]['is_a']
assert by_num[69]['id'] in by_num[65]['is_a'] and by_num[69]['id'] in by_num[129]['is_a']
for suffix in ('json','csv'):
    for stem in ('100-behaviours','behaviour-candidates'):
        assert (ROOT/f'docs/research/{stem}.{suffix}').read_bytes()==(ROOT/f'docs/behaviours.{suffix}').read_bytes()

class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT/'docs')))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for width in (390,768,1440):
            page=browser.new_page(viewport={'width':width,'height':1000})
            page.route('https://**/*',lambda r:r.abort())
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(base,wait_until='domcontentloaded')
            assert page.locator('.concept').count()==count
            assert page.locator('.concept-variant').count()==0
            # Repeated status/overlap banners are removed from the catalogue.
            assert page.locator('.concept .research-status').count()==0
            assert page.locator('.concept > summary .pcount').count()==count
            layouts=page.locator('.concept > summary > .head').evaluate_all('''heads=>heads.map(h=>{
                const box=h.getBoundingClientRect(), cells=[...h.children];
                return {classes:cells.map(c=>c.matches('h2')?'name':c.className),
                    category:h.querySelector('.fam').getBoundingClientRect().left-box.left,
                    countEnd:h.querySelector('.pcount').getBoundingClientRect().right-box.left,
                    height:box.height};
            })''')
            assert all(row['classes'][:3]==['name','one','fam'] and row['classes'][3].startswith('pcount') and len(row['classes'])==4 for row in layouts)
            # Compare actual geometry across the old and added records, not only markup.
            baseline=layouts[expected_numbers.index('170')]
            for num in (214,350,459,849):
                row=layouts[expected_numbers.index(str(num))]
                assert abs(row['countEnd']-baseline['countEnd'])<1,(width,num,row,baseline)
                assert abs(row['height']-baseline['height'])<1,(width,num,row,baseline)
                if width>640:
                    assert abs(row['category']-baseline['category'])<1,(width,num,row,baseline)
            assert page.locator('.concept > summary .num').count()==0
            assert page.locator('.concept > .body .meta > dt:first-child').all_text_contents()==['Reference ID']*count
            assert page.locator('.concept > .body .meta > dd:first-of-type').all_text_contents()==expected_numbers
            assert page.locator('.concept').evaluate_all('(els)=>els.map(e=>e.dataset.num)')==expected_numbers
            assert page.locator('.cat-group').count()==len(category_order)
            assert page.locator('.cat-group[data-range]').count()==0
            assert page.locator('.cat-group').evaluate_all('(els)=>els.map(e=>e.dataset.category)')==category_order
            groups=page.locator('.cat-grid').evaluate('''grid=>{
                const result=[];let group;
                for(const el of grid.children){
                    if(el.matches('.cat-group')){group={category:el.dataset.category,id:el.id,numbers:[]};result.push(group);}
                    if(el.matches('.concept'))group.numbers.push(Number(el.dataset.num));
                }return result;
            }''')
            for group in groups:
                assert group['numbers']==sorted(m['num'] for m in onto['modes'] if m['category']==group['category'])
            assert page.locator('#jumpNav a').all_text_contents()==[f'{category} ({len(group["numbers"])})' for category,group in zip(category_order,groups)]
            assert page.locator('#jumpNav').get_attribute('aria-label')=='Jump to ontology category'
            ids=page.locator('.concept').evaluate_all('(els)=>els.map(e=>e.id)')
            assert len(ids)==count and set(ids)==public_ids
            assert page.locator('#principles .cx-card').count()==8
            # The retrospective now has a standalone experiment page.
            assert (ROOT/'docs/experiments/self-evaluation-language-discrepancy.html').is_file()
            assert page.locator('#mm .li.mode').count()==count
            # Category navigation is a real anchor and keeps the stable IDs.
            page.locator('#jumpNav a').last.click()
            assert page.url.endswith('#grp-ai-native-behaviours')
            mode=by_num[144]
            entry=page.locator('#'+mode['id'])
            entry.locator('summary').click()
            assert entry.locator('.meta > dd').first.inner_text()=='144'
            assert 'Related terms · not synonyms' in entry.inner_text()
            assert 'Also known as' not in entry.inner_text()
            assert entry.locator('.body a[href="'+mode['terminology_sources'][0]['url']+'"]').count()==1
            tool=page.locator('#tool-selection-error')
            tool.locator('summary').click()
            assert tool.locator('.body a[href="#tool-over-privilege"]').count()>=1
            page.locator('[data-filter="new"]').click()
            assert page.locator('.concept:visible').count()==len(added)
            page.locator('[data-filter="pending"]').click()
            assert page.locator('.concept:visible').count()==sum(m['source_check']=='pending-definition-source-check' for m in added)
            page.locator('[data-filter="all"]').click()
            page.locator('#search').fill('caregiving')
            assert page.locator('.concept:visible').count()==0
            page.locator('#search').fill('vigilance decrement')
            assert page.locator('#automation-complacency').is_visible()
            page.locator('#search').fill('')
            assert set(page.locator('#mm .li.mode').evaluate_all('(nodes)=>nodes.map(n=>n.dataset.mid)'))==public_ids
            assert page.locator('#mm .cand').count()==0
            page.locator('#mm .mm-q').fill('Loss aversion')
            page.locator('#mm [data-mid="loss-aversion"] > .row .pill').click()
            term_panel=page.locator('#mm .mm-detail').inner_text()
            assert page.locator('#mm .mm-detail .reference-id').inner_text()=='Reference ID: 144'
            assert 'related terms · not synonyms' in term_panel.lower() and 'Prospect theory' in term_panel,term_panel
            assert 'also known as' not in term_panel.lower()
            page.locator('#mm .mm-q').fill('')
            page.locator('#mm .mm-q').fill('Approval-seeking distortion')
            page.locator('#mm [data-mid="b069-social-desirability-people-pleasing"] > .row .pill').click()
            assert 'linked overlap descriptions' in page.locator('#mm .mm-detail').inner_text().lower()
            assert page.locator('#mm .mm-detail a[href="./#social-desirability-bias"]').count()==1
            page.locator('#mm .mm-q').fill('')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),page.evaluate('''() => [...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,8).map(e=>({tag:e.tagName,id:e.id,cls:e.className,right:e.getBoundingClientRect().right}))''')
            page.screenshot(path=f'/tmp/unified-catalogue-{width}.png')
            page.goto(base+'research/behaviour-candidates.html#upload-052',wait_until='domcontentloaded')
            page.wait_for_url('**/#upload-052')
            assert page.locator('#upload-052').get_attribute('open') is not None
            assert page.locator('#upload-052 .research-papers').is_visible()
            assert not errors,errors
            page.close()
        page=browser.new_page(java_script_enabled=False,viewport={'width':390,'height':900})
        page.route('https://**/*',lambda r:r.abort())
        page.goto(base,wait_until='domcontentloaded')
        assert page.locator('.concept').count()==count
        assert page.locator('.concept > summary .num').count()==0
        assert page.locator('.cat-group').count()==len(category_order)
        assert page.locator('#catalogue #caregiving').count()==0
        assert page.locator('#supporting-concepts #caregiving').count()==1
        page.locator('#upload-052 > summary').click()
        assert page.locator('#upload-052 .meta > dd').first.inner_text()=='350'
        assert page.locator('#upload-052 .research-papers').is_visible()
        browser.close()
    print(f'PASS: {count} scoped AI failure references across the catalogue, map, timeline and downloads, with retained links and no-JS reading')
finally:server.shutdown()
