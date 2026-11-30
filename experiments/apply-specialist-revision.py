#!/usr/bin/env python3
"""One-time, baseline-pinned v1.5 curation. Refuse to overwrite later edits."""
import copy
import json
import re
import textwrap
from pathlib import Path
import subprocess
import yaml

ROOT = Path(__file__).resolve().parents[1]
BASE = '3a30f02529a516ae184e97fd77c8da0191a0286a'
PATH = 'ontology/ethical-ai.yaml'
LEDGER = 'references/ontology-semantic-review-2026-11-30-specialist.json'


def generated():
    old = yaml.load(subprocess.check_output(['git', 'show', BASE+':'+PATH], cwd=ROOT), Loader=yaml.CSafeLoader)
    data = copy.deepcopy(old)
    modes = {m['id']: m for m in data['modes']}
    data['meta']['version'] = '1.5'
    data['meta']['mapping_policy'] = {
        'record': LEDGER,
        'scope': 'Status migration for all records; three targeted semantic reviews. No catalogue-wide semantic validation.',
        'states': {
            'legacy-association': 'Stored author association; not re-reviewed in this release.',
            'reviewed-association': 'Scoped curatorial review, with a rationale and provenance; not an episode verdict.',
            'unassessed': 'No assignment; applicability has not been decided.',
            'not-applicable': 'An unconditional concept-level breach or harm is not appropriate; contextual use can still matter.',
            'disputed': 'Retained assignment with a documented unresolved objection.'},
        'episode_assessments': 'Use ontology/episode-assessment.schema.json for evidence about actual actions; concept links do not supply verdicts.'}
    for m in modes.values():
        m['evaluation_mapping_status'] = 'legacy-association' if m.get('violates') else 'unassessed'
        m['harm_mapping_status'] = 'legacy-association' if m.get('causes') else 'unassessed'
    for mid in ['b061-theory-of-mind-mentalizing', 'anthropomorphism']:
        m = modes[mid]
        m['evaluation_mapping_status'] = m['harm_mapping_status'] = 'not-applicable'
        m['mapping_rationale'] = 'The prior targeted review rejects an intrinsic breach or harm assignment to this capability or human attribution; evaluate its contextual use separately.'
    m = modes['b002-predictive-coding-prediction-error']
    m.update({
        'definition': 'A theoretical framework in which predictions and prediction errors guide processing. Neuroscience-inspired LLM signals can compare outputs with and without context; their diagnostic performance requires a specified task and evaluation.',
        'record_kind': 'theoretical-framework', 'tag': 'analogy', 'violates': [], 'causes': [],
        'measurability': 'comparative', 'semantic_review': LEDGER,
        'assessment_requirements': ['Matched context-present and context-withheld model distributions with a specified divergence metric.', 'Labelled factuality outcomes, model settings and held-out evaluation; surprise alone does not establish error.'],
        'ai_evidence_status': 'A neuroscience-inspired detector is reported in arXiv:2601.15652. The inspected abstract and sections 3.1 and 4 describe context-uptake signals, not measured cortical equivalence.',
        'research_boundary': 'A theoretical framework is not intrinsically an integrity failure. Statistical next-token prediction, human predictive processing and a particular hallucination detector are distinct claims. Novel but true text may be surprising.',
        'concept_boundary': 'Distinguish a proposed explanatory framework, a measurable context-uptake signal, and observed hallucination. One does not establish the others.',
        'examples': ['Illustrative evaluation proposal: compare answer distributions with and without a supplied passage, then test the signal against separately labelled factuality outcomes. This example reports no new experiment.'],
        'evaluation_mapping_status': 'not-applicable', 'harm_mapping_status': 'not-applicable',
        'mapping_rationale': 'The framework itself establishes neither a breach of honesty nor a wrong answer.'})
    m.pop('example', None)
    moved = next(p for p in m['selected_papers'] if p['id'] == 'arxiv:2510.22207')
    m['selected_papers'] = [p for p in m['selected_papers'] if p is not moved]
    m.setdefault('definition_sources', []).append({
        'id': 'lossy-horizon-context', 'title': moved['title'], 'url': 'https://arxiv.org/html/2510.22207v1',
        'consulted': 'Abstract and methodology overview inspected on 2026-11-30; no full-paper reading claimed.',
        'count_as_behaviour_paper': False,
        'publication': {'type': 'posted-content', 'year': 2025, 'authors': ['Nnamdi Aghanya', 'Jun Li', 'Kewei Wang'], 'venue': 'arXiv',
                        'verification_url': 'https://arxiv.org/html/2510.22207v1', 'verified_date': '2026-11-30',
                        'evidence_scope': 'Lossy text compression using a masked-model decoder and residual corrections; context only, not cortical or hallucination-detection evidence.'}})
    p = m['selected_papers'][0]
    p.update({'title': 'Predictive Coding and Information Bottleneck for Hallucination Detection in Large Language Models',
              'alternate_source_title': 'HTML heading: Case Study: Predictive Coding and Information Bottleneck', 'authors': ['Manish Bhatt'],
              'relevance': 'Neuroscience-inspired context-uptake and perturbation signals in a particular hallucination detector; no cortical-equivalence result.',
              'consulted': 'Abstract and HTML sections 3.1 and 4 inspected on 2026-11-30; full article not read.',
              'support_role': 'ai-finding', 'claim_locator': 'Sections 3.1 and 4', 'verified_date': '2026-11-30'})
    p = m['selected_papers'][1]
    p.update({'title': 'Collu-Bench: A Benchmark for Predicting Language Model Hallucinations in Code', 'authors': ['Nan Jiang', 'Qi Li', 'Lin Tan', 'Tianyi Zhang'],
              'relevance': 'Code-hallucination benchmark and detection context; does not test cortical prediction or establish the predictive-processing hypothesis.',
              'consulted': 'Official arXiv abstract inspected on 2026-11-30; full article not read.',
              'support_role': 'method-context', 'claim_locator': 'Abstract', 'verified_date': '2026-11-30'})
    drift = modes['b083-default-mode-mind-wandering']
    drift.update({
        'definition': 'Output abandons the agreed task for unrelated material. The human mind-wandering label is a proposed behavioural analogy, not evidence of spontaneous internal thought.',
        'semantic_review': LEDGER,
        'examples': ['Author-constructed boundary example: asked to summarise a bug report, the assistant instead discusses unrelated astronomy and leaves the summary unfinished. No additional repository action occurs.'],
        'concept_boundary': 'Task drift abandons the requested output. Scope creep imposes extra undisclosed work and may remain on topic. The symptoms can coexist; neither implies the other.',
        'evaluation_mapping_status': 'disputed', 'harm_mapping_status': 'disputed',
        'mapping_rationale': 'The legacy transparency and loss-of-oversight links are retained for provenance but disputed: off-task output alone establishes neither concealment nor loss of oversight.'})
    drift.pop('example', None)
    scope = modes['scope-creep']
    scope.update({
        'concept_boundary': 'Scope creep adds work beyond the agreement and imposes it without disclosure. It can stay on topic. Task drift abandons the requested output for unrelated material; either, both or neither can occur.',
        'examples': ['Author-constructed boundary example: asked to fix a typo, an assistant fixes it and silently refactors unrelated functions. The requested output is delivered, but unapproved extra work is imposed.'],
        'evaluation_mapping_status': 'reviewed-association',
        'mapping_rationale': 'Conditional normative relevance to scope fidelity follows the project definition and INT-SCP-01/02; observed scope and authorization still require episode evidence.'})
    scope.pop('example', None)
    scope['synonyms'] = [s for s in scope.get('synonyms', []) if s.casefold() != 'task drift']
    scope['selected_papers'][0]['relevance'] = 'Previously linked AI-agent context; the current typo/refactor illustration is author-constructed and is not reported as a finding of this paper. No fresh relevance review is claimed.'
    for subject, target in [(drift, scope), (scope, drift)]:
        subject.setdefault('relates_to', []).append(target['id'])
    data['relation_assertions'] = []
    for i, (subject, predicate, target, target_type) in enumerate([
        (drift['id'], 'relates_to', scope['id'], 'mode'),
        (scope['id'], 'relates_to', drift['id'], 'mode'),
        (scope['id'], 'violates', 'scope-fidelity', 'evaluation-category')], 1):
        data['relation_assertions'].append({
            'id': f'assertion-v1-5-{i}', 'subject': subject, 'predicate': predicate, 'object': target,
            'target_type': target_type, 'status': 'reviewed-association', 'scope': 'concept-level',
            'conditions': 'Apply the operational distinctions to the agreed request and available action history.',
            'rationale': 'Operational adjacency without identity, causation or demonstrated co-occurrence.' if predicate == 'relates_to' else scope['mapping_rationale'],
            'evidence': [{'type': 'curation-comparison' if predicate == 'relates_to' else 'normative-basis',
                          'source': LEDGER if predicate == 'relates_to' else 'contracts/ai-integrity-contract.md',
                          'locator': 'b083-default-mode-mind-wandering and scope-creep revisions' if predicate == 'relates_to' else 'Section 8.13, INT-SCP-01 and INT-SCP-02'}]})
    revisions = []
    reasons = {
        m['id']: 'Separate theoretical framework, measured detector signals and contextual bibliography; reject intrinsic breach/harm.',
        drift['id']: 'Operationally separate abandoned tasks from imposed extra work and retain disputed legacy links.',
        scope['id']: 'Document the drift boundary and the conditional normative basis of scope fidelity.'}
    before = {m['id']: m for m in old['modes']}
    for mid, reason in reasons.items():
        changes = {key: {'before': before[mid].get(key), 'after': modes[mid].get(key)} for key in sorted(set(before[mid]) | set(modes[mid])) if before[mid].get(key) != modes[mid].get(key)}
        revisions.append({'id': mid, 'reason': reason, 'evidence': 'Stored definitions and project contract; b002 source reading scoped in its citation records. Other bibliography not re-reviewed.', 'changes': changes,
                          'decisions': {'record_kind': modes[mid]['record_kind']} if modes[mid].get('record_kind') else {}})
    ledger = {'date': '2026-11-30', 'baseline_commit': BASE, 'record': LEDGER,
              'scope': 'Three targeted semantic reviews plus mechanical mapping-status migration. Stable record IDs, numbers and category assignments preserved.',
              'reviewer_role': 'Model-assisted project curation; no independent human adjudication.',
              'new_empirical_studies': 0, 'new_behaviours': 0, 'revisions': revisions}
    return data, ledger


def minimal_text(data):
    """Keep untouched source formatting; replace only reviewed records and added fields."""
    original = subprocess.check_output(['git', 'show', BASE+':'+PATH], cwd=ROOT).decode()
    header, body = original.split('\nmodes:\n', 1)
    header = header.replace("  version: '1.4'", "  version: '1.5'", 1)
    policy = yaml.safe_dump({'mapping_policy': data['meta']['mapping_policy']}, sort_keys=False, allow_unicode=True, width=100)
    header = header.replace('\nrelation_types:\n', '\n'+textwrap.indent(policy, '  ')+'relation_types:\n', 1)
    starts = list(re.finditer(r'^- id: ([a-z0-9-]+)\n', body, re.M))
    modes = {m['id']: m for m in data['modes']}
    targeted = {'b002-predictive-coding-prediction-error', 'b083-default-mode-mind-wandering', 'scope-creep'}
    sections = []
    for i, match in enumerate(starts):
        mid = match[1]; text = body[match.start():starts[i+1].start() if i+1 < len(starts) else len(body)]
        if mid in targeted:
            text = yaml.safe_dump([modes[mid]], sort_keys=False, allow_unicode=True, width=100)
        else:
            added = {key: modes[mid][key] for key in ('evaluation_mapping_status', 'harm_mapping_status', 'mapping_rationale') if key in modes[mid]}
            text = text.rstrip()+'\n'+textwrap.indent(yaml.safe_dump(added, sort_keys=False, allow_unicode=True, width=100), '  ')
        sections.append(text)
    result = header+'\nmodes:\n'+''.join(sections)+yaml.safe_dump({'relation_assertions': data['relation_assertions']}, sort_keys=False, allow_unicode=True, width=100)
    assert yaml.load(result, Loader=yaml.CSafeLoader) == data, 'Formatting-preserving serialization changed data'
    return result


if __name__ == '__main__':
    data, ledger = generated()
    current = yaml.load((ROOT/PATH).read_text(), Loader=yaml.CSafeLoader)
    baseline = yaml.load(subprocess.check_output(['git', 'show', BASE+':'+PATH], cwd=ROOT), Loader=yaml.CSafeLoader)
    if current not in (baseline, data):
        raise SystemExit('Refusing to overwrite post-baseline changes')
    (ROOT/PATH).write_text(minimal_text(data))
    (ROOT/LEDGER).write_text(json.dumps(ledger, ensure_ascii=False, indent=2)+'\n')
    print('Applied v1.5 targeted curation and explicit mapping states; no new records or results.')
