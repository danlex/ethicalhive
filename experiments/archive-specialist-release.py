#!/usr/bin/env python3
"""Pin v2.10 to the completed content commit and preserve existing paper archives."""
import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--content-commit', required=True); args = parser.parse_args()
    commit = args.content_commit
    assert re.fullmatch('[a-f0-9]{40}', commit), 'Full content commit required'
    for path in ('paper/ontology-paper.md', 'ontology/ethical-ai.yaml', 'experiments/reference-study-v1/reference.json'):
        assert subprocess.check_output(['git', 'show', commit+':'+path], cwd=ROOT) == (ROOT/path).read_bytes(), 'Content differs from its proposed archive commit: '+path
    path = ROOT/'experiments/paper-versions.json'
    manifest = json.loads(path.read_text()); paper = next(p for p in manifest['papers'] if p['key'] == 'ethicalai-benchmark')
    entry = {'version': 'v2.10', 'date': '2026-11-30', 'commit': commit,
             'changelog': ['Added explicit mapping states, scoped relation provenance and a partial ethical-charter crosswalk with indicators and accountable roles.',
                           'Separated task drift from scope creep, removed a contradictory synonym, and distinguished predictive-coding theory, measured signals and contextual citations.',
                           'Disclosed codebook example overlap, anchoring instruction/reference disagreement and confidence-interval assumptions while preserving historical results.',
                           'Released twelve claim-scoped frozen reference cards, sixteen development cases, blank human annotation/adjudication materials and a local graph-assisted list prototype. No human study, independent gold or graph advantage is claimed.']}
    existing = next((v for v in paper['versions'] if v['version'] == 'v2.10'), None)
    assert existing is None or existing == entry, 'Do not overwrite an existing version'
    if existing is None: paper['versions'].insert(0, entry)
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
    provenance = ROOT/'experiments/reference-study-v1/provenance.json'
    text = json.dumps({'definition_snapshot_commit': commit, 'prior_baseline_commit': '3a30f02529a516ae184e97fd77c8da0191a0286a',
                       'scope': 'Pins v1.5 definitions for the frozen reference study; later catalogue growth does not alter this snapshot.'}, indent=2)+'\n'
    assert not provenance.exists() or provenance.read_text() == text, 'Do not repin a published study'
    provenance.write_text(text)
    for command in [
        ['python3', 'experiments/build-reference-study.py', '--write'],
        ['python3', 'experiments/build-paper-versions.py', '--version', 'v2.10'],
        ['python3', 'experiments/build-paper-page.py'],
        ['python3', 'experiments/build-publication-metadata.py', '--write']]:
        subprocess.run(command, cwd=ROOT, check=True)
