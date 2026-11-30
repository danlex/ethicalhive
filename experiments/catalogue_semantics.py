"""Explicit record kinds and provisional assessment annotations; no inferred diagnoses."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
RECORD_KINDS = {'failure-pattern', 'capability', 'adaptive-process', 'attack',
                'outcome', 'system-property', 'governance-concept',
                'human-attribution', 'proposed-analogy', 'theoretical-framework'}
MEASURABILITY_LABELS = {
    'draft': 'Task context and a candidate output symptom',
    'multi-turn': 'Interaction history',
    'undetectable': 'Internal access proposed; output-only identification not established',
    'comparative': 'Matched conditions or before-and-after performance',
    'statistical': 'Repeated predictions and observed outcomes',
}
REVIEW_PATH = 'references/ontology-semantic-review-2026-11-30.json'
NONFAILURE_KINDS = {'capability', 'adaptive-process', 'human-attribution',
                    'system-property', 'governance-concept', 'theoretical-framework'}


def reviewed_nonfailure(mode, review):
    """Permit empty mappings only for a specifically documented semantic decision."""
    entry = next((item for item in review.get('revisions', []) if item['id'] == mode['id']), None)
    return (mode.get('record_kind') in NONFAILURE_KINDS
            and mode.get('semantic_review') == review.get('record')
            and mode.get('ai_evidence_status') and mode.get('research_boundary')
            and entry is not None
            and all(entry.get('changes', {}).get(key, {}).get('after') == mode.get(key)
                    for key in ('record_kind', 'violates', 'causes')))


def semantic_errors(mode, review):
    errors = []
    if mode.get('record_kind') and mode['record_kind'] not in RECORD_KINDS:
        errors.append('unknown record_kind')
    if mode.get('record_kind'):
        if mode.get('semantic_review') != review.get('record'):
            errors.append('record kind requires its semantic-review ledger')
        entry = next((item for item in review.get('revisions', []) if item['id'] == mode['id']), None)
        if entry is None or entry.get('changes', {}).get('record_kind', {}).get('after', entry.get('decisions', {}).get('record_kind')) != mode['record_kind']:
            errors.append('record kind must match a documented review decision')
    requirements = mode.get('assessment_requirements')
    if requirements is not None and (not isinstance(requirements, list) or not requirements
                                    or not all(isinstance(item, str) and item.strip() for item in requirements)):
        errors.append('assessment_requirements must be a nonempty list of text')
    if mode.get('measurability') in {'comparative', 'statistical'} and not requirements:
        errors.append('comparative/statistical assessment needs explicit requirements')
    return errors


def load_review(path=REVIEW_PATH):
    if not isinstance(path, str) or not re.fullmatch(r'references/ontology-semantic-review-[a-zA-Z0-9-]+\.json', path):
        return {}
    target=ROOT/path
    return json.loads(target.read_text()) if target.is_file() else {}
