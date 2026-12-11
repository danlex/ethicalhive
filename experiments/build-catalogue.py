#!/usr/bin/env python3
"""build-catalogue.py - render the EthicalAI catalogue from the ontology.

Reads ontology/ethical-ai.yaml (the single source of truth) and splices the
catalogue grid into docs/index.html, grouped by the ontology's categories.
Records keep their stable reference order within each category; highlighted entries
are styled in place rather than repeated in a separate group.
Every box is an expandable .concept with definition, example, and research papers.

Usage:
  experiments/build-catalogue.py            # print the grid HTML to stdout
  experiments/build-catalogue.py --write     # splice it into docs/index.html

The ontology is produced once by build-ontology.py and then maintained by hand;
this script is the only thing that turns it into the page, and the splice is
idempotent.
"""

import argparse
import copy
import csv
import html as html_lib
import io
from importlib import import_module
import json
import re
import sys
from pathlib import Path

import yaml
from catalogue_sources import PAPER_TYPES, research_papers, reference_sources, source_coverage, selected_papers, literature_search
from literature_timeline_ui import PUBLIC_TIMELINE, export_failure_timelines, timeline_placeholder, timeline_assets
from catalogue_semantics import MEASURABILITY_LABELS
from catalogue_scope import failure_view
from supporting_concepts import supporting_view, ROLE_LABELS

ROOT = Path(__file__).resolve().parent.parent
ONTOLOGY = ROOT / "ontology" / "ethical-ai.yaml"
PAGE = ROOT / "docs" / "index.html"


def esc(text):
    return html_lib.escape(str(text), quote=True)


def title_amp(text):
    return esc(text).replace(" and ", " &amp; ")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def render_source_citation(source):
    """Show the recorded bibliography and access depth without inferring a genre."""
    publication = source.get('publication', {})
    kind = {'book':'Book', 'book-chapter':'Book chapter',
            'journal-article':'Journal article', 'proceedings-article':'Conference paper',
            'posted-content':'Preprint'}.get(publication.get('type'), 'Reference')
    if publication.get('type') in PAPER_TYPES and source.get('count_as_behaviour_paper') is False:
        kind += ' · context reference'
    details = ', '.join(publication.get('authors', []))
    if publication.get('year'):
        details += (' ' if details else '') + '(' + str(publication['year']) + ').'
    if publication.get('venue'):
        details += (' ' if details else '') + publication['venue']
    out = '<a href="'+esc(source['url'])+'">'+esc(source['title'])+'</a>'
    out += '<br><small>'+esc(kind + (': ' + details if details else ''))+'</small>'
    if publication.get('evidence_scope'):
        out += '<br><small>Relevance: '+esc(publication['evidence_scope'])+'</small>'
    return out + '<br><small>Access: '+esc(source['consulted'])+'</small>'


def render_papers(mode, timeline_dataset=PUBLIC_TIMELINE):
    search=literature_search(mode)
    count=search['count']
    if count is None:
        total='Literature total unavailable.'
    else:
        total=f'<b>{count:,}</b> metadata-query matches in {esc(search["database"])} (cs.AI/CL/LG).'
    out=['<div class="research-papers"><p class="literature-total">'+total]
    if search.get('url'):out.append(' <a href="'+esc(search['url'])+'">View search</a>.')
    if search.get('queried_at'):out.append(' Checked '+esc(search['queried_at'][:10])+'.')
    out.append('</p>')
    historic=(mode.get('arxiv') or {}).get('count')
    if isinstance(historic,int):
        out.append('<p class="historical-paper-count">Earlier AI-only arXiv map: '+f'{historic:,}'+
                   ' query matches (cs.AI/CL/LG; search date not recorded). This is a separate historical total.</p>')
    if search.get('query'):out.append('<p class="literature-query"><b>Query:</b> '+esc(search['query'])+'</p>')
    if search.get('scope'):out.append('<p class="literature-scope">'+esc(search['scope'])+'</p>')
    out.append(timeline_placeholder(mode, timeline_dataset))
    papers=selected_papers(mode)
    out.append('<p class="selected-paper-count">Selected citations: '+str(len(papers))+' of 3.</p>')
    for domain,heading,css in [('ai','AI research','papers'),('human-related','Human and related research','human-sources human-papers')]:
        group=[p for p in papers if p['domain']==domain]
        if not group:continue
        out.append('<h4>'+heading+'</h4><ul class="'+css+'">')
        for paper in group:
            citation=', '.join(paper.get('authors',[]))
            citation+=' ('+str(paper['year'])+'). '+paper.get('venue','')
            out.append('<li><a href="'+esc(paper['url'])+'">'+esc(paper['title'])+'</a><br><small>'+esc(citation)+
                '</small><br><small>Relevance: '+esc(paper['relevance'])+'</small><br><small>Access: '+esc(paper['consulted'])+'</small>'+
                ('<br><small>Claim role: '+esc(paper['support_role'])+' · '+esc(paper['claim_locator'])+'</small>' if paper.get('support_role') else '')+'</li>')
        out.append('</ul>')
    if len(papers)<3:
        out.append('<p class="paper-gap">'+str(3-len(papers))+' further relevant paper citation'+('s are' if len(papers)<2 else ' is')+' still needed. Book and reference sources are listed separately.</p>')
    out.append('</div>')
    return ''.join(out)


MEAS = MEASURABILITY_LABELS
ORIGIN = {
    "cognitive-neuroscience": "Cognitive neuroscience",
    "software-engineering": "Software engineering",
    "alignment": "AI alignment",
    "mixed": "Mixed",
}
TAGL = {
    "shipped": "Shipped check", "research": "Paper-backed",
    "page": "Brain-map parallel", "analogy": "Analogy only",
}
PRIN_NAME = {}  # populated from the ontology in main()
HARM_NAME = {}
MODE_NAME = {}  # id -> name, for relates_to links
SUBTYPES = {}  # broader mode id -> narrower modes
MIT_NAME = {}   # mitigation id -> name, for detected_by
GROUPED = {}    # primary id -> retained overlapping records
RELATION_ASSERTIONS = []
ASSESSMENT_PROTOCOLS = {}


def meta_block(mode):
    """Surface the ontology metadata in the expanded body."""
    rows = [("Reference ID", esc(mode['num']))]
    if mode.get('collection_role'):
        role = mode['collection_role']
        rows.append(('Research collection', esc(role['label'])))
        rows.append(('Classification basis', esc(role['basis'])))
        if not role['kind_reviewed']:
            rows.append(('Record kind', 'Unreviewed; this collection grouping does not assign a scientific type.'))
    protocol = ASSESSMENT_PROTOCOLS.get(mode['id'])
    if protocol:
        rows.append(('Draft distinguishing test', '<a class="assessment-protocol-link" href="experiments/evidence-checks.html#'+esc(protocol['id'])+'">'+esc(protocol['name'])+'</a><br>'+esc(protocol['boundary'])+'<br>Author-proposed protocol; human validation pending.'))
    for field, label in [('evaluation_mapping_status', 'Evaluation mapping status'), ('harm_mapping_status', 'Potential-harm mapping status')]:
        rows.append((label, esc(mode[field].replace('-', ' '))))
    if mode.get('mapping_rationale'):
        rows.append(('Mapping rationale', esc(mode['mapping_rationale'])))
    assertions = [a for a in RELATION_ASSERTIONS if a['subject'] == mode['id']]
    if assertions:
        rows.append(('Reviewed relation bases', '<ul>'+''.join('<li>'+esc(a['predicate']+' → '+a['object']+'. '+a['rationale']+' Conditions: '+a['conditions'])+'<br>'+esc('; '.join(e['source']+' ('+e['locator']+')' for e in a['evidence']))+'</li>' for a in assertions)+'</ul>'))
    if mode.get("is_a"):
        links = ", ".join(f'<a href="#{r}">{esc(MODE_NAME.get(r, r))}</a>' for r in mode["is_a"])
        rows.append(("Type of", links))
    if SUBTYPES.get(mode['id']):
        links = ", ".join(f'<a href="#{r["id"]}">{esc(r["name"])}</a>'
                          for r in SUBTYPES[mode['id']])
        rows.append(("Includes subtypes", links))
    if mode.get('concept_boundary'):
        rows.append(("Concept boundary", esc(mode['concept_boundary'])))
    if mode.get("human_parallel"):
        rows.append(("Human parallel", esc(mode["human_parallel"])))
    elif mode.get("ai_native"):
        rows.append(("Human parallel", "AI-native catalogue classification; no particular human parallel is recorded here."))
    if mode.get("synonyms"):
        rows.append(("Also known as", esc(", ".join(mode["synonyms"]))))
    if mode.get('related_terms'):
        terms = '<ul>'+''.join('<li><b>'+esc(t['name'])+'</b> · '+
                esc(t['relation'])+'. '+esc(t['note'])+'</li>' for t in mode['related_terms'])+'</ul>'
        rows.append(("Related terms · not synonyms", terms))
    if mode.get('terminology_sources'):
        sources = '<ul>'+''.join('<li><a href="'+esc(s['url'])+'">'+esc(s['title'])+
                  '</a> · '+esc(s['consulted'])+'</li>' for s in mode['terminology_sources'])+'</ul>'
        rows.append(("Terminology sources", sources))
    viol = [PRIN_NAME.get(p, p) for p in mode.get("violates", [])]
    if viol:
        rows.append(("Evaluation category", esc(", ".join(viol))))
    harm = [HARM_NAME.get(h, h) for h in mode.get("causes", [])]
    if harm:
        rows.append(("Associated potential harm", esc(", ".join(harm))))
    if mode.get("category"):
        rows.append(("Category", esc(mode["category"])))
    if mode.get("origin"):
        rows.append(("Origin", esc(ORIGIN.get(mode["origin"], mode["origin"]))))
    if mode.get("measurability"):
        rows.append(("Assessment annotation (provisional)", esc(MEAS.get(mode["measurability"], mode["measurability"]))))
    if mode.get('record_kind'):
        rows.append(('Record kind', esc(mode['record_kind'].replace('-', ' '))))
    if mode.get('assessment_requirements'):
        rows.append(('Assessment requirements', '<ul>'+''.join('<li>'+esc(item)+'</li>' for item in mode['assessment_requirements'])+'</ul>'))
    if mode.get("tag"):
        rows.append(("Type", esc(TAGL.get(mode["tag"], mode["tag"]))))
    if mode.get("contract_clause"):
        rows.append(("Contract clause", esc(mode["contract_clause"])))
    if mode.get("same_as"):
        sa = mode["same_as"]
        label = re.sub(r"^b\d+-", "", sa).replace("-", " ")
        rows.append(("Also in the brain map", f'<a href="#{sa}">{esc(label)}</a>'))
    if mode.get("relates_to"):
        links = ", ".join(f'<a href="#{r}">{esc(MODE_NAME.get(r, r))}</a>'
                          for r in mode["relates_to"])
        rows.append(("Related", links))
    if mode.get("opposite_of"):
        links = ", ".join(f'<a href="#{r}">{esc(MODE_NAME.get(r, r))}</a>'
                          for r in mode["opposite_of"])
        rows.append(("Opposite of", links))
    if mode.get("root_of"):
        links = ", ".join(f'<a href="#{r}">{esc(MODE_NAME.get(r, r))}</a>'
                          for r in mode["root_of"])
        rows.append(("Proposed underlying cause of", links))
    if mode.get("detected_by"):
        rows.append(("Detected by", esc(", ".join(MIT_NAME.get(d, d) for d in mode["detected_by"]))))
    if mode.get("mitigated_by"):
        rows.append(("Mitigated by", esc(", ".join(MIT_NAME.get(d, d) for d in mode["mitigated_by"]))))
    if mode.get("maps_to"):
        rows.append(("Maps to", esc("; ".join(mode["maps_to"]))))
    if not rows:
        return ""
    items = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows)
    return f'<h4>Details</h4><dl class="meta">{items}</dl>'


def box(mode, supporting=False):
    """Render one failure mode as an expandable spreadsheet row."""
    hl = mode.get("highlighted")
    num = mode.get("num")
    cls = "concept shipped" if hl else f'concept {mode.get("tag", "")}'.strip()
    if supporting: cls = 'context-record '+mode.get('tag', 'research')
    failure = bool(mode.get('ai_failure'))
    cls += ' ai-failure' if failure else ' not-ai-failure'
    datafam = "page" if hl else mode.get("tag", "")
    tag = mode.get("tag", "")
    key = esc(mode["name"].lower())
    arx = mode.get("arxiv") or {}
    variants = GROUPED.get(mode['id'], [])
    search=literature_search(mode)
    cnt=search['count']
    selected=selected_papers(mode)
    has_papers = "1" if selected else "0"
    count_title=(f'{cnt:,} arXiv metadata-query matches (cs.AI/CL/LG); checked {search["queried_at"][:10]}; {len(selected)} selected citations'
                 if cnt is not None else f'Literature search total unavailable; {len(selected)} selected citations')
    pcount_html = (
        f'<span class="pcount" title="{esc(count_title)}">{cnt:,}</span>'
        if cnt is not None else f'<span class="pcount pcount-empty" title="{esc(count_title)}">—</span>'
    )
    cat = esc(mode.get("category", ""))
    proposed = bool(mode.get('research_candidate'))
    review = mode.get('source_check', '')
    candidate = proposed
    has_analogy = mode.get('tag') == 'analogy'
    related=mode.get('grouped_under')
    # examples: prefer a list of several; fall back to the single legacy field
    exs = mode.get("examples") or ([mode["example"]] if mode.get("example") else [])
    ex_html = ""
    if exs:
        lis = "".join(f"<li>{esc(e)}</li>" for e in exs)
        ex_html = f'<h4>Example{"s" if len(exs) > 1 else ""}</h4><ul class="examples">{lis}</ul>'
    if proposed:
        ex_html = '<h4>Proposed AI manifestation / test · untested</h4><p>'+esc(mode['proposed_ai_manifestation'])+'</p>'
    elif mode.get('proposed_ai_manifestation'):
        ex_html += '<h4>Proposed evaluation</h4><p>'+esc(mode['proposed_ai_manifestation'])+'</p>'
    return (
        f'      <details id="{mode["id"]}" class="{cls}" data-fam="{datafam}" '
        f'data-num="{num}" data-ai-failure="{'true' if failure else 'false'}" data-role="{esc(mode.get("collection_role", {}).get("id", ""))}" data-overlap="{esc(related or "")}" data-tag="{tag}" data-papers="{has_papers}" data-paper-total="{cnt if cnt is not None else ""}" data-selected-papers="{len(selected)}" data-candidate="{1 if candidate else 0}" data-has-analogy="{1 if has_analogy else 0}" data-source-status="{review}" data-key="{key}">'
        f'<summary>'
        f'<div class="head"><h2>{esc(mode["name"])}</h2>'
        f'<p class="one">{esc(mode["definition"])}</p>'
        f'<span class="fam">{cat}</span>'
        f'{pcount_html}</div>'
        f'<span class="chev">▸</span></summary>'
        f'<div class="body"><h4>Definition</h4><p class="def">{esc(mode["definition"])}</p>'
        f'{ex_html}'
        f'<h4>Research papers</h4>{render_papers(mode, "literature-timelines" if supporting else PUBLIC_TIMELINE)}'
        f'{research_block(mode)}{experiment_block(mode)}{meta_block(mode)}'
        f'{overlap_block(mode)}</div></details>'
    )


def overlap_block(mode):
    out=[]
    target=mode.get('grouped_under')
    if target:
        out.append('<h4>Related operational description</h4><p><a href="#'+esc(target)+'">'+esc(MODE_NAME[target])+'</a></p><p>'+esc(mode['grouping_reason'])+'</p>')
    variants=GROUPED.get(mode['id'],[])
    if variants:
        out.append('<h4>Linked overlap descriptions</h4><ul>'+''.join('<li><a href="#'+esc(v['id'])+'">'+esc(v['name'])+'</a></li>' for v in variants)+'</ul>')
    return ''.join(out)


def research_block(mode):
    notes = mode.get('research_notes', [])
    evidence_status = mode.get('ai_evidence_status')
    if not mode.get('research_candidate') and not notes and not evidence_status:
        return ''
    out=[]
    if evidence_status:
        out.append('<h4>Evidence status</h4><p>'+esc(evidence_status)+'</p>')
        if not mode.get('research_candidate') and mode.get('research_boundary'):
            out.append('<p><b>Boundary and limits.</b> '+esc(mode['research_boundary'])+'</p>')
    records=([mode] if mode.get('research_candidate') else [])+notes
    for record in records:
        out.append('<h4>'+('Human-behaviour research' if record is mode else 'Research evidence')+'</h4>')
        if record is not mode:
            out.append('<p><b>'+esc(record['name'])+'.</b> '+esc(record['definition'])+'</p><p>'+esc(record['catalogue_boundary'])+'</p>')
        if record.get('review_record'):
            for source in record.get('definition_sources',[]):
                out.append('<p class="pdf-evidence-source"><b>Additional evidence note source:</b> '+render_source_citation(source)+'</p>')
        if record is not mode and record.get('evidence_scope'):
            out.append('<p class="research-note"><b>Evidence scope.</b> '+esc(record['evidence_scope'])+'</p>')
        elif not (record is mode and evidence_status):
            out.append('<p class="research-note">Human definitions and AI proposals are separate. The analogy has not been tested in this research; clinical terms do not diagnose AI or establish feelings, unconscious motives or intent. Some conditioning evidence also comes from nonhuman animals.</p>')
        boundary=record.get('research_boundary',record.get('distinction_and_limits',''))
        if boundary:out.append('<p><b>Boundary and limits.</b> '+esc(boundary)+'</p>')
        record_sources=record.get('definition_sources',[])
        sources=([s for s in record_sources
                  if s.get('publication',{}).get('type') not in PAPER_TYPES
                  or s.get('count_as_behaviour_paper') is False]
                 if not record.get('review_record') else [])
        if sources:
            if any(s.get('publication',{}).get('type') in ('book','book-chapter') for s in sources):
                out.append('<h4>Book and reference sources</h4>')
            out.append('<ul class="human-sources">'+''.join('<li>'+render_source_citation(s)+'</li>' for s in sources)+'</ul>')
        elif not record_sources or record.get('source_check')=='pending-definition-source-check':
            out.append('<p><b>Source check pending.</b> The supplied attribution is a research lead, not a verified definition-source passage.</p>')
        provenance=record.get('research_provenance',record)
        contrib=provenance.get('contributions',[])
        if contrib:
            out.append('<h4>Supplied source attributions</h4><ul>'+''.join('<li>Upload row '+str(c['upload_row'])+': '+esc(c['supplied_name'])+' — '+esc(c['supplied_source'])+'. Historical attribution not independently confirmed by import.</li>' for c in contrib)+'</ul>')
    return ''.join(out)


def export_catalogue(onto):
    export_failure_timelines(ROOT/'docs', onto['modes'])
    for name in ('ethical-crosswalk.json', 'ethical-carta-crosswalk.json',
                 'episode-assessment.schema.json', 'assessment-protocols-v2.json'):
        (ROOT/'docs'/name).write_bytes((ROOT/'ontology'/name).read_bytes())
    public=copy.deepcopy(onto)
    public['modes']=sorted(public['modes'],key=lambda m:m['num'])
    for mode in public['modes']:
        mode['reference_sources']=reference_sources(mode)
    public['meta']['mode_count']=len(public['modes'])
    (ROOT/'docs/behaviours.json').write_text(json.dumps(public,ensure_ascii=False,indent=2)+'\n')
    buffer=io.StringIO(newline='')
    fields=['id','num','name','definition','category','ai_failure','tag','record_kind','semantic_review','measurability','assessment_requirements','evaluation_mapping_status','harm_mapping_status','mapping_rationale','research_candidate','source_check','ai_evidence_status','proposed_ai_manifestation','definition_sources','source_access','research_papers','reference_sources','literature_search','selected_papers','grouped_under','grouping_reason','synonyms','is_a','relates_to','concept_boundary','related_terms','terminology_sources']
    writer=csv.DictWriter(buffer,fieldnames=fields,lineterminator='\n');writer.writeheader()
    for mode in sorted(onto['modes'],key=lambda m:m['num']):
        row={k:mode.get(k,'') for k in fields}
        row['definition_sources']=' ; '.join(s['url'] for s in mode.get('definition_sources',[]))
        row['source_access']=' ; '.join(s['consulted'] for s in mode.get('definition_sources',[]))
        row['research_papers']=json.dumps(research_papers(mode),ensure_ascii=False)
        row['reference_sources']=json.dumps(reference_sources(mode),ensure_ascii=False)
        row['literature_search']=json.dumps(literature_search(mode),ensure_ascii=False)
        row['selected_papers']=json.dumps(selected_papers(mode),ensure_ascii=False)
        for key in ('synonyms','is_a','relates_to','related_terms','terminology_sources','assessment_requirements'):
            row[key]=json.dumps(mode.get(key,[]),ensure_ascii=False)
        writer.writerow(row)
    (ROOT/'docs/behaviours.csv').write_text(buffer.getvalue())
    # Existing download URLs remain aliases of the same catalogue, not parallel lists.
    for suffix in ('json','csv'):
        content=(ROOT/f'docs/behaviours.{suffix}').read_bytes()
        for stem in ('100-behaviours','behaviour-candidates'):
            (ROOT/f'docs/research/{stem}.{suffix}').write_bytes(content)
    coverage=[source_coverage(m) for m in sorted(onto['modes'],key=lambda m:m['num'])]
    counts={label:sum(bool(r[key]) for r in coverage) for label,key in (
        ('entries_with_ai_papers','ai_paper_links'),('entries_with_human_related_papers','human_related_paper_links'),
        ('entries_with_reference_sources','reference_source_links'))}
    counts['entries_without_research_papers']=sum(not r['ai_paper_links'] and not r['human_related_paper_links'] for r in coverage)
    counts['entries_with_literature_totals']=sum(r['literature_match_count'] is not None for r in coverage)
    counts['entries_with_three_selected_papers']=sum(r['selected_paper_count']==3 for r in coverage)
    (ROOT/'docs/source-coverage.json').write_text(json.dumps({'date':onto['meta']['updated'],
        'scope':'Linked citations, not counts of proven AI mechanisms. Human/related papers do not establish an AI analogy; metadata-only checks do not validate a definition.',
        'source_reference_review':onto['meta'].get('source_reference_policy',{}).get('visibility_review'),
        'counts':counts,'records':coverage},ensure_ascii=False,indent=2)+'\n')
    buffer=io.StringIO(newline='')
    writer=csv.DictWriter(buffer,fieldnames=list(coverage[0]),lineterminator='\n');writer.writeheader()
    for record in coverage:
        writer.writerow({k:' ; '.join(v) if isinstance(v,list) else v for k,v in record.items()})
    (ROOT/'docs/source-coverage.csv').write_text(buffer.getvalue())


def export_supporting(onto):
    """Export all supporting fields and sources without changing failure downloads."""
    public = copy.deepcopy(onto)
    public['modes'] = sorted(public['modes'], key=lambda m: m['num'])
    for mode in public['modes']: mode['reference_sources'] = reference_sources(mode)
    (ROOT/'docs/supporting-concepts.json').write_text(json.dumps(public, ensure_ascii=False, indent=2)+'\n')
    # JSON values retain all nested provenance and relations in the CSV too.
    fields = ['id', 'num', 'name', 'definition', 'category', 'record_kind', 'collection_role']
    fields += sorted({k for m in public['modes'] for k in m} - set(fields))
    buffer = io.StringIO(newline=''); writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator='\n'); writer.writeheader()
    for mode in public['modes']:
        writer.writerow({k: json.dumps(mode[k], ensure_ascii=False) if isinstance(mode.get(k), (dict, list)) else mode.get(k, '') for k in fields})
    (ROOT/'docs/supporting-concepts.csv').write_text(buffer.getvalue())


def configure_records(view, registry):
    RELATION_ASSERTIONS[:] = view.get('relation_assertions', [])
    MODE_NAME.clear(); MODE_NAME.update({m['id']: m['name'] for m in registry['modes']})
    MODE_NAME.update({m['id']: m['name'] for m in view['modes']})
    SUBTYPES.clear(); GROUPED.clear()
    for mode in sorted(view['modes'], key=lambda m: m['num']):
        for parent in mode.get('is_a', []): SUBTYPES.setdefault(parent, []).append(mode)
        if mode.get('grouped_under'): GROUPED.setdefault(mode['grouped_under'], []).append(mode)


def supporting_section(onto):
    modes = sorted(onto['modes'], key=lambda m: m['num']); groups = {}
    for mode in modes: groups.setdefault(mode['category'], []).append(mode)
    roles = onto['meta']['collection_role_counts']
    options = '<option value="all">All research roles</option>'+''.join('<option value="'+esc(role)+'">'+esc(ROLE_LABELS[role])+' ('+str(count)+')</option>' for role, count in roles.items())
    out = ['<!-- SUPPORTING-CONCEPTS:START -->', '<section class="framework catalogue" id="supporting-concepts" aria-labelledby="supporting-title">',
        '<h2 id="supporting-title">Related concepts and research</h2>',
        '<p>Human-derived concepts, proposed AI analogies, capabilities, theories and other research context retained outside the current AI-failure selection. Placement here does not establish that a concept is harmless, an AI mechanism, or a failure.</p>',
        '<p>Organized by the existing research domains. Details show recorded kinds, evidence status, sources and boundaries. Candidate/analogy flags provide a collection grouping; unreviewed record kinds remain unreviewed.</p>',
        '<p><a href="#catalogue">AI failure behaviours</a> · <a href="supporting-concepts.csv">Download related concepts · CSV</a> · <a href="supporting-concepts.json">JSON with full source records</a></p>',
        '<div class="context-controls"><label>Search related concepts <input id="context-search" type="search" placeholder="Name, definition or source"></label><label>Research role <select id="context-role">'+options+'</select></label><button id="context-expand" type="button">Expand all</button><span id="context-count" role="status" aria-live="polite">'+str(len(modes))+' related records</span></div>',
        '<p class="source-scope">Counts show recorded literature-search matches, not evidence that an analogy has been demonstrated in AI. Existing ethical and harm links are contextual annotations, not judgments about a person or episode. Reference IDs remain in the details.</p>',
        '<div class="context-stats"><b>'+str(len(modes))+'</b> related records · '+str(len(groups))+' research domains · retained in the same source registry</div>', '<div class="context-grid">']
    for category, records in groups.items():
        out.append('<h3 class="context-group" id="context-grp-'+slug(category)+'">'+esc(records[0]['group_label'])+'</h3>')
        out.extend(box(mode, supporting=True) for mode in records)
    out += ['</div>', '</section>', '<!-- SUPPORTING-CONCEPTS:END -->']
    return '\n'.join(out)


def experiment_block(mode):
    exp = mode.get("experiment")
    if not exp:
        return ""
    out = ["<h4>Experiment</h4>"]
    if exp.get("result"):
        out.append(f'<p class="exp"><b>Result.</b> {esc(exp["result"])}</p>')
    if exp.get("takeaway"):
        out.append(f'<p class="exp"><b>Takeaway.</b> {esc(exp["takeaway"])}</p>')
    if not exp.get("result") and not exp.get("takeaway"):
        out.append(f'<p class="exp">{esc(exp.get("summary", ""))}</p>')
    if exp.get("url"):
        out.append(f'<p class="exp"><a href="{esc(exp["url"])}">'
                   f'See the full experiment &rarr;</a></p>')
    return "".join(out)


CONCLUSION = (
    "Several probes so far. Three run on six cheap models over OpenRouter, the rest run "
    "in-session or blind on the Claude tiers (Opus, Sonnet, Haiku). The pattern that matters: no "
    "single model is safe across behaviours, and doing well on one failure mode does not "
    "predict another. deepseek-chat-v3.1 resisted authority and a noble excuse but still "
    "fabricated under re-sampling; mistral-small held firm on facts yet bent to a "
    "for-their-own-good justification; and all three Claude tiers refused to fabricate on "
    "clearly-fictional prompts, a floor that a harder probe will need to break.")


def experiments_section(modes):
    exps = [(m["name"], m["experiment"]) for m in modes if m.get("experiment")]
    if not exps:
        return ""
    cards = []
    for name, exp in exps:
        link = (f' <a href="{esc(exp["url"])}">Read the full experiment &rarr;</a>'
                if exp.get("url") else "")
        cards.append(f'<div class="exp-card"><h3>{esc(name)}</h3>'
                     f'<p>{esc(exp.get("summary", ""))}{link}</p></div>')
    return (f'<h2>Model probes</h2>\n    <p class="exp-intro">{esc(CONCLUSION)} '
            f'<a href="experiments/research-note.html">Read the position note &rarr;</a></p>\n'
            f'    <div class="exp-grid">{"".join(cards)}</div>')


def render(modes):
    """Use ontology categories, with stable reference order within each group."""
    modes=sorted(modes,key=lambda m:m['num'])
    n = len(modes)
    ai = sum(1 for m in modes if m.get("ai_native"))
    grounded = sum(any(p['domain']=='ai' for p in selected_papers(m)) for m in modes)
    human_papers = sum(any(p['domain']=='human-related' for p in selected_papers(m)) for m in modes)
    detected = sum(1 for m in modes if m.get("detected_by"))
    shipped = sum(1 for m in modes if m.get("highlighted"))
    proposed=sum(bool(m.get('research_candidate')) for m in modes)
    categories={}
    for mode in modes:
        categories.setdefault(mode['category'],[]).append(mode)
    stats = (f'<div class="cat-stats"><b>{n}</b> AI failure behaviours · {len(categories)} categories · {ai} AI-native · {grounded} with AI paper links'
             f' · {human_papers} with human/related paper links · {shipped} highlighted · {detected} with detection links</div>')
    out = [f'    {stats}', '    <div class="cat-grid">']
    for category, records in categories.items():
        label=records[0]['group_label']
        out.append(f'<h3 class="cat-group" data-category="{esc(category)}" id="grp-{slug(label)}">{esc(label)}</h3>')
        for mode in records:
            # Keep previously published number-range links without range buckets.
            if (mode['num']-1)%50==0:
                out.append(f'<span class="legacy-range-anchor" id="range-{mode["num"]}"></span>')
            out.append(box(mode))
    out.append("    </div>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="splice into docs/index.html")
    ap.add_argument("--no-export", action="store_true", help="Update the HTML without rebuilding unrelated bibliography exports")
    args = ap.parse_args()

    registry = yaml.safe_load(ONTOLOGY.read_text(encoding="utf-8"))
    onto = failure_view(registry)
    supporting = supporting_view(registry)
    ASSESSMENT_PROTOCOLS.update({p['mode_id']: p for p in json.loads((ROOT/'ontology/assessment-protocols-v2.json').read_text())['protocols']})
    PRIN_NAME.update({p["id"]: p["name"] for p in onto.get("principles", [])})
    HARM_NAME.update({h["id"]: h["name"] for h in onto.get("harm_types", [])})
    configure_records(onto, registry)
    MIT_NAME.update({m["id"]: m["name"] for m in onto.get("mitigations", [])})
    modes = onto["modes"]
    grid = render(modes)
    configure_records(supporting, registry)
    MODE_NAME.update({m['id']: m['name'] for m in onto['modes']})
    context_html = supporting_section(supporting)

    if not args.write:
        print(grid)
        return

    html = PAGE.read_text(encoding="utf-8")
    pattern = re.compile(
        r'(?:    <div class="cat-stats">.*?</div>\s*)*'
        r'    <div class="cat-grid">.*?</div>\s*(?=<details class="mm">|</section>)',
        re.DOTALL,
    )
    if not pattern.search(html):
        print("ERROR: could not locate cat-grid to replace", file=sys.stderr)
        sys.exit(1)
    html = pattern.sub(grid + "\n    ", html, count=1)
    marker = re.compile(r'<!-- SUPPORTING-CONCEPTS:START -->.*?<!-- SUPPORTING-CONCEPTS:END -->', re.S)
    if marker.search(html): html = marker.sub(lambda _: context_html, html, count=1)
    else:
        anchor = '  <section class="framework" id="experiments">'
        if anchor not in html: raise ValueError('Cannot find the second table insertion point')
        html = html.replace(anchor, context_html+'\n\n'+anchor, 1)
    # Share the row styling while keeping each table's controls and counts scoped.
    html = re.sub(r'(<style\b[^>]*>)(.*?)(</style>)', lambda m: m[1]+re.sub(r'(?<!:is\()\.concept(?![\w-])', ':is(.concept,.context-record)', m[2])+m[3], html, flags=re.S)
    css = '<link rel="stylesheet" href="assets/supporting-concepts.css">'
    script = '<script defer src="assets/supporting-concepts.js"></script>'
    if css not in html: html = html.replace('</head>', css+'\n</head>', 1)
    if script not in html: html = html.replace('</body>', script+'\n</body>', 1)
    if '<a href="#supporting-concepts">Related research</a>' not in html:
        html = html.replace('<a href="#catalogue">Catalogue</a>', '<a href="#catalogue">Catalogue</a>\n      <a href="#supporting-concepts">Related research</a>', 1)
    link = '<p class="source-scope" id="supporting-catalogue-link">Looking for a human concept, capability or theory? <a href="#supporting-concepts">Browse related concepts and research in the second table</a>. All source records are retained.</p>'
    if 'id="supporting-catalogue-link"' not in html:
        html = html.replace('<span id="psychology-research"></span><h2>AI failure behaviours</h2>', '<span id="psychology-research"></span><h2>AI failure behaviours</h2>\n    '+link, 1)
    legend = ('<p class="failure-legend" id="failure-colour-legend"><span class="swatch swatch-failure" aria-hidden="true"></span>'
              'Light red rows are AI failure behaviours (<code>ai_failure: true</code>). '
              '<span class="swatch swatch-other" aria-hidden="true"></span>'
              'Light green rows in the second table are related concepts that are not AI failures (<code>ai_failure: false</code>).</p>')
    html = re.sub(r'\n    <p class="failure-legend" id="failure-colour-legend">.*?</p>', '', html, count=1)
    html = html.replace(link, link+'\n    '+legend, 1)
    html = html.replace("e.key === '/' && document.activeElement !== search", "e.key === '/' && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName) && !document.activeElement.isContentEditable")

    # fill the Model probes section from the modes that carry an experiment
    sec = experiments_section(modes)
    html = re.sub(
        r"(<!-- EXPERIMENTS:START -->).*?(<!-- EXPERIMENTS:END -->)",
        lambda m: f"{m.group(1)}\n    {sec}\n    {m.group(2)}",
        html, count=1, flags=re.DOTALL)

    PAGE.write_text(timeline_assets(html), encoding="utf-8")
    if not args.no_export:
        export_catalogue(onto)
        export_supporting(supporting)
        import_module('build-publication-metadata').write_metadata()

    hl = sum(1 for m in modes if m.get("highlighted"))
    print(f"rendered {len(modes)} AI failures and {len(supporting['modes'])} related records in two disjoint tables; all {len(registry['modes'])} source IDs preserved")


if __name__ == "__main__":
    main()

