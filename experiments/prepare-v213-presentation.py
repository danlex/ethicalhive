#!/usr/bin/env python3
"""Update maintained prototype/check links; leave frozen study data untouched."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for name in ('docs/experiments/evidence-checks.html', 'experiments/check-evidence-protocols.py', 'experiments/check-map-evidence.py'):
    path = ROOT/name; text = path.read_text()
    text = text.replace('assessment-protocols-v1', 'assessment-protocols-v2').replace('evidence-study-v1', 'evidence-study-v2')
    if name.endswith('check-evidence-protocols.py'):
        text = text.replace('evidence_source_ids', 'evidence_observation_ids').replace("c['observations'][0]['source_id']", "c['observations'][0]['observation_id']")
    path.write_text(text)
path = ROOT/'docs/experiments/reference-lab.html'; text = path.read_text()
notice = '<p><strong>Historical development materials.</strong> The frozen anchoring card uses the former narrower definition and an unadjudicated positive proposal. Consult the <a href="../#b031-anchoring-and-adjustment">current record</a>; these public cases are not independent gold. New protocol materials are available in the <a href="evidence-checks.html">current evidence prototype</a>.</p>'
if notice not in text: text = text.replace('</header>', notice+'</header>', 1)
path.write_text(text)
path = ROOT/'docs/experiments/evidence-checks.js'; text = path.read_text()
text = text.replace("[['source_id','Source ID or record path']", "[['observation_id','Specific observation ID'],['source_id','Source ID or record path']")
text = text.replace("source.source_id+' · '+source.locator", "(source.observation_id||'manual observation')+' · '+source.source_id+' · '+source.locator")
text = text.replace("function toggleFields(box){const state=", "function toggleFields(box){for(const input of box.querySelectorAll('[data-key=\"observation_id\"]')){if(!input.value)input.value=box.dataset.fact+':'+input.dataset.prefix;}const state=") if "if(!input.value)input.value=box.dataset.fact" not in text else text
path.write_text(text)
print('Updated maintained presentation and checks; archived inputs untouched.')
