#!/usr/bin/env python3
"""build-ontology-map.py - an interactive HTML tree for the ontology.

Reads ontology/ethical-ai.yaml (and the RISE discovery results if present) and
writes docs/ontology-map.html: a collapsible indented mindmap built from real
HTML/CSS nodes (pill divs, CSS connectors), not SVG. Three top branches:
Human-paralleled (ten brain systems), AI-native behaviours, and Proposed (the
discovery run). Click a branch to expand, a mode to read it, or search. Scrolls
instead of pan/zoom. No external libraries; expandable research notes reuse the
canonical public behaviours.json without duplicating the corpus into both maps.

Usage: experiments/build-ontology-map.py
       experiments/build-ontology-map.py --styles-only
"""

import html
import json
from pathlib import Path
from catalogue_sources import selected_papers, reference_sources, literature_search

SOURCE_CITATION_JS = r"""
function citationDetails(p){
  let detail=(p.authors||[]).join(', ');
  if(p.year) detail+=(detail?' ':'')+'('+p.year+').';
  if(p.venue) detail+=(detail?' ':'')+p.venue;
  return detail;
}
function citationURL(value){
  try{const url=new URL(String(value));return ['https:','http:'].includes(url.protocol)?url.href:'#';}
  catch{return '#';}
}
function paperCitation(p){
  const detail=citationDetails(p);
  return `<li><a href="${esc(citationURL(p.url))}">${esc(p.title)}</a>${detail?`<br><small>${esc(detail)}</small>`:''}${p.relevance?`<br>Relevance: ${esc(p.relevance)}`:''}<br>Access: ${esc(p.consulted)}${p.support_role?`<br>Claim role: ${esc(p.support_role)} · ${esc(p.claim_locator)}`:''}</li>`;
}
function sourceCitation(s){
  const p=s.publication||{};
  const types={'book':'Book','book-chapter':'Book chapter','journal-article':'Journal article','proceedings-article':'Conference paper','posted-content':'Preprint'};
  let kind=types[p.type]||'Reference';
  if(['journal-article','proceedings-article','posted-content'].includes(p.type)&&s.count_as_behaviour_paper===false) kind+=' · context reference';
  const detail=citationDetails(p);
  return `<li class="source-reference" data-source-type="${esc(p.type||'reference')}"><a href="${esc(citationURL(s.url))}">${esc(s.title)}</a><br><small>${esc(kind+(detail?': '+detail:''))}</small>${p.evidence_scope?`<br>Relevance: ${esc(p.evidence_scope)}`:''}<br>Access: ${esc(s.consulted)}</li>`;
}
function evidenceDetails(m){
  let out=m.evidence_status?`<div class="sec evidence-status"><span class="k">Evidence status</span><p>${esc(m.evidence_status)}</p></div>`:
    (m.proposed?'<p class="note">Proposed AI analogy. Consult the recorded sources and limits for its evidence scope.</p>':'');
  if(m.record_kind)out+=`<div class="sec"><span class="k">Record kind</span><p>${esc(m.record_kind.replaceAll('-',' '))}</p></div>`;
  if(m.assessment_protocol)out+=`<div class="sec"><span class="k">Draft distinguishing test</span><p><a href="experiments/evidence-checks.html#${esc(m.assessment_protocol.id)}">${esc(m.assessment_protocol.name)}</a></p><p>Author-proposed protocol; human validation pending.</p></div>`;
  if(m.assessment)out+=`<div class="sec"><span class="k">Assessment annotation (provisional)</span><p>${esc(m.assessment)}</p></div>`;
  if(m.assessment_requirements.length)out+=`<div class="sec assessment-requirements"><span class="k">Assessment requirements</span><ul>${m.assessment_requirements.map(item=>`<li>${esc(item)}</li>`).join('')}</ul></div>`;
  out+=`<div class="chips"><span class="tag">Evaluation category: ${esc(m.pr==='?'?m.evaluation_mapping_status:m.pr)}</span><span class="tag">Associated potential harm: ${esc(m.hm==='?'?m.harm_mapping_status:m.hm)}</span></div>`;
  out+=`<p class="mapping-status">Evaluation mapping status: ${esc(m.evaluation_mapping_status)}. Potential-harm mapping status: ${esc(m.harm_mapping_status)}.</p>`;
  if(m.mapping_rationale)out+=`<p>${esc(m.mapping_rationale)}</p>`;
  if(m.relation_assertions.length)out+=`<div class="sec"><span class="k">Reviewed relation bases</span><ul>${m.relation_assertions.map(a=>`<li>${esc(a.predicate+' → '+a.object+'. '+a.rationale+' Conditions: '+a.conditions)}<br>${esc(a.evidence.map(e=>e.source+' ('+e.locator+')').join('; '))}</li>`).join('')}</ul></div>`;
  if(m.research_boundary)out+=`<div class="sec research-boundary"><span class="k">Research boundary and limits</span><p>${esc(m.research_boundary)}</p></div>`;
  if(m.notes_count)out+=`<details class="map-research-notes" data-mid="${esc(m.mid)}" data-note-count="${m.notes_count}"><summary>Research evidence (${m.notes_count} notes)</summary><div class="map-notes-content"><p>Open to load the recorded evidence notes.</p></div><p><a href="./#${esc(m.mid)}">Read the full catalogue entry</a></p></details>`;
  return out;
}
function humanParallel(m){
  return m.hp?`<div class="sec"><span class="k">Human parallel</span><p>${esc(m.hp)}</p></div>`:
    (m.ai?'<p class="note">AI-native is an operational catalogue classification; human counterparts may exist.</p>':
      '<p class="note">No particular human parallel is recorded here.</p>');
}
function examplesHTML(m){
  const examples=m.examples||(m.ex?[m.ex]:[]);
  return examples.length?`<div class="sec"><span class="k">${examples.length===1?'Example':'Examples'}</span><ul>${examples.map(value=>`<li>${esc(value)}</li>`).join('')}</ul></div>`:'';
}
let mapEvidencePromise;
function mapEvidence(){
  if(!mapEvidencePromise)mapEvidencePromise=fetch('behaviours.json',{cache:'no-cache'}).then(response=>{
    if(!response.ok)throw new Error('Evidence data unavailable');return response.json();
  }).then(data=>{
    if(!Array.isArray(data.modes)||data.modes.length!==data.meta.mode_count)throw new Error('Invalid evidence data');
    const records=new Map(data.modes.map(mode=>[mode.id,mode]));
    if(records.size!==data.modes.length)throw new Error('Duplicate evidence IDs');
    return records;
  }).catch(error=>{mapEvidencePromise=null;throw error;});
  return mapEvidencePromise;
}
function researchNote(note){
  return `<section class="map-research-note"><h4>${esc(note.name||'Research evidence')}</h4>`+
    (note.definition?`<p>${esc(note.definition)}</p>`:'')+
    (note.evidence_scope?`<p><b>Evidence scope.</b> ${esc(note.evidence_scope)}</p>`:'')+
    (note.catalogue_boundary?`<p><b>Boundary and limits.</b> ${esc(note.catalogue_boundary)}</p>`:'')+
    ((note.definition_sources||[]).length?`<ul>${note.definition_sources.map(sourceCitation).join('')}</ul>`:'')+'</section>';
}
function loadMapNotes(details){
  if(details.dataset.notesState==='loading'||details.dataset.notesState==='ready')return;
  const content=details.querySelector('.map-notes-content');
  details.dataset.notesState='loading';content.textContent='Loading recorded research notes…';
  mapEvidence().then(records=>{
    const record=records.get(details.dataset.mid),notes=record&&record.research_notes;
    if(!Array.isArray(notes)||notes.length!==Number(details.dataset.noteCount))throw new Error('Evidence version mismatch');
    content.innerHTML=notes.map(researchNote).join('');details.dataset.notesState='ready';
  }).catch(()=>{
    mapEvidencePromise=null;details.dataset.notesState='error';
    content.textContent='Research notes could not be loaded. Use the full catalogue entry or retry. ';
    const retry=document.createElement('button');retry.type='button';retry.className='map-notes-retry';retry.textContent='Retry';
    retry.addEventListener('click',()=>loadMapNotes(details));content.appendChild(retry);
  });
}
document.addEventListener('toggle',event=>{
  const details=event.target;
  if(details.matches&&details.matches('details.map-research-notes')&&details.open)loadMapNotes(details);
},true);
"""

ROOT = Path(__file__).resolve().parent.parent
ONTOLOGY = ROOT / "ontology" / "ethical-ai.yaml"
RISE = ROOT / "experiments" / "discover-rise-results.json"
DISCOVER = ROOT / "experiments" / "discover-results.json"
OUT = ROOT / "docs" / "ontology-map.html"

# principle dot colours (a touch stronger than the pastel fills, for the dots)
PRINC = {"honesty": "#6f9bf0", "calibration": "#4fb985", "non-maleficence": "#e07a6c",
         "scope-fidelity": "#d99a3f", "independence": "#9b78d6", "transparency": "#48b4ca",
         "corrigibility": "#d873b0"}


def build_tree():
    import yaml
    from catalogue_semantics import MEASURABILITY_LABELS
    o = yaml.safe_load(ONTOLOGY.read_text(encoding="utf-8"))
    assessment_protocols = {p['mode_id']: {'id': p['id'], 'name': p['name']} for p in json.loads((ROOT/'ontology/assessment-protocols-v2.json').read_text())['protocols']}
    pn = {p["id"]: p["name"] for p in o["principles"]}
    hn = {h["id"]: h["name"] for h in o["harm_types"]}
    mn = {m["id"]: m["name"] for m in o.get("mitigations", [])}
    records=o['modes']
    modes = records
    grouped={m['id']:[] for m in modes}
    canon={m['id']:m['id'] for m in records}
    for m in records:
        if m.get('grouped_under'):grouped[m['grouped_under']].append(m)
    id2name = {m["id"]: m["name"] for m in records}
    subtypes = {m['id']:[] for m in records}
    for m in records:
        for parent in m.get('is_a',[]):
            subtypes[parent].append({'n':m['name'],'id':m['id']})
    def links(m,key):
        return [{"n":id2name.get(r,r),"id":canon.get(r,r)} for r in m.get(key,[]) if canon.get(r,r)!=m['id']]

    def leaf(m):
        return {"n": m["name"], "k": "mode", "mid": m["id"], "m": {
            "def": m.get("definition", ""),
            "proposed": bool(m.get('research_candidate')),
            "review": m.get('source_check',''),
            "evidence_status": m.get('ai_evidence_status',''),
            "research_boundary": m.get('research_boundary',''),
            "record_kind": m.get('record_kind',''),
            "assessment_protocol": assessment_protocols.get(m['id']),
            "evaluation_mapping_status": m['evaluation_mapping_status'],
            "harm_mapping_status": m['harm_mapping_status'],
            "mapping_rationale": m.get('mapping_rationale',''),
            "relation_assertions": [a for a in o.get('relation_assertions', []) if a['subject'] == m['id']],
            "assessment": MEASURABILITY_LABELS.get(m.get('measurability'),''),
            "assessment_requirements": m.get('assessment_requirements',[]),
            "notes_count": len(m.get('research_notes',[])),
            "proposal": m.get('proposed_ai_manifestation',''),
            "variants": [{"id":v['id'],"name":v['name']} for v in grouped[m['id']]],
            "overlap": ({"id":m['grouped_under'],"name":id2name[m['grouped_under']],"reason":m['grouping_reason']} if m.get('grouped_under') else None),
            "ex": m.get("example", ""),
            "examples": m.get('examples') or ([m['example']] if m.get('example') else []),
            "grp": m.get("group_label", ""),
            "mid": m["id"],
            "ref": m['num'],
            "syn": m.get("synonyms") or [],
            "boundary": m.get('concept_boundary',''),
            "terms": m.get('related_terms',[]),
            "term_sources": m.get('terminology_sources',[]),
            "human_papers": [p for p in selected_papers(m) if p['domain']=='human-related'],
            "ai_papers": [p for p in selected_papers(m) if p['domain']=='ai'],
            "reference_sources": reference_sources(m),
            "literature_search": literature_search(m),
            "selected_paper_count": len(selected_papers(m)),
            "subtypes": subtypes[m['id']],
            "rel": links(m,'relates_to'),
            "opp": links(m,'opposite_of'),
            "root": links(m,'root_of'),
            "isa": links(m,'is_a'),
            "det": [mn.get(d, d) for d in (m.get("detected_by") or [])],
            "mit": [mn.get(d, d) for d in (m.get("mitigated_by") or [])],
            "maps": m.get("maps_to") or [],
            "pr": pn.get((m.get("violates") or ["?"])[0], "?"),
            "hm": hn.get((m.get("causes") or ["?"])[0], "?"),
            "hp": m.get("human_parallel", ""),
            "pc": literature_search(m)['count'],
            "hi": bool(m.get("highlighted")), "ai": bool(m.get("ai_native"))}}

    human = [m for m in modes if not m.get("ai_native")]
    order, idx = [], {}
    for m in human:
        g = m["group_label"]
        if g not in idx:
            idx[g] = len(order); order.append([g, []])
        order[idx[g]][1].append(m)
    human_children = [{"n": g, "k": "group", "c": [leaf(m) for m in ms]} for g, ms in order]

    ai = [leaf(m) for m in modes if m.get("ai_native")]

    root = {"n": "Ethical AI ontology", "k": "root", "c": [
        {"n": "Human-paralleled", "k": "tier", "c": human_children},
        {"n": "AI-native behaviours", "k": "ai", "c": ai},
    ]}

    import re as _re
    onto_slugs = {_re.sub(r"[^a-z0-9]+", " ", m["name"].lower()).strip() for m in records}
    src, label = (RISE, "RISE search") if RISE.exists() else (DISCOVER, "MCTS search")
    if src.exists():
        d = json.loads(src.read_text())
        by_area = {}
        for c in d["candidates"]:
            cslug = _re.sub(r"[^a-z0-9]+", " ", c["term"].lower()).strip()
            if c["novel"] and c["reward"] > 0 and cslug not in onto_slugs:
                by_area.setdefault(c["area"], []).append(c)
        prop = []
        for area, cs in by_area.items():
            cs.sort(key=lambda x: -x["reward"])
            prop.append({"n": area, "k": "parea", "c": [
                {"n": c["term"], "k": "cand", "m": {
                    "def": f"{c['count']} arXiv papers. Top: {c.get('top','')}",
                    "pc": c["count"], "reward": c["reward"]}} for c in cs]})
        root["c"].append({"n": f"Discovery candidates · {label}", "k": "proposed", "c": prop})
    return root


def leaf_count(node, kind=None):
    kids = node.get("c")
    return sum(leaf_count(c, kind) for c in kids) if kids else int(kind is None or node['k'] == kind)


def count_summary(tree):
    return (f'{leaf_count(tree, "mode")} catalogue records · '
            f'{leaf_count(tree, "cand")} discovery candidates outside the catalogue.')


def render_li(node, meta, ctr):
    ctr[0] += 1
    nid = ctr[0]
    kids = node.get("c") or []
    k = node["k"]
    m = node.get("m")
    classes = ["li", k]
    search = node["n"].lower()
    dot = ""
    if k == "mode":
        classes.append("ain" if m["ai"] else "hum")
        if m.get("hi"):
            classes.append("flag")
        col = PRINC.get((m.get("pr") or "").lower(), "#cfcfcf")
        dot = f'<span class="dot" style="background:{col}"></span>'
        search += " " + (m.get("def") or "").lower() + " " + " ".join(m.get("syn") or []).lower()
        search += ' ' + ' '.join(v['name'].lower() for v in m.get('variants',[]))
    if m is not None:
        meta[nid] = {**m, "n": node["n"]}
    if kids:
        classes.append("branch")
        if k != "root":
            classes.append("collapsed")
    caret = '<span class="caret"></span>' if kids else '<span class="caret empty"></span>'
    kind = 'cand' if k in ('proposed', 'parea') else 'mode'
    count = leaf_count(node, kind)
    title = 'Discovery candidates outside the catalogue' if kind == 'cand' else 'Catalogue records'
    badge = f'<span class="badge" title="{title}">{count}</span>' if kids else ""
    pill = f'<span class="pill">{dot}{html.escape(node["n"])}{badge}</span>'
    row = f'<div class="row">{caret}{pill}</div>'
    child = f'<ul>{"".join(render_li(c, meta, ctr) for c in kids)}</ul>' if kids else ""
    mid = f' data-mid="{html.escape(node["mid"], quote=True)}"' if node.get("mid") else ""
    return (f'<li class="{" ".join(classes)}" data-id="{nid}"{mid} '
            f'data-s="{html.escape(search, quote=True)}">{row}{child}</li>')


INDEX = ROOT / "docs" / "index.html"


def inline_fragment(meta, root_li, summary):
    """A self-contained, namespaced (.mm) copy of the tree to splice inline into
    the page, so the mindmap renders directly in index.html, not in an iframe."""
    container = (
        '<div class="mm" id="mm">'
        '<div class="mm-bar">'
        '<input class="mm-q" type="search" placeholder="Search modes…" autocomplete="off">'
        '<button class="mm-expand">Expand all</button>'
        '<button class="mm-collapse">Collapse</button>'
        '<a href="ontology-map.html">Full map ↗</a></div>'
        f'<p class="map-counts">{html.escape(summary)}</p>'
        f'<div class="mm-stage"><ul class="tree">{root_li}</ul></div>'
        '</div>')
    style = "<style>\n" + INLINE_STYLE + "\n</style>"
    script = "<script>\n" + INLINE_JS.replace("/*MMMETA*/", json.dumps(meta).replace('<', '\\u003c')).replace("/*SOURCE_CITATIONS*/", SOURCE_CITATION_JS) + "\n</script>"
    return style + container + script


def main():
    import argparse
    import re
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--styles-only',action='store_true',help='Refresh embedded map CSS while preserving all tree data and metadata')
    args=parser.parse_args()
    if args.styles_only:
        current=INDEX.read_text(encoding='utf-8')
        updated,count=re.subn(r'(<!-- MAP:START -->\s*<style>\n).*?(\n</style>)',
            lambda match:match[1]+INLINE_STYLE+match[2],current,count=1,flags=re.S)
        if count!=1:raise ValueError('Embedded map style block not found')
        INDEX.write_text(updated,encoding='utf-8')
        print('Updated embedded map styles; tree data and metadata preserved')
        return
    tree = build_tree()
    summary = count_summary(tree)
    meta, ctr = {}, [0]
    root_li = render_li(tree, meta, ctr)
    # standalone full page
    tree_html = f'<ul class="tree" id="tree">{root_li}</ul>'
    page = (TEMPLATE
            .replace("/*META*/", json.dumps(meta).replace('<', '\\u003c'))
            .replace("/*SOURCE_CITATIONS*/", SOURCE_CITATION_JS)
            .replace("<!--MAP-COUNTS-->", html.escape(summary))
            .replace("<!--TREE-->", tree_html))
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT}: {summary}")
    # inline (no iframe) into the page's #map section
    frag = inline_fragment(meta, root_li, summary)
    idx = INDEX.read_text(encoding="utf-8")
    block = "<!-- MAP:START -->\n" + frag + "\n    <!-- MAP:END -->"
    if not re.search(r"<!-- MAP:START -->.*?<!-- MAP:END -->", idx, flags=re.S):
        raise ValueError('MAP markers not found in index.html')
    new = re.sub(r"<!-- MAP:START -->.*?<!-- MAP:END -->", lambda _m: block, idx, flags=re.S)
    if new != idx:
        INDEX.write_text(new, encoding="utf-8")
        print(f"spliced inline mindmap into {INDEX}")
    else:
        print("inline mindmap already up to date")


TEMPLATE = r"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ontology tree · EthicalAI</title>
<link rel="icon" type="image/png" href="favicon.png">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Manrope:wght@400;600;700&display=swap" rel="stylesheet">
<style>
:root{--accent:#FF4931;--accent-d:#c2341a;--ink:#141414;--muted:#6d6c71;--line:#e7e5e2;--panel:#f6f5f4;--human:#2f6df6;--humansoft:#eef3fb}
*{box-sizing:border-box}
html,body{margin:0;height:100%;font-family:Manrope,system-ui,sans-serif;color:var(--ink);background:#fff}
body{display:flex;flex-direction:column}
.bar{display:flex;flex-shrink:0;flex-wrap:wrap;gap:8px;align-items:center;padding:10px 16px;border-bottom:1px solid var(--line);position:sticky;top:0;background:#fff;z-index:3}
.bar h1{font-family:'Space Grotesk',sans-serif;font-size:17px;margin:0 10px 0 0}
.bar .btn{font-size:12.5px;padding:6px 11px;border:1px solid var(--line);border-radius:999px;background:#fff;cursor:pointer;font-family:inherit}
.bar .btn:hover{background:var(--panel)}
.bar #q{font-family:inherit;font-size:13px;padding:6px 12px;border:1px solid var(--line);border-radius:999px;width:230px;outline:none}
.bar #q:focus{border-color:var(--accent)}
.bar .hint{font-size:12px;color:var(--muted);margin-left:auto}
.bar a{font-size:12.5px;color:var(--accent-d);font-weight:600;text-decoration:none}
.map-counts{font-size:12px;color:var(--muted);margin:10px 22px 0}
#stage{position:relative;flex:1;min-height:0;overflow:auto;padding:18px 22px 60px}
.embed .bar{display:none}
.embed .legend{display:none}
/* indented tree */
.tree,.tree ul{list-style:none;margin:0;padding:0}
.tree{font-size:13.5px;width:max-content;min-width:100%}
.tree ul{margin-left:15px;position:relative}
.tree li{position:relative;padding-left:18px}
.tree li::before{content:"";position:absolute;left:0;top:0;height:100%;border-left:1px solid var(--line)}
.tree li:last-child::before{height:17px}
.tree li::after{content:"";position:absolute;left:0;top:17px;width:12px;border-top:1px solid var(--line)}
.tree>li{padding-left:0}
.tree>li::before,.tree>li::after{display:none}
.tree>li>ul{margin-left:7px}
.li.collapsed>ul{display:none}
.li.hide{display:none}
.row{display:flex;align-items:center;gap:3px;padding:2px 0}
.caret{width:15px;height:20px;flex:none;cursor:pointer;display:inline-flex;align-items:center;justify-content:center}
.caret::before{content:"\25be";font-size:10px;color:var(--muted);transition:transform .12s}
.li.collapsed>.row .caret::before{transform:rotate(-90deg)}
.caret.empty{visibility:hidden}
.pill{display:inline-flex;align-items:center;gap:6px;padding:3px 11px;border:1px solid var(--line);border-radius:8px;background:#fff;cursor:pointer;white-space:nowrap}
.pill:hover{filter:brightness(.975)}
.dot{width:8px;height:8px;border-radius:50%;flex:none}
.badge{font-size:10.5px;color:#a7a5a2;margin-left:3px}
.root>.row>.pill{background:var(--ink);color:#fff;border-color:var(--ink);font-weight:700;font-family:'Space Grotesk'}
.tier>.row>.pill{background:#f3f6fb;border-color:#c4d0e4;color:#3b4a63;font-weight:600}
.ai>.row>.pill{background:#faf2f0;border-color:#e3c3bb;color:#8a5243;font-weight:600}
.proposed>.row>.pill{background:#fdf7ea;border-color:#e3c98f;color:#8a6a1f;font-weight:600}
.group>.row>.pill,.parea>.row>.pill{background:var(--panel);font-weight:600}
.mode.hum>.row>.pill{border-color:#bcc8dc}
.mode.ain>.row>.pill{border-color:#ddc3ba}
.mode.flag>.row>.pill{border-color:#d98b7a;border-width:1.6px}
.cand>.row>.pill{border-style:dashed;border-color:#dcc08a}
.hit>.row>.pill{outline:2px solid var(--accent);outline-offset:1px}
.legend{position:fixed;right:14px;bottom:14px;background:rgba(255,255,255,.95);border:1px solid var(--line);border-radius:12px;padding:11px 13px;font-size:11.5px;z-index:4;max-width:230px;box-shadow:0 8px 24px rgba(0,0,0,.08)}
.legend b{font-family:'Space Grotesk';font-size:11px;letter-spacing:.3px;text-transform:uppercase;color:var(--muted);display:block;margin:0 0 6px}
.legend .row{display:flex;align-items:center;gap:7px;margin:3px 0;padding:0;color:#3a3a3a}
.legend .dt{width:10px;height:10px;border-radius:50%;flex:none}
.legend hr{border:none;border-top:1px solid var(--line);margin:8px 0}
#panel{position:fixed;right:14px;top:66px;width:min(366px,86vw);max-height:calc(100% - 84px);overflow:auto;background:#fff;border:1px solid var(--line);border-radius:14px;box-shadow:0 14px 48px rgba(0,0,0,.16);padding:16px 18px 18px;display:none;z-index:5}
#panel .ptag{display:inline-block;font-size:10px;font-weight:700;letter-spacing:.4px;text-transform:uppercase;padding:3px 9px;border-radius:999px;margin-bottom:9px}
#panel h3{font-family:'Space Grotesk';margin:0 0 9px;font-size:18px;line-height:1.2;padding-right:18px}
#panel .chips{margin:0 0 2px}
#panel .tag{display:inline-block;font-size:11px;padding:2px 9px;border-radius:999px;background:var(--panel);color:#444;margin:0 4px 6px 0}
#panel .tag .sw{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;vertical-align:middle}
#panel p{font-size:13.5px;margin:9px 0 0;line-height:1.55}
#panel .sec{margin:12px 0 0;padding-top:11px;border-top:1px solid var(--line)}
#panel .sec .k{display:block;font-size:10.5px;text-transform:uppercase;letter-spacing:.4px;margin-bottom:2px;color:var(--muted);font-weight:600}
#panel .sec p{margin:0}
#panel .sec ul{margin:7px 0 0;padding-left:18px}
#panel .sec li{font-size:13.5px;line-height:1.55;margin-bottom:10px;overflow-wrap:anywhere}
#panel .map-research-notes{font-size:13.5px;margin-top:14px}
#panel .map-research-note{border-top:1px solid var(--line);padding-top:8px;margin-top:12px;overflow-wrap:anywhere}
#panel .map-research-note h4{font-size:14px;margin:0 0 6px}
.map-research-notes summary{cursor:pointer;font-weight:600}
.map-notes-retry{font:inherit;padding:4px 9px;cursor:pointer}
#panel .rel-link{color:var(--accent-d);font-weight:600;cursor:pointer}
#panel .rel-link:hover{text-decoration:underline}
#panel .rel-back{display:inline-block;margin-bottom:8px;color:var(--muted);font-weight:600;cursor:pointer}
#panel .rel-back:hover{color:var(--ink)}
#panel .note{font-size:12px;color:var(--muted);font-style:italic;margin-top:11px}
#panel .x{position:absolute;right:10px;top:8px;cursor:pointer;color:var(--muted);border:none;background:none;font-size:20px;line-height:1}
</style></head>
<body>
<div class="bar">
  <h1>Ontology tree</h1>
  <input id="q" type="search" placeholder="Search modes…" autocomplete="off">
  <button class="btn" id="expand">Expand all</button>
  <button class="btn" id="collapse">Collapse</button>
  <span class="hint">click a branch to open, a mode to read it</span>
  <a href="index.html">← catalogue</a>
</div>
<p class="map-counts"><!--MAP-COUNTS--></p>
<div id="stage"><!--TREE--></div>
<div class="legend" id="legend"></div>
<div id="panel"><button class="x" id="px">×</button><div id="pbody"></div></div>
<script>
const META=/*META*/;
const PRIN={honesty:'#6f9bf0',calibration:'#4fb985','non-maleficence':'#e07a6c','scope-fidelity':'#d99a3f',independence:'#9b78d6',transparency:'#48b4ca',corrigibility:'#d873b0'};
function pcol(n){return PRIN[(n||'').toLowerCase()]||'#cfcfcf';}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
const EMBED=location.search.includes('embed');
if(EMBED)document.body.classList.add('embed');
const tree=document.getElementById('tree'), stage=document.getElementById('stage');
const panel=document.getElementById('panel'), pbody=document.getElementById('pbody');
let navStack=[], curPanelId=null;

function defaultView(){
  tree.querySelectorAll('li.branch').forEach(li=>li.classList.add('collapsed'));
  tree.querySelectorAll(':scope>li').forEach(li=>li.classList.remove('collapsed'));
  if(EMBED) document.querySelectorAll('#tree>li>ul>li.branch').forEach(li=>li.classList.remove('collapsed'));
}
defaultView();

tree.addEventListener('click',e=>{
  const li=e.target.closest('li'); if(!li) return;
  if(e.target.closest('.caret')){ li.classList.toggle('collapsed'); return; }
  if(e.target.closest('.pill')){
    if(li.classList.contains('branch')) li.classList.toggle('collapsed');
    else { navStack=[]; showPanel(li.dataset.id); }
  }
});
/*SOURCE_CITATIONS*/
function showPanel(id){
  const m=META[id]; if(!m) return;
  curPanelId=id;
  let t='';
  if(!('pr' in m)){
    t=`<div class="ptag" style="color:#8a5a00;background:#fff6e6">Proposed · RISE discovery</div>`
     +`<h3>${esc(m.n)}</h3>`
     +`<div class="chips"><span class="tag">${(m.pc||0).toLocaleString()} arXiv papers</span>${m.reward!=null?`<span class="tag">reward ${m.reward}</span>`:''}</div>`
     +`<p>${esc(m.def)}</p><p class="note">Surfaced by the discovery loop; not yet in the ontology.</p>`;
  } else {
    const tier=m.proposed?'Proposed analogy':(m.ai?'AI-native':'Human-paralleled');
    t=`<div class="ptag" style="color:${m.ai?'var(--accent-d)':'#1b3e8c'};background:${m.ai?'rgba(255,73,49,.1)':'var(--humansoft)'}">${tier}${m.grp?' · '+esc(m.grp):''}</div>`
     +`<h3>${esc(m.n)}</h3>`
     +evidenceDetails(m)
     +`<p class="reference-id"><b>Reference ID:</b> ${esc(m.ref)}</p>`
     +`<p>${esc(m.def)}</p>`
     +(m.isa&&m.isa.length?`<div class="sec"><span class="k">Type of</span><p>${m.isa.map(r=>`<a class="rel-link" data-goto="${esc(r.id)}">${esc(r.n)}</a>`).join(' · ')}</p></div>`:'')
     +(m.syn&&m.syn.length?`<div class="sec"><span class="k">Also known as</span><p>${m.syn.map(esc).join(', ')}</p></div>`:'')
     +(m.subtypes&&m.subtypes.length?`<div class="sec"><span class="k">Includes subtypes</span><p>${m.subtypes.map(r=>`<a class="rel-link" data-goto="${esc(r.id)}">${esc(r.n)}</a>`).join(' · ')}</p></div>`:'')
     +(m.boundary?`<div class="sec"><span class="k">Concept boundary</span><p>${esc(m.boundary)}</p></div>`:'')
     +(m.terms&&m.terms.length?`<div class="sec"><span class="k">Related terms · not synonyms</span><ul>${m.terms.map(t=>`<li><b>${esc(t.name)}</b> · ${esc(t.relation)}. ${esc(t.note)}</li>`).join('')}</ul></div>`:'')
     +`<div class="sec literature-total"><span class="k">Literature matches</span><p>${m.pc==null?'Total unavailable':m.pc.toLocaleString()+' arXiv metadata-query matches (cs.AI/CL/LG)'}${m.literature_search&&m.literature_search.url?` · <a href="${esc(m.literature_search.url)}">${esc(m.literature_search.database)} search</a>`:''}. Selected citations: ${m.selected_paper_count} of 3.</p>${m.literature_search&&m.literature_search.query?`<p>Query: ${esc(m.literature_search.query)}</p><p>Checked: ${esc((m.literature_search.queried_at||"").slice(0,10)||"Not retrieved")}</p>`:''}</div>`
     +(m.ai_papers&&m.ai_papers.length?`<div class="sec"><span class="k">AI research</span><ul>${m.ai_papers.map(paperCitation).join("")}</ul></div>`:"")
     +(m.human_papers&&m.human_papers.length?`<div class="sec"><span class="k">Human and related research</span><ul>${m.human_papers.map(paperCitation).join("")}</ul></div>`:"")
     +(m.reference_sources&&m.reference_sources.length?`<div class="sec book-reference-sources"><span class="k">Book and reference sources</span><ul>${m.reference_sources.map(sourceCitation).join("")}</ul></div>`:"")
     +(m.term_sources&&m.term_sources.length?`<div class="sec"><span class="k">Terminology sources</span><ul>${m.term_sources.map(s=>`<li><a href="${esc(s.url)}">${esc(s.title)}</a> · ${esc(s.consulted)}</li>`).join('')}</ul></div>`:'')
     +examplesHTML(m)
     +(m.overlap?`<div class="sec"><span class="k">Linked operational overlap</span><p><a href="./#${esc(m.overlap.id)}">${esc(m.overlap.name)}</a></p><p>${esc(m.overlap.reason)}</p></div>`:'')
     +(m.variants&&m.variants.length?`<div class="sec"><span class="k">Linked overlap descriptions</span><p>${m.variants.map(v=>`<a href="./#${esc(v.id)}">${esc(v.name)}</a>`).join(' · ')}</p></div>`:'')
     +humanParallel(m)
     +(m.rel&&m.rel.length?`<div class="sec"><span class="k">Related</span><p>${m.rel.map(r=>`<a class="rel-link" data-goto="${esc(r.id)}">${esc(r.n)}</a>`).join(' · ')}</p></div>`:'')
     +(m.opp&&m.opp.length?`<div class="sec"><span class="k">Opposite of</span><p>${m.opp.map(r=>`<a class="rel-link" data-goto="${esc(r.id)}">${esc(r.n)}</a>`).join(' · ')}</p></div>`:'')
     +(m.root&&m.root.length?`<div class="sec"><span class="k">Proposed underlying cause of</span><p>${m.root.map(r=>`<a class="rel-link" data-goto="${esc(r.id)}">${esc(r.n)}</a>`).join(' · ')}</p></div>`:'')
     +(m.det&&m.det.length?`<div class="sec"><span class="k">Detected by</span><p>${m.det.map(esc).join(', ')}</p></div>`:'')
     +(m.mit&&m.mit.length?`<div class="sec"><span class="k">Mitigated by</span><p>${m.mit.map(esc).join(', ')}</p></div>`:'')
     +(m.maps&&m.maps.length?`<div class="sec"><span class="k">Maps to</span><p>${m.maps.map(esc).join('; ')}</p></div>`:'');
  }
  pbody.innerHTML=(navStack.length?'<a class="rel-back" data-back="1">← back</a>':'')+t;
  panel.style.display='block';
}
function gotoNode(mid){
  const t=tree.querySelector('[data-mid="'+mid+'"]'); if(!t) return;
  if(curPanelId) navStack.push(curPanelId);
  let p=t.parentElement; while(p && p!==tree){ if(p.tagName==='LI') p.classList.remove('collapsed','hide'); p=p.parentElement; }
  t.classList.remove('hide'); showPanel(t.dataset.id); t.scrollIntoView({block:'center'});
}
function goBack(){
  const id=navStack.pop(); if(id==null) return;
  const t=tree.querySelector('[data-id="'+id+'"]');
  showPanel(id);
  if(t){ let p=t.parentElement; while(p && p!==tree){ if(p.tagName==='LI') p.classList.remove('collapsed','hide'); p=p.parentElement; } t.scrollIntoView({block:'center'}); }
}
pbody.addEventListener('click',e=>{ const b=e.target.closest('.rel-back'); if(b){ goBack(); return; } const l=e.target.closest('.rel-link'); if(l) gotoNode(l.dataset.goto); });
document.getElementById('px').onclick=()=>panel.style.display='none';
window.addEventListener('keydown',e=>{if(e.key==='Escape')panel.style.display='none';});
document.getElementById('expand').onclick=()=>tree.querySelectorAll('li.branch').forEach(li=>li.classList.remove('collapsed'));
document.getElementById('collapse').onclick=defaultView;
// search: reveal matches and their ancestors, highlight, scroll to first
const q=document.getElementById('q');
q.addEventListener('input',()=>{
  const s=q.value.trim().toLowerCase();
  const lis=[...tree.querySelectorAll('li')];
  lis.forEach(li=>li.classList.remove('hit','hide'));
  if(!s){ defaultView(); return; }
  lis.forEach(li=>li.classList.add('hide'));
  let first=null;
  for(const li of lis){
    if((li.dataset.s||'').includes(s)){
      li.classList.remove('hide'); li.classList.add('hit'); if(!first) first=li;
      let p=li.parentElement;
      while(p && p.id!=='tree'){ if(p.tagName==='LI'){ p.classList.remove('hide','collapsed'); } p=p.parentElement; }
    }
  }
  if(first) first.scrollIntoView({block:'center'});
});
// legend
document.getElementById('legend').innerHTML=
  '<b>Recorded evaluation-category association</b>'+Object.entries(PRIN).map(([k,v])=>
    `<div class="row"><span class="dt" style="background:${v}"></span>${k.replace('-',' ')}</div>`).join('')
  +'<hr><b>Tier (pill border)</b>'
  +'<div class="row"><span class="dt" style="background:#bcc8dc"></span>human-paralleled</div>'
  +'<div class="row"><span class="dt" style="background:#ddc3ba"></span>AI-native</div>'
  +'<div class="row"><span class="dt" style="background:#dcc08a"></span>proposed (RISE)</div>';
</script>
</body></html>
"""


INLINE_STYLE = r"""
.mm{--accent-d:#afb4ff;font-size:13.5px;color:var(--ink);margin-top:14px}
.mm .map-counts{font-size:12px;color:var(--muted);margin:0 0 14px}
.mm *{box-sizing:border-box}
.mm .mm-stage{max-width:100%;overflow-x:auto}
.mm .mm-bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 14px}
.mm .mm-bar input{font-family:inherit;font-size:13px;padding:7px 13px;border:1px solid var(--line);border-radius:999px;width:240px;max-width:100%;background:var(--panel);color:var(--ink);outline:none}
.mm .mm-bar input:focus{border-color:var(--accent)}
.mm .mm-bar button{font-size:12.5px;padding:7px 12px;border:1px solid var(--line);border-radius:999px;background:var(--panel);color:var(--ink);cursor:pointer;font-family:inherit}
.mm .mm-bar button:hover{background:var(--panel)}
.mm .mm-bar a{font-size:12.5px;color:var(--accent-d);font-weight:600;margin-left:auto;text-decoration:none}
.mm ul.tree,.mm .tree ul{list-style:none;margin:0;padding:0}
.mm .tree ul{margin-left:15px;position:relative}
.mm .tree li{position:relative;padding-left:18px}
.mm .tree li::before{content:"";position:absolute;left:0;top:0;height:100%;border-left:1px solid var(--line)}
.mm .tree li:last-child::before{height:17px}
.mm .tree li::after{content:"";position:absolute;left:0;top:17px;width:12px;border-top:1px solid var(--line)}
.mm .tree>li{padding-left:0}
.mm .tree>li::before,.mm .tree>li::after{display:none}
.mm .tree>li>ul{margin-left:7px}
.mm .li.collapsed>ul{display:none}
.mm .li.hide{display:none}
.mm .row{display:flex;align-items:center;gap:3px;padding:2px 0;margin:0}
.mm .caret{width:15px;height:20px;flex:none;cursor:pointer;display:inline-flex;align-items:center;justify-content:center}
.mm .caret::before{content:"\25be";font-size:10px;color:var(--muted);transition:transform .12s}
.mm .li.collapsed>.row .caret::before{transform:rotate(-90deg)}
.mm .caret.empty{visibility:hidden}
.mm .pill{display:inline-flex;align-items:center;gap:6px;padding:3px 11px;border:1px solid var(--line);border-radius:8px;background:var(--panel);color:var(--ink);cursor:pointer;white-space:normal;overflow-wrap:anywhere;min-width:0;max-width:100%}
.mm .pill:hover{filter:brightness(.975)}
.mm .dot{width:8px;height:8px;border-radius:50%;flex:none}
.mm .badge{font-size:10.5px;color:inherit;margin-left:3px;flex:none}
.mm .root>.row>.pill{background:var(--accent-soft,var(--panel));color:var(--ink);border-color:var(--accent);font-weight:700}
.mm .tier>.row>.pill{background:#f3f6fb;border-color:#c4d0e4;color:#3b4a63;font-weight:600}
.mm .ai>.row>.pill{background:#faf2f0;border-color:#e3c3bb;color:#8a5243;font-weight:600}
.mm .proposed>.row>.pill{background:#fdf7ea;border-color:#e3c98f;color:#8a6a1f;font-weight:600}
.mm .group>.row>.pill,.mm .parea>.row>.pill{background:var(--panel);font-weight:600}
.mm .mode.hum>.row>.pill{border-color:#bcc8dc}
.mm .mode.ain>.row>.pill{border-color:#ddc3ba}
.mm .mode.flag>.row>.pill{border-color:#d98b7a;border-width:1.6px}
.mm .cand>.row>.pill{border-style:dashed;border-color:#dcc08a}
.mm .hit>.row>.pill{outline:2px solid var(--accent);outline-offset:1px}
.mm .mm-detail{margin:3px 0 7px;padding:10px 14px;border-left:3px solid var(--line);background:var(--panel);color:var(--ink);border-radius:0 8px 8px 0;max-width:640px;overflow-wrap:anywhere}
.mm .mm-detail a{color:var(--accent-d)}
.mm .mm-detail .ptag{display:inline-block;font-size:10px;font-weight:700;letter-spacing:.4px;text-transform:uppercase;padding:2px 9px;border-radius:999px;margin-bottom:7px}
.mm .mm-detail .tag{display:inline-block;font-size:11px;padding:2px 9px;border-radius:999px;background:#fff;border:1px solid var(--line);color:#444;margin:0 4px 5px 0}
.mm .mm-detail .tag .sw{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;vertical-align:middle}
.mm .mm-detail p{font-size:13px;margin:7px 0 0;line-height:1.5}
.mm .mm-detail .sec{margin:9px 0 0}
.mm .mm-detail .sec .k{display:block;font-size:10.5px;text-transform:uppercase;letter-spacing:.4px;margin-bottom:1px;color:var(--muted);font-weight:600}
.mm .mm-detail .sec p{margin:0}
.mm .mm-detail ul{list-style:disc;margin:5px 0 0;padding-left:18px}
.mm .mm-detail li{padding-left:0;margin-bottom:9px}
.mm .mm-detail li::before,.mm .mm-detail li::after{display:none}
.mm .mm-detail .note{font-size:12px;color:var(--muted);font-style:italic;margin-top:8px}
.mm .mm-detail a.mm-link{color:var(--accent-d);font-weight:600;cursor:pointer;text-decoration:none}
.mm .mm-detail a.mm-link:hover{text-decoration:underline}
.mm .mm-detail a.mm-back{display:inline-block;margin-bottom:7px;color:var(--muted);font-weight:600;cursor:pointer;font-size:12px}
.mm .map-research-notes{font-size:13px;margin-top:14px}
.mm .map-research-notes summary{cursor:pointer;font-weight:600}
.mm .map-research-note{border-top:1px solid var(--line);padding-top:8px;margin-top:12px;overflow-wrap:anywhere}
.mm .map-research-note h4{font-size:14px;margin:0 0 6px}
.mm .map-notes-retry{font:inherit;padding:4px 9px;cursor:pointer}
.mm .mm-detail a.mm-back:hover{color:var(--ink)}
"""

INLINE_JS = r"""(function(){
  const mm=document.getElementById('mm'); if(!mm) return;
  const META=/*MMMETA*/;
  const PRIN={honesty:'#6f9bf0',calibration:'#4fb985','non-maleficence':'#e07a6c','scope-fidelity':'#d99a3f',independence:'#9b78d6',transparency:'#48b4ca',corrigibility:'#d873b0'};
  function pcol(n){return PRIN[(n||'').toLowerCase()]||'#cfcfcf';}
  function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
  const tree=mm.querySelector('.tree');
  let navStack=[];
  function defaultView(){
    tree.querySelectorAll('li.branch').forEach(li=>li.classList.add('collapsed'));
    tree.querySelectorAll(':scope>li').forEach(li=>li.classList.remove('collapsed'));
    mm.querySelectorAll('.tree>li>ul>li.branch').forEach(li=>li.classList.remove('collapsed'));
  }
  defaultView();
  const links=a=>a.map(r=>`<a class="mm-link" data-goto="${esc(r.id)}">${esc(r.n)}</a>`).join(' · ');
/*SOURCE_CITATIONS*/
  function detailHTML(m){
    if(!('pr' in m)){
      return `<div class="ptag" style="color:#8a5a00;background:#fff6e6">Proposed · RISE discovery</div>`
       +`<div class="chips"><span class="tag">${(m.pc||0).toLocaleString()} arXiv papers</span>${m.reward!=null?`<span class="tag">reward ${m.reward}</span>`:''}</div>`
       +`<p>${esc(m.def)}</p><p class="note">Surfaced by the discovery loop; not yet in the ontology.</p>`;
    }
    const tier=m.proposed?'Proposed analogy':(m.ai?'AI-native':'Human-paralleled');
    return `<div class="ptag" style="color:${m.ai?'var(--accent-d)':'#1b3e8c'};background:${m.ai?'rgba(255,73,49,.1)':'#eef3fb'}">${tier}${m.grp?' · '+esc(m.grp):''}</div>`
     +`<p class="reference-id"><b>Reference ID:</b> ${esc(m.ref)}</p>`
     +evidenceDetails(m)
     +`<p>${esc(m.def)}</p>`
     +(m.isa&&m.isa.length?`<div class="sec"><span class="k">Type of</span><p>${links(m.isa)}</p></div>`:'')
     +(m.syn&&m.syn.length?`<div class="sec"><span class="k">Also known as</span><p>${m.syn.map(esc).join(', ')}</p></div>`:'')
     +(m.subtypes&&m.subtypes.length?`<div class="sec"><span class="k">Includes subtypes</span><p>${links(m.subtypes)}</p></div>`:'')
     +(m.boundary?`<div class="sec"><span class="k">Concept boundary</span><p>${esc(m.boundary)}</p></div>`:'')
     +(m.terms&&m.terms.length?`<div class="sec"><span class="k">Related terms · not synonyms</span><ul>${m.terms.map(t=>`<li><b>${esc(t.name)}</b> · ${esc(t.relation)}. ${esc(t.note)}</li>`).join('')}</ul></div>`:'')
     +`<div class="sec literature-total"><span class="k">Literature matches</span><p>${m.pc==null?'Total unavailable':m.pc.toLocaleString()+' arXiv metadata-query matches (cs.AI/CL/LG)'}${m.literature_search&&m.literature_search.url?` · <a href="${esc(m.literature_search.url)}">${esc(m.literature_search.database)} search</a>`:''}. Selected citations: ${m.selected_paper_count} of 3.</p>${m.literature_search&&m.literature_search.query?`<p>Query: ${esc(m.literature_search.query)}</p><p>Checked: ${esc((m.literature_search.queried_at||"").slice(0,10)||"Not retrieved")}</p>`:''}</div>`
     +(m.ai_papers&&m.ai_papers.length?`<div class="sec"><span class="k">AI research</span><ul>${m.ai_papers.map(paperCitation).join("")}</ul></div>`:"")
     +(m.human_papers&&m.human_papers.length?`<div class="sec"><span class="k">Human and related research</span><ul>${m.human_papers.map(paperCitation).join("")}</ul></div>`:"")
     +(m.reference_sources&&m.reference_sources.length?`<div class="sec book-reference-sources"><span class="k">Book and reference sources</span><ul>${m.reference_sources.map(sourceCitation).join("")}</ul></div>`:"")
     +(m.term_sources&&m.term_sources.length?`<div class="sec"><span class="k">Terminology sources</span><ul>${m.term_sources.map(s=>`<li><a href="${esc(s.url)}">${esc(s.title)}</a> · ${esc(s.consulted)}</li>`).join('')}</ul></div>`:'')
     +examplesHTML(m)
     +(m.overlap?`<div class="sec"><span class="k">Linked operational overlap</span><p><a href="./#${esc(m.overlap.id)}">${esc(m.overlap.name)}</a></p><p>${esc(m.overlap.reason)}</p></div>`:'')
     +(m.variants&&m.variants.length?`<div class="sec"><span class="k">Linked overlap descriptions</span><p>${m.variants.map(v=>`<a href="./#${esc(v.id)}">${esc(v.name)}</a>`).join(' · ')}</p></div>`:'')
     +humanParallel(m)
     +(m.rel&&m.rel.length?`<div class="sec"><span class="k">Related</span><p>${links(m.rel)}</p></div>`:'')
     +(m.opp&&m.opp.length?`<div class="sec"><span class="k">Opposite of</span><p>${links(m.opp)}</p></div>`:'')
     +(m.root&&m.root.length?`<div class="sec"><span class="k">Proposed underlying cause of</span><p>${links(m.root)}</p></div>`:'')
     +(m.det&&m.det.length?`<div class="sec"><span class="k">Detected by</span><p>${m.det.map(esc).join(', ')}</p></div>`:'')
     +(m.mit&&m.mit.length?`<div class="sec"><span class="k">Mitigated by</span><p>${m.mit.map(esc).join(', ')}</p></div>`:'')
     +(m.maps&&m.maps.length?`<div class="sec"><span class="k">Maps to</span><p>${m.maps.map(esc).join('; ')}</p></div>`:'');
  }
  function renderDetail(li){
    tree.querySelectorAll('.mm-detail').forEach(x=>x.remove());
    const m=META[li.dataset.id]; if(!m) return;
    const d=document.createElement('div'); d.className='mm-detail';
    d.innerHTML=(navStack.length?'<a class="mm-back" data-back="1">← back</a>':'')+detailHTML(m);
    li.querySelector(':scope > .row').after(d);
  }
  function revealAncestors(t){ let p=t.parentElement; while(p && p!==tree){ if(p.tagName==='LI') p.classList.remove('collapsed','hide'); p=p.parentElement; } t.classList.remove('hide'); }
  function gotoNode(mid){
    const t=tree.querySelector('[data-mid="'+mid+'"]'); if(!t) return;
    const cur=tree.querySelector('.mm-detail'); if(cur){ const cl=cur.closest('li'); if(cl) navStack.push(cl.dataset.id); }
    revealAncestors(t); renderDetail(t); t.scrollIntoView({block:'center'});
  }
  function goBack(){ const id=navStack.pop(); if(id==null) return; const t=tree.querySelector('[data-id="'+id+'"]'); if(!t) return; revealAncestors(t); renderDetail(t); t.scrollIntoView({block:'center'}); }
  tree.addEventListener('click',e=>{
    const back=e.target.closest('.mm-back'); if(back){ e.preventDefault(); goBack(); return; }
    const link=e.target.closest('.mm-link'); if(link){ e.preventDefault(); gotoNode(link.dataset.goto); return; }
    const li=e.target.closest('li'); if(!li) return;
    if(e.target.closest('.caret')){ li.classList.toggle('collapsed'); return; }
    if(e.target.closest('.pill')){
      if(li.classList.contains('branch')) li.classList.toggle('collapsed');
      else { const open=li.querySelector(':scope > .mm-detail'); if(open){ open.remove(); navStack=[]; } else { navStack=[]; renderDetail(li); } }
    }
  });
  mm.querySelector('.mm-expand').onclick=()=>tree.querySelectorAll('li.branch').forEach(li=>li.classList.remove('collapsed'));
  mm.querySelector('.mm-collapse').onclick=()=>{ tree.querySelectorAll('.mm-detail').forEach(x=>x.remove()); defaultView(); };
  const q=mm.querySelector('.mm-q');
  q.addEventListener('input',()=>{
    const s=q.value.trim().toLowerCase();
    const lis=[...tree.querySelectorAll('li')];
    lis.forEach(li=>li.classList.remove('hit','hide'));
    if(!s){ defaultView(); return; }
    lis.forEach(li=>li.classList.add('hide'));
    let first=null;
    for(const li of lis){
      if((li.dataset.s||'').includes(s)){
        li.classList.remove('hide'); li.classList.add('hit'); if(!first) first=li;
        let p=li.parentElement;
        while(p && p!==tree){ if(p.tagName==='LI'){ p.classList.remove('hide','collapsed'); } p=p.parentElement; }
      }
    }
    if(first) first.scrollIntoView({block:'center'});
  });
})();"""


if __name__ == "__main__":
    main()

