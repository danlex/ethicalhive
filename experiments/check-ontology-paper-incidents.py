#!/usr/bin/env python3
"""Check that the AI Incident Database numbers in paper/ontology-paper.md match the study.

Reads experiments/aiid/results.json at the incident-study commit pinned in the paper's
front matter (catalogue_snapshots.incident_study), so later edits to the study cannot
silently change the paper's claims.
"""
import json, re, subprocess
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / 'paper/ontology-paper.md'

def pct(k, n):
    return round(100 * k / n)

def ci(pair):
    return f'{round(pair[0]*100)} to {round(pair[1]*100)}%'

def main():
    text = PAPER.read_text()
    meta = yaml.safe_load(text.split('---\n', 2)[1])
    commit = meta['catalogue_snapshots']['incident_study']
    r = json.loads(subprocess.run(['git', 'show', f'{commit}:experiments/aiid/results.json'], cwd=ROOT,
                                  capture_output=True, text=True, check=True).stdout)
    n, ai, cov, ex = r['n'], r['ai_behaviour_both'], r['covered_by_both'], r['exact_by_both']
    flat = ' '.join(text.split())
    rows = [
        f'| Agreement on the four scope classes | {r["scope_agreement"]} of {n}, kappa {r["scope_kappa"]} |',
        f'| AI\'s own behaviour failed, both coders | {ai} of {n} ({pct(ai, n)}%, 95% CI {ci(r["ai_behaviour_share_both_ci"])}) |',
        f'| Fitting record found by both coders | {cov} of {ai} ({pct(cov, ai)}%, CI {ci(r["covered_ci"])}) |',
        f'| Exact fit found by both coders | {ex} of {ai} ({pct(ex, ai)}%, CI {ci(r["exact_ci"])}) |',
        f'| At least one record chosen by both | {r["record_overlap"]} of {ai} |',
        f'| Distinct records used by either coder | {r["distinct_records_used"]} of 273 |',
    ]
    for row in rows:
        assert row in text, f'table row differs from study: {row}'
    abstract = ' '.join(str(meta['abstract']).split())
    for phrase in (f'random sample of {n} AI Incident Database incidents', f'judged {ai} to be failures',
                   f'{cov} of them ({pct(cov, ai)}%)', f'only {ex} ({pct(ex, ai)}%)'):
        assert phrase in abstract, f'abstract differs from study: {phrase}'
    top = r['records_agreed'][0]
    assert top['id'] == 'b008-hallucination'
    assert f'hallucination alone accounts for {top["incidents"]} of the {r["record_overlap"]} incidents' in flat
    print(f'PASS: incident-study numbers in the paper match {commit[:7]}:experiments/aiid/results.json.')

if __name__ == '__main__':
    main()
