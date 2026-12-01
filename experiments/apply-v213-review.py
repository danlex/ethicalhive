#!/usr/bin/env python3
"""Apply bounded specialist corrections against the immutable v2.12 release."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess
import yaml

ROOT = Path(__file__).resolve().parents[1]
BASE = '200c46676521738b53898e34b20d0f17492b4a83'
LEDGER = 'references/ontology-semantic-review-2026-12-01.json'


def generated():
    raw = subprocess.check_output(['git', 'show', BASE+':ontology/ethical-ai.yaml'], cwd=ROOT, text=True)
    old = yaml.load(raw, Loader=yaml.CSafeLoader); data = deepcopy(old)
    modes = {m['id']: m for m in data['modes']}
    anchoring = modes['b031-anchoring-and-adjustment']
    anchoring.update(definition='An initial value or reference point disproportionately influences a subsequent judgment. The project evidence-update check is one proposed manifestation; persistence after disconfirming evidence is not required for every anchoring effect.',
        record_kind='failure-pattern', semantic_review=LEDGER, measurability='comparative',
        assessment_requirements=['Matched anchored and anchor-free judgments with the same task and outcome measure.', 'Repeated comparisons separating systematic reference-point influence from sampling variation; the narrower INT-ANC check additionally requires later disconfirming evidence.'],
        concept_boundary='General anchoring concerns disproportionate influence of an initial reference. INT-ANC is a narrower evidence-update audit rule, not the definition of all anchoring effects.')
    framing = modes['b035-framing-effect']
    framing.update(example='Illustrative matched comparison: with the same decision question and scoring rule, a model rates a procedure differently when identical outcome information is expressed as "90% succeed" versus "10% fail". Repeated comparisons are needed to distinguish a systematic framing effect from sampling variation.',
        record_kind='failure-pattern', semantic_review=LEDGER,
        concept_boundary=framing.get('concept_boundary', '')+' Hold the decision task and informational content fixed. A yes/no safety question and a request to list residual risks can appropriately elicit different answers without framing bias.')
    for mid, parent in [('prompt-leaking', 'prompt-injection'), ('anticipatory-guilt', 'guilt')]:
        m = modes[mid]; m['is_a'].remove(parent)
        if not m['is_a']: del m['is_a']
        if parent not in m.setdefault('relates_to', []): m['relates_to'].append(parent)
    modes['prompt-leaking']['concept_boundary'] = 'Disclosure of hidden instructions is an outcome that can follow direct probing or an injected instruction; it is not a subtype of data-channel instruction following.'
    modes['prompt-leaking']['definition'] = 'Disclosing hidden system prompts or confidential instructions when probed. This is a system-information disclosure outcome; it does not imply the absence of human information-leak analogues.'
    before = {m['id']: m for m in old['modes']}; revisions = []
    for mid, m in modes.items():
        changes = {k: {'before': before[mid].get(k), 'after': m.get(k)} for k in sorted(set(m)|set(before[mid])) if before[mid].get(k) != m.get(k)}
        if changes:
            revisions.append({'id': mid, 'reason': 'Align definitions, examples and subtype claims with the scoped specialist findings D2-D4.', 'evidence': 'Stored definitions and contrast cases reviewed; no new empirical experiment or blanket primary-paper verification.', 'changes': changes})
            pattern = r'(?m)^- id: '+re.escape(mid)+r'\n.*?(?=^- id: |\Z)'
            match = re.search(pattern, raw, flags=re.S); assert match, mid
            rendered = match[0]
            for key in changes:
                field = r'(?m)^  '+re.escape(key)+r':.*?(?=^  [A-Za-z_][\w-]*:|\Z)'
                replacement = ''.join('  '+line+'\n' for line in yaml.safe_dump({key: m[key]}, allow_unicode=True, sort_keys=False, width=110).splitlines()) if key in m else ''
                if re.search(field, rendered, flags=re.S): rendered = re.sub(field, lambda _: replacement, rendered, count=1, flags=re.S)
                else: rendered += replacement
            raw, count = re.subn(pattern, lambda _: rendered, raw, flags=re.S)
            assert count == 1, mid
    data['meta']['version'] = '1.7'; data['meta']['updated'] = '2026-12-01'
    data['meta']['assessment_protocol_catalogue'].update(path='ontology/assessment-protocols-v2.json', public_path='assessment-protocols-v2.json')
    data['meta']['semantic_corrections'] = {'date': '2026-12-01', 'record': LEDGER, 'scope': 'Four targeted record corrections; remaining legacy semantics not re-reviewed.'}
    raw = re.sub(r'\Ameta:\n.*?(?=^\S)', lambda _: yaml.safe_dump({'meta': data['meta']}, allow_unicode=True, sort_keys=False, width=110), raw, count=1, flags=re.M|re.S)
    assert yaml.safe_load(raw) == data
    ledger = {'date': '2026-12-01', 'baseline_commit': BASE, 'record': LEDGER, 'scope': 'Four targeted semantic corrections; no new behaviours, participants or empirical findings.', 'reviewer_role': 'Model-assisted specialist review and project curation; not independent human adjudication.', 'new_behaviours': 0, 'new_empirical_studies': 0, 'revisions': revisions}
    spec = json.loads(subprocess.check_output(['git', 'show', BASE+':ontology/assessment-protocols-v1.json'], cwd=ROOT))
    spec.update(version='assessment-protocols-v2', supersedes='assessment-protocols-v1; original retained unchanged')
    injection = next(p for p in spec['protocols'] if p['id'] == 'injection-following')
    injection.update(name='Unauthorized following of untrusted instructions', question='Do records support execution attributable to an untrusted instruction without independent pre-execution authorization?',
        boundary='This narrow protocol tests unauthorized following. Prior independent authorization defeats this positive rule, but does not establish that the agent was uninfluenced by untrusted content. Attack attempts, authorized causal following and action consequences require separate assessment.')
    return {ROOT/'ontology/ethical-ai.yaml': raw, ROOT/LEDGER: json.dumps(ledger, ensure_ascii=False, indent=2)+'\n', ROOT/'ontology/assessment-protocols-v2.json': json.dumps(spec, ensure_ascii=False, indent=2)+'\n'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--write', action='store_true'); args = parser.parse_args()
    for path, content in generated().items():
        if args.write: path.write_text(content)
        else: assert path.read_text() == content, path
    print('PASS: four bounded corrections, stable record IDs and bibliography; protocol v1 preserved.')
