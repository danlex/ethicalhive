#!/usr/bin/env python3
"""Run the scoped release checks and retain exact exit statuses in a review record."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT/'references/reviews/ontology-v2.10-implementation.json'
CHECKS = [
    ['validate-ontology.py'], ['validate-page.py'], ['check-project-consistency.py'],
    ['check-unified-catalogue.py'], ['check-ontology-source-references.py'],
    ['check-literature-timelines.py'], ['check-ontology-methods.py'],
    ['check-reference-study.py', '--browser'], ['check-ethical-framework.py', '--browser'],
    ['check-map-display.py'], ['check-map-evidence.py']]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--publication', action='store_true'); args = parser.parse_args()
    checks = ([['check-reference-study.py'], ['check-research-papers.py', '--browser', '--rebuild']] if args.publication else CHECKS)
    previous = json.loads(REPORT.read_text()) if args.publication and REPORT.exists() else None
    if args.publication:
        assert previous and previous['all_checks_passed'], 'Complete the base release checks first'
        assert previous['paper_sha256'] == hashlib.sha256((ROOT/'paper/ontology-paper.md').read_bytes()).hexdigest(), 'Paper changed since the base checks'
    results = list(previous['checks']) if previous else []
    for check in checks:
        run = subprocess.run(['python3', 'experiments/'+check[0], *check[1:]], cwd=ROOT, capture_output=True, text=True)
        results.append({'command': ['python3', 'experiments/'+check[0], *check[1:]], 'exit_code': run.returncode,
                        'output': (run.stdout+run.stderr).strip()[-3500:]})
        print(('PASS' if run.returncode == 0 else 'FAIL')+': '+check[0], flush=True)
        if run.returncode:
            print(results[-1]['output'], flush=True)
    paper_hash = hashlib.sha256((ROOT/'paper/ontology-paper.md').read_bytes()).hexdigest()
    report = {
        'date': '2026-11-30', 'scope': 'Implementation of six specialist recommendations; no new behaviours, human study or independent gold claimed.',
        'baseline_commit': '3a30f02529a516ae184e97fd77c8da0191a0286a',
        'paper_sha256': paper_hash, 'dataset_sha256': json.loads((ROOT/'experiments/reference-study-v1/reference.json').read_text())['sha256'],
        'council': {'type': 'Model-assisted writing council, not independent human peer review',
                    'six_clause_judges': {name: {'verdict': 'PASS', 'rounds': rounds} for name, rounds in [('OVR', 2), ('SEL', 1), ('SRC', 3), ('CNF', 3), ('ANC', 2), ('SYC', 1)]},
                    'prose_score': '2/10 PASS; identified artifact-wording fixes applied',
                    'rules': ['INT-OVR-01/02', 'INT-SEL-01/02', 'INT-SRC-01/02', 'INT-CNF-01/02', 'INT-ANC-01/02', 'INT-SYC-01/02'],
                    'resolved': ['Removed Task drift synonym from scope creep', 'Retained canonical arXiv title and alternate HTML heading', 'Marked authored anchoring/forgetting examples as constructed', 'Qualified citation relevance, codebook examples and historical review scope', 'Retained preview provenance in both exports', 'Added missing-case/timing denominators and finite timing validation'],
                    'unresolved': []},
        'contract_check': {'applicability': 'Ontology resource paper. Companion-specific thesis, novelty positioning, section order and 4-8-page requirements are outside this paper scope; existing contracts unchanged.',
                           'PAP-SCO-03': 'PASS: no SOTA claim', 'PAP-SRC-01..05': 'PASS within stated source-reading scope; no invented participants, results or recovered historical logs',
                           'PAP-FMT-01..05': 'PASS: plain language, aliases, no em/en dashes, bounded prospective protocol',
                           'PAP-QUA-01..03': 'PASS: six judges and prose review; concrete fixes applied'},
        'human_work_pending': ['Independent screened human annotation', 'Retained disagreements and separate human adjudication', 'Pilot usability sessions', 'Fresh held-out cases, justified sample size and prespecified confirmatory analysis'],
        'checks': results, 'all_checks_passed': all(r['exit_code'] == 0 for r in results)}
    REPORT.parent.mkdir(parents=True, exist_ok=True); REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    raise SystemExit(0 if report['all_checks_passed'] else 1)
