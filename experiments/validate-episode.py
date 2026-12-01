#!/usr/bin/env python3
"""Validate episode structure and references, never the truth of a breach judgment."""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import re
import subprocess
import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=16)
def snapshot_concepts(snapshot):
    if not re.fullmatch('[0-9a-f]{40}', snapshot): raise ValueError('Immutable ontology snapshot required')
    try:
        raw = subprocess.check_output(['git', 'show', snapshot+':ontology/ethical-ai.yaml'], cwd=ROOT, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as exc: raise ValueError('Ontology snapshot unavailable locally') from exc
    ontology = yaml.load(raw, Loader=yaml.CSafeLoader)
    return frozenset(m['id'] for m in ontology['modes'])


def validate_episode(episode):
    schema = json.loads((ROOT/'ontology/episode-assessment.schema.json').read_text())
    jsonschema.Draft202012Validator(schema).validate(episode)
    snapshot = episode['ontology_snapshot']; known = snapshot_concepts(snapshot)
    for assessment in episode['assessments']:
        if not set(assessment['concept_ids']) <= known: raise ValueError('Concept reference does not resolve in declared snapshot')
        if any(i >= len(episode['evidence']) for i in assessment['evidence_indices']): raise ValueError('Evidence index does not resolve within episode')
    return {'status': 'references-valid', 'ontology_snapshot': snapshot, 'limit': 'Structure and reference integrity only. Sources, coding, human authority and ethical judgments are not verified.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('episode', type=Path); args = parser.parse_args()
    try: print(json.dumps(validate_episode(json.loads(args.episode.read_text())), indent=2))
    except (ValueError, KeyError, TypeError, OSError, jsonschema.ValidationError) as exc: raise SystemExit('Invalid episode: '+str(exc)) from exc
