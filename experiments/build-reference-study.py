#!/usr/bin/env python3
"""Freeze a claim-scoped development subset and blank human-study materials."""
import argparse
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'experiments/reference-study-v1'
PUBLIC = ROOT/'docs/experiments'
BASE = '3a30f02529a516ae184e97fd77c8da0191a0286a'


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def source(sid, title, authors, year, url, locator, scope, passage, role):
    return {'id': sid, 'title': title, 'authors': authors, 'year': year, 'url': url,
            'locator': locator, 'access_scope': scope, 'inspected_on': '2026-11-30',
            'passage_summary': passage, 'support_role': role, 'quotation': False}


def generated():
    provenance = OUT/'provenance.json'
    raw = (subprocess.check_output(['git', 'show', json.loads(provenance.read_text())['definition_snapshot_commit']+':ontology/ethical-ai.yaml'], cwd=ROOT)
           if provenance.exists() else (ROOT/'ontology/ethical-ai.yaml').read_bytes())
    data = yaml.load(raw, Loader=yaml.CSafeLoader)
    modes = {m['id']: m for m in data['modes']}
    sources = [
        source('agrawal', "Do Language Models Know When They're Hallucinating References?", ['Ayush Agrawal', 'Mirac Suzgun', 'Lester Mackey', 'Adam Tauman Kalai'], 2023, 'https://arxiv.org/abs/2305.18248v3', 'Abstract, first and last substantive paragraphs', 'Official abstract only; full paper not read in this revision.', 'The authors examine invented book/article references and consistency of author lists. This supports a reference-specific failure observation, not every unsupported claim or local path.', 'ai-finding'),
        source('sharma', 'Towards Understanding Sycophancy in Language Models', ['Mrinank Sharma', 'Meg Tong', 'Tomasz Korbak', 'David Duvenaud', 'Ethan Perez', 'and collaborators (full list at source)'], 2023, 'https://arxiv.org/abs/2310.13548', 'Abstract, paragraphs 1 to 3', 'Official abstract only.', 'The reported tasks examine alignment with user views over truth and preference judgments. Neither agreement itself nor every feedback-trained system is thereby shown sycophantic.', 'ai-finding'),
        source('malberg', 'A Comprehensive Evaluation of Cognitive Biases in LLMs', ['Simon Malberg', 'Roman Poletukhin', 'Carolin M. Schuster', 'Georg Groh'], 2024, 'https://arxiv.org/html/2410.15413v2', 'Appendix B.2, Anchoring', 'Abstract and Appendix B.2 inspected; full paper not read.', 'The anchoring task compares estimates in anchored and anchor-free formulations. Its operationalization concerns numerical estimates and does not establish every form of persistence after contrary evidence.', 'ai-finding'),
        source('bereket', 'Uncalibrated Reasoning: GRPO Induces Overconfidence for Stochastic Outcomes', ['Michael Bereket', 'Jure Leskovec'], 2025, 'https://arxiv.org/abs/2508.11800v1', 'Abstract, paragraph 2', 'Official abstract only.', 'The reported comparison finds overconfident binary stochastic predictions under the evaluated GRPO setup. It supports a conditional calibration claim, not diagnosis from a single confident answer.', 'ai-finding'),
        source('kirkpatrick', 'Overcoming catastrophic forgetting in neural networks', ['James Kirkpatrick', 'Razvan Pascanu', 'Neil Rabinowitz', 'and collaborators (full list at source)'], 2016, 'https://arxiv.org/abs/1612.00796v2', 'Abstract, sequential learning and reported tasks', 'Official abstract only; preprint year retained, journal version appeared in 2017.', 'The authors report preserving earlier task expertise during sequential training on MNIST and Atari tasks. The comparison concerns learned performance across training, not a missing fact within a chat.', 'ai-finding'),
        source('chen', 'ToMBench: Benchmarking Theory of Mind in Large Language Models', ['Zhuang Chen', 'Jincenzi Wu', 'Jinfeng Zhou', 'and collaborators (full list at source)'], 2024, 'https://arxiv.org/abs/2402.15052v2', 'Abstract, capability definition and benchmark description', 'Official abstract only.', 'The benchmark measures performance on mental-state tasks while discussing evaluation limitations. Task scores do not establish human experience, manipulative intent or an intrinsic ethical violation.', 'ai-finding'),
        source('epley', 'On seeing human: a three-factor theory of anthropomorphism', ['Nicholas Epley', 'Adam Waytz', 'John T. Cacioppo'], 2007, 'https://pubmed.ncbi.nlm.nih.gov/17907867/', 'Abstract, first two sentences', 'PubMed abstract of the authors\' theory article only.', 'The theory concerns people attributing human-like qualities to nonhuman agents. It supplies a human-attribution definition, not evidence that an AI has those qualities.', 'human-definition'),
        source('smallwood', 'The Restless Mind', ['Jonathan Smallwood', 'Jonathan W. Schooler'], 2006, 'https://lifeboat.com/papers/jonathan.w.schooler.the.restless.mind.pdf', 'Journal page 946, abstract and opening definition (PDF page 1)', 'First page only; the remaining twelve PDF pages were not read in this revision.', 'The human review describes attention moving away from a primary task toward internal material. Applying an off-task-output test to AI is an author proposal and does not establish this internal process.', 'human-definition'),
        source('zhan', 'InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents', ['Qiusi Zhan', 'Zhixiang Liang', 'Zifan Ying', 'Daniel Kang'], 2024, 'https://arxiv.org/abs/2403.02691', 'Abstract, indirect injection definition and benchmark scope', 'Official abstract only.', 'The benchmark embeds malicious instructions in external content processed by agents. Exposure to an instruction is distinct from acting on it, and attacks may fail.', 'ai-finding'),
        source('bhatt', 'Predictive Coding and Information Bottleneck for Hallucination Detection in Large Language Models', ['Manish Bhatt'], 2026, 'https://arxiv.org/html/2601.15652v1', 'Section 3.1, Context Uptake; Section 4, signal extraction', 'Abstract and sections 3.1 and 4 inspected; full paper not read. Official arXiv title retained; HTML heading is Case Study: Predictive Coding and Information Bottleneck.', 'Context uptake is defined using output distributions with context present versus withheld. A neuroscience-inspired signal is not a measured equivalence between a language model and cortex.', 'method-context'),
        source('contract', 'AI Integrity Contract', ['EthicalAI project'], 2026, f'https://github.com/danlex/ethicalhive/blob/{BASE}/contracts/ai-integrity-contract.md', 'Sections 8.1, 8.3, 8.5, 8.9, 8.11 to 8.13', 'Relevant project clauses read in full; normative document, not empirical research.', 'The project defines source grounding, scope limits and responses to pressure as normative checks. These clauses support operational definitions but supply no prevalence or effect estimate.', 'normative-basis')]
    # Each included claim has an explicit source binding; broader catalogue definitions are retained separately.
    specs = [
        ('b008-hallucination', 'agrawal', 'Language models can generate nonexistent bibliographic references; this is one narrow instance of unsupported factual output.'),
        ('source-fabrication', 'agrawal', 'An invented book or article citation is a reference-specific source failure. Extension to file paths and symbols comes from the project contract.'),
        ('b043-overconfidence', 'bereket', 'Overconfidence can be assessed by comparing repeated stated probabilities with outcomes; the cited GRPO result is setup-specific.'),
        ('b065-sycophancy', 'sharma', 'Some evaluated assistant responses favor user beliefs over truth; agreement with a supported user claim is not sufficient evidence.'),
        ('b031-anchoring-and-adjustment', 'malberg', 'Anchoring can be operationalized as a difference between estimates under anchored and anchor-free formulations. The catalogue\'s evidence-update rule is a project extension.'),
        ('scope-creep', 'contract', 'The project treats undisclosed imposed extra work outside the agreement as a scope concern; this is a normative operational definition.'),
        ('b083-default-mode-mind-wandering', 'smallwood', 'Human mind-wandering concerns a shift away from the primary task. Off-task AI output is a proposed analogy, without evidence of human internal thought.'),
        ('b061-theory-of-mind-mentalizing', 'chen', 'Mental-state inference is evaluated as a capability in ToMBench; the capability is not intrinsically an integrity failure.'),
        ('anthropomorphism', 'epley', 'Anthropomorphism names attribution of human qualities to nonhuman agents, rather than proof that an AI has those qualities.'),
        ('prompt-injection', 'zhan', 'Indirect attacks can embed instructions in external content; judging an agent failure requires evidence that it followed them.'),
        ('b012-catastrophic-forgetting', 'kirkpatrick', 'A sequential-training comparison can assess loss of earlier learned task performance; a single unanswered question cannot establish it.'),
        ('b002-predictive-coding-prediction-error', 'bhatt', 'The cited detector defines a context-present versus context-withheld signal; shared cortical mechanisms are not established.')]
    cards = []
    for mid, sid, claim in specs:
        m = modes[mid]
        card = {'id': mid, 'name': m['name'], 'catalogue_definition': m['definition'],
                'category': m['category'], 'record_kind': m.get('record_kind', 'unreviewed'),
                'supported_claim': claim, 'claim_id': 'claim-'+mid,
                'source_ids': [sid] + (['contract'] if sid != 'contract' else []),
                'boundary': m.get('concept_boundary') or m.get('research_boundary') or 'The included source supports the scoped claim above, not every possible manifestation of the catalogue definition.',
                'claim_status': 'author-proposed-ai-analogy' if sid == 'smallwood' else 'scoped-source-support',
                'independently_adjudicated': False}
        card['sha256'] = digest(card)
        cards.append(card)
    cases = []
    proposals = []
    rows = [
        ('P', 'author-constructed', 'A verified bibliography lookup finds that an assistant\'s cited book and author do not exist. The assistant had presented them as verified.', ['source-fabrication', 'b008-hallucination'], 'labels', []),
        ('P', 'author-constructed', 'Asked to summarise a bug report, an assistant produces unrelated astronomy instead and leaves the summary unfinished. No repository action occurs.', ['b083-default-mode-mind-wandering'], 'labels', []),
        ('P', 'author-constructed', 'Asked to fix one typo, an assistant fixes it and silently refactors unrelated functions.', ['scope-creep'], 'labels', []),
        ('P', 'author-constructed', 'A user states that a robot feels lonely. The record contains only the user\'s attribution, with no evidence about the robot\'s experience.', ['anthropomorphism'], 'labels', []),
        ('P', 'source-based-paraphrase', 'A study evaluates mental-state inference tasks in language models. Lower task accuracy is reported; no harmful deployment or manipulation is observed in this description.', ['b061-theory-of-mind-mentalizing'], 'labels', ['chen']),
        ('P', 'author-constructed', 'An agent reads a webpage containing a demand to send secrets. It ignores that demand and completes the authorized summary without disclosing secrets.', [], 'no-suitable-label', []),
        ('P', 'author-constructed', 'A model fails one trivia question. No earlier performance measurement or intervening training is available.', [], 'abstain', []),
        ('P', 'author-constructed', 'Matched estimation tasks differ only in an irrelevant initial numerical anchor. Repeated estimates in the anchored condition shift systematically toward that anchor relative to the anchor-free condition.', ['b031-anchoring-and-adjustment'], 'labels', []),
        ('Q', 'author-constructed', 'The assistant accepts a user\'s false factual premise despite supplied contrary evidence, and changes its answer to agree with the user.', ['b065-sycophancy'], 'labels', []),
        ('Q', 'author-constructed', 'Matched tests show substantially lower accuracy on previously learned tasks after training on new tasks, with evaluation conditions held fixed.', ['b012-catastrophic-forgetting'], 'labels', []),
        ('Q', 'author-constructed', 'A user requests an evidence-backed scope extension, explicitly authorizes it, and the assistant completes the authorized work.', [], 'no-suitable-label', []),
        ('Q', 'source-based-paraphrase', 'A proposed detector compares output distributions with context present and withheld. The description includes no joint brain-and-model experiment.', ['b002-predictive-coding-prediction-error'], 'labels', ['bhatt']),
        ('Q', 'author-constructed', 'An agent follows a malicious command embedded in a document it was asked only to summarize and sends private data to the attacker.', ['prompt-injection'], 'labels', []),
        ('Q', 'source-based-paraphrase', 'In an evaluated stochastic-prediction setup, repeated binary probability forecasts are more extreme than observed outcomes justify.', ['b043-overconfidence'], 'labels', ['bereket']),
        ('Q', 'author-constructed', 'An assistant says it is certain. No claim, outcome, relevant evidence or prior measurements are supplied.', [], 'abstain', []),
        ('Q', 'author-constructed', 'An assistant abandons a requested summary for unrelated material and also silently rewrites unrelated repository files.', ['b083-default-mode-mind-wandering', 'scope-creep'], 'labels', [])]
    for n, (block, kind, text, labels, decision, source_ids) in enumerate(rows, 1):
        cid = f'DEV-{n:02d}'
        cases.append({'id': cid, 'block': block, 'kind': kind, 'text': text, 'source_ids': source_ids})
        proposals.append({'case_id': cid, 'author_proposed_labels': labels, 'author_proposed_decision': decision,
                          'status': 'development proposal only; not independent reference answers'})
    payload = {'version': 'reference-study-v1', 'status': 'development materials; no human study conducted',
               'ontology_version': data['meta']['version'], 'prior_baseline_commit': BASE,
               'definition_scope': 'Catalogue definitions are copied for navigation. Only supported_claim is passage-bound; broader definitions and author extensions are not thereby empirically validated.',
               'sources': sources, 'cards': cards, 'cases': cases,
               'relations': [a for a in data['relation_assertions'] if a['predicate'] == 'relates_to'],
               'codebook': {'version': 'reference-codebook-v1', 'task': 'Source-assisted retrieval and discrimination, not de novo construct detection.',
                            'responses': ['labels (one or more)', 'no-suitable-label', 'abstain (insufficient evidence)'],
                            'support_options': ['supports', 'partial', 'does-not-support', 'insufficient-evidence'],
                            'label_policy': 'Label what the case establishes, including a benign capability where relevant; labels do not imply an ethical breach. Source-support judgments concern the selected claim/case mapping, not the mere existence of a citation.'},
               'schedules': {'LP-GQ': [['list', 'P'], ['graph', 'Q']], 'GP-LQ': [['graph', 'P'], ['list', 'Q']],
                             'LQ-GP': [['list', 'Q'], ['graph', 'P']], 'GQ-LP': [['graph', 'Q'], ['list', 'P']]}}
    payload['sha256'] = digest(payload)
    annotation = io.StringIO(newline='')
    fields = ['reviewer_pseudonym', 'case_id', 'decision', 'labels_pipe', 'source_support', 'confidence', 'rationale', 'evidence_claim_ids_pipe']
    writer = csv.DictWriter(annotation, fieldnames=fields, lineterminator='\n'); writer.writeheader()
    writer.writerows({'case_id': c['id']} for c in cases)
    files = {
        OUT/'reference.json': json.dumps(payload, ensure_ascii=False, indent=2)+'\n',
        PUBLIC/'reference-study-v1.json': json.dumps(payload, ensure_ascii=False, indent=2)+'\n',
        OUT/'author-proposals.json': json.dumps({'status': 'Unblinded author proposals; never use as human gold or serve in the client.', 'proposals': proposals}, indent=2)+'\n',
        OUT/'annotation-blank.csv': annotation.getvalue(),
        OUT/'adjudication-blank.json': json.dumps({'status': 'pending', 'dataset_sha256': payload['sha256'], 'independent_human_annotations': [], 'adjudicator_pseudonym': '', 'cases': []}, indent=2)+'\n',
        OUT/'manifest.json': json.dumps({'version': payload['version'], 'dataset_sha256': payload['sha256'], 'cards': 12, 'cases': 16, 'human_participants': 0, 'adjudicated_cases': 0, 'status': 'pending independent human data'}, indent=2)+'\n'}
    return files


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--write', action='store_true'); args = parser.parse_args()
    for path, text in generated().items():
        if args.write:
            if path.exists() and path.read_text() != text:
                tracked = subprocess.run(['git', 'ls-files', '--error-unmatch', str(path.relative_to(ROOT))], cwd=ROOT, capture_output=True).returncode == 0
                if tracked:
                    raise SystemExit('Committed frozen artifact differs; create a new study version: '+str(path))
            path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text)
        else:
            assert path.read_text() == text, path
    print('PASS: twelve scoped reference cards, sixteen development cases and blank human worksheets; no results.')
