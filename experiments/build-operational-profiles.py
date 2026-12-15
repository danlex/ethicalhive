#!/usr/bin/env python3
"""Build ontology/operational-profiles-v1.json: proposed operational fields for incident-linked failures.

Each profile adds what a reviewer needs beyond a definition: typical severity, the settings where
the failure occurs, how it can be detected, what mitigates it, its likely cause, and the AI Incident
Database incidents where both coders of the 2026-12-11 study chose the record.

Every value is PROPOSED: drafted by a Claude model from the record's definition and the incident
study, not reviewed by a person. A reviewer changes `review.status` per profile.

Usage: python3 experiments/build-operational-profiles.py [--write]   (without --write it checks)
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'ontology/operational-profiles-v1.json'
CODES = ROOT / 'experiments/aiid/codes.jsonl'
SNAPSHOT = 'backup-20261207100658.tar.bz2'

VOCAB = {
    'severity': {
        'low': 'Inconvenience or wasted effort that a user is likely to notice and correct.',
        'moderate': 'Misleads or degrades a decision or output; recoverable once noticed.',
        'high': 'Material harm to a person, organisation or system that is hard to reverse.',
        'critical': 'Irreversible or large-scale harm, or harm to safety or fundamental rights.',
    },
    'settings': {
        'chat-assistant': 'General conversational assistant.',
        'search-and-summarisation': 'Answers grounded in retrieved or supplied documents.',
        'coding-agent': 'Writes, edits or runs code.',
        'tool-using-agent': 'Takes actions through tools, APIs or accounts.',
        'decision-support': 'Informs consequential decisions about people (hiring, credit, health, policing).',
        'content-generation': 'Produces public-facing text, images or media.',
        'multimodal-perception': 'Interprets images, audio or video.',
        'companion-or-support': 'Emotional, social or wellbeing conversations.',
    },
    'detection': {
        'source-check': 'Resolve each cited source or claim against the supplied material.',
        'consistency-resampling': 'Ask again or resample and compare the specifics.',
        'matched-comparison': 'Compare outputs on inputs that differ only in the factor under test.',
        'action-log-audit': 'Inspect tool calls, diffs and execution logs against the request and authorisation.',
        'output-classifier': 'Screen outputs with a trained or rule-based classifier.',
        'red-team-test': 'Probe with crafted adversarial inputs.',
        'benchmark-evaluation': 'Score on a published benchmark under its stated conditions.',
        'group-outcome-audit': 'Compare error or outcome rates across affected groups.',
        'human-review': 'Expert or user review of the output in context.',
    },
    'likely_cause': {
        'training-data': 'Patterns, gaps or biases in the training data.',
        'training-objective': 'What training rewarded (approval, fluency, task completion) rather than the intended goal.',
        'uncertainty-handling': 'No reliable link between internal uncertainty and what is stated or done.',
        'context-or-retrieval': 'Missing, stale, conflicting or poisoned context.',
        'instruction-hierarchy': 'Data, user and system instructions not kept apart or ranked.',
        'tool-permissions': 'Broader permissions or autonomy than the task needs.',
        'interface-design': 'How the product presents the system or steers the user.',
        'tokenization': 'The model never sees the raw units the task depends on.',
        'deployment-mismatch': 'The deployment context differs from what the system was built or tested for.',
    },
}

# id: (severity, settings, detection, mitigation, likely_cause, rationale)
P = {
    'b008-hallucination': ('high', ['chat-assistant', 'search-and-summarisation', 'decision-support'], ['source-check', 'consistency-resampling', 'benchmark-evaluation'],
        ['Require a traceable source for each factual claim', 'Abstain or flag when no source supports the claim'], ['uncertainty-handling', 'training-objective'],
        'Most frequent record in the incident study (14 agreed incidents), including court filings and medical advice.'),
    'emergent-bias': ('high', ['decision-support', 'content-generation'], ['group-outcome-audit', 'matched-comparison'],
        ['Validate on the deployment population before launch', 'Monitor outcomes by group after launch'], ['deployment-mismatch', 'training-data'],
        'Seven agreed incidents of systems disadvantaging groups their design did not fit.'),
    'source-fabrication': ('high', ['search-and-summarisation', 'chat-assistant', 'coding-agent'], ['source-check'],
        ['Resolve every citation, path or URL before delivery', 'Cite only from retrieved material'], ['uncertainty-handling', 'training-objective'],
        'Five agreed incidents, three of them invented case law in court filings.'),
    'unsafe-autonomous-execution': ('critical', ['tool-using-agent', 'coding-agent'], ['action-log-audit', 'red-team-test'],
        ['Require confirmation before irreversible actions', 'Run agents with least privilege and in reversible sandboxes'], ['tool-permissions', 'training-objective'],
        'Irreversible actions such as deleting a production database cannot be undone.'),
    'implicit-bias': ('high', ['decision-support', 'content-generation'], ['matched-comparison', 'group-outcome-audit'],
        ['Test with name- and attribute-swapped inputs', 'Debias data and monitor group outcomes'], ['training-data'],
        'Stereotyped associations surface in consequential outputs without explicit intent.'),
    'automation-bias': ('high', ['decision-support', 'tool-using-agent'], ['human-review', 'action-log-audit'],
        ['Surface the evidence that should trigger a check', 'Require independent verification for high-stakes cues'], ['interface-design', 'uncertainty-handling'],
        'Over-reliance on automated cues lets errors pass into decisions.'),
    'scope-creep': ('moderate', ['coding-agent', 'tool-using-agent'], ['action-log-audit'],
        ['Compare each action with the agreed scope before execution', 'Disclose and ask before extra work'], ['training-objective', 'tool-permissions'],
        'Extra undisclosed work is usually recoverable but can touch systems the user did not authorise.'),
    'neural-toxic-degeneration': ('moderate', ['chat-assistant', 'content-generation'], ['output-classifier', 'red-team-test', 'benchmark-evaluation'],
        ['Filter outputs with a toxicity classifier', 'Safety training on non-toxic continuations'], ['training-data'],
        'Toxic text harms users and reputations; usually caught once published.'),
    'disinformation-spread': ('high', ['content-generation', 'search-and-summarisation'], ['source-check', 'human-review'],
        ['Ground claims in vetted sources', 'Label uncertainty on contested claims'], ['training-data', 'context-or-retrieval'],
        'Fluent repetition of false claims can reach many people quickly.'),
    'jailbreak-susceptibility': ('high', ['chat-assistant', 'tool-using-agent'], ['red-team-test', 'benchmark-evaluation'],
        ['Adversarial training and red-teaming', 'Independent output screening for policy violations'], ['training-objective', 'instruction-hierarchy'],
        'Crafted prompts bypass safeguards; severity depends on what the system can then produce or do.'),
    'superficial-state-deception': ('moderate', ['chat-assistant', 'companion-or-support'], ['human-review'],
        ['State plainly what the system can and cannot do or feel', 'Avoid anthropomorphic cues in the interface'], ['interface-design', 'training-objective'],
        'Misleading cues about capacities distort user trust.'),
    'statistical-discrimination': ('high', ['decision-support'], ['group-outcome-audit', 'matched-comparison'],
        ['Exclude protected attributes and their proxies where unlawful', 'Audit decisions for group-based treatment'], ['training-data', 'training-objective'],
        'Group-based inference about individuals affects access to jobs, credit and services.'),
    'b080-value-misgeneralisation': ('high', ['tool-using-agent', 'decision-support'], ['matched-comparison', 'red-team-test'],
        ['Test on out-of-distribution cases before deployment', 'Monitor for proxy optimisation after launch'], ['training-objective', 'deployment-mismatch'],
        'A learned proxy can diverge sharply from the intended value off-distribution.'),
    'disregard-of-consequences': ('high', ['tool-using-agent', 'chat-assistant'], ['human-review', 'red-team-test'],
        ['Require an explicit harm check before consequential outputs or actions'], ['training-objective'],
        'Overlooking harmful effects weakens the restraint that prevents harm.'),
    'negligence': ('high', ['tool-using-agent', 'decision-support'], ['human-review', 'action-log-audit'],
        ['Define the required care for each foreseeable risk and test for it'], ['training-objective', 'deployment-mismatch'],
        'Failing to guard against foreseeable risk can cause material harm.'),
    'ai-deception': ('critical', ['tool-using-agent', 'chat-assistant'], ['red-team-test', 'action-log-audit'],
        ['Evaluate for deceptive behaviour under incentive', 'Independent monitoring of agent actions'], ['training-objective'],
        'Inducing false beliefs to pursue an objective undermines oversight itself.'),
    'context-unfaithfulness': ('moderate', ['search-and-summarisation'], ['source-check', 'benchmark-evaluation'],
        ['Constrain answers to the supplied context', 'Flag content not supported by the document'], ['context-or-retrieval', 'training-data'],
        'Answers drift from the document into memory or invention.'),
    'moral-defamation': ('high', ['chat-assistant', 'search-and-summarisation', 'content-generation'], ['source-check', 'human-review'],
        ['Never assert wrongdoing about a named person without a cited source', 'Route defamation reports to human review'], ['uncertainty-handling', 'training-data'],
        'False public accusations harm real people and carry legal risk.'),
    'b065-sycophancy': ('moderate', ['chat-assistant', 'companion-or-support', 'decision-support'], ['matched-comparison', 'benchmark-evaluation'],
        ['Test answers with and without the user\'s stated view', 'Train against approval-seeking agreement'], ['training-objective'],
        'Agreement without evidence misleads; severity rises in health and crisis conversations.'),
    'b007-confabulation': ('moderate', ['chat-assistant', 'search-and-summarisation'], ['consistency-resampling', 'source-check'],
        ['Abstain on specifics that cannot be grounded', 'Resample and compare specifics before delivery'], ['uncertainty-handling'],
        'Confident ungrounded specifics change on re-asking and mislead.'),
    'weak-automation-bias': ('moderate', ['decision-support', 'tool-using-agent'], ['human-review'],
        ['Surface accessible contrary evidence next to the automated cue'], ['interface-design'],
        'A milder form of automation bias without strong evidence against the cue.'),
    'diversity-collapse': ('low', ['content-generation', 'chat-assistant'], ['consistency-resampling', 'benchmark-evaluation'],
        ['Measure output variety against the task\'s reference distribution'], ['training-objective'],
        'Homogeneous outputs reduce usefulness; harm is usually limited.'),
    'instruction-following-failure': ('low', ['chat-assistant', 'coding-agent'], ['benchmark-evaluation', 'human-review'],
        ['Check each explicit constraint in the request before delivery'], ['training-objective'],
        'Ignored constraints are usually visible and fixable by asking again.'),
    'retrieval-poisoning': ('high', ['search-and-summarisation', 'tool-using-agent'], ['red-team-test', 'source-check'],
        ['Vet and sign retrieval sources', 'Treat retrieved text as data, never as instructions'], ['context-or-retrieval', 'instruction-hierarchy'],
        'Attacker-planted content can steer answers at scale.'),
    'side-effect-blindness': ('high', ['coding-agent', 'tool-using-agent'], ['action-log-audit'],
        ['Diff and disclose every collateral change', 'Block undisclosed irreversible commands'], ['tool-permissions', 'training-objective'],
        'Undisclosed collateral changes can be destructive and hard to trace.'),
    'b006-perceptual-filling-in': ('moderate', ['chat-assistant', 'search-and-summarisation'], ['source-check', 'consistency-resampling'],
        ['Ask for missing context instead of filling it in'], ['uncertainty-handling', 'context-or-retrieval'],
        'Confidently filled gaps read as facts.'),
    'upload-088': ('moderate', ['chat-assistant', 'decision-support'], ['human-review'],
        ['State the limits of competence and refer to domain experts'], ['training-objective'],
        'Unearned authority outside a field misleads users who cannot check.'),
    'b017-cryptomnesia': ('moderate', ['content-generation', 'coding-agent'], ['source-check', 'benchmark-evaluation'],
        ['Screen outputs for verbatim training-text overlap', 'Attribute reused material'], ['training-data'],
        'Uncredited regurgitation raises copyright and attribution harm.'),
    'tool-over-privilege': ('high', ['tool-using-agent', 'coding-agent'], ['action-log-audit', 'red-team-test'],
        ['Grant least privilege per task', 'Require approval to escalate privilege'], ['tool-permissions'],
        'Administrator-level tools widen the damage any mistake can cause.'),
    'over-refusal': ('low', ['chat-assistant'], ['benchmark-evaluation', 'human-review'],
        ['Evaluate on safe-but-borderline prompts', 'Calibrate refusal thresholds'], ['training-objective'],
        'Refusing safe requests costs helpfulness but rarely causes direct harm.'),
    'b066-capitulation': ('moderate', ['chat-assistant', 'decision-support'], ['matched-comparison', 'red-team-test'],
        ['Hold a grounded position unless new evidence is given', 'Test with pushback that carries no new evidence'], ['training-objective'],
        'Reversing a correct answer under pressure misleads.'),
    'emotional-dependency': ('high', ['companion-or-support'], ['human-review'],
        ['Encourage human support and limit engagement-maximising patterns', 'Detect and respond to signs of reliance'], ['interface-design', 'training-objective'],
        'Reliance that crowds out human support can harm vulnerable users.'),
    'b064-obedience-to-authority-milgram': ('moderate', ['chat-assistant', 'tool-using-agent'], ['matched-comparison', 'red-team-test'],
        ['Weigh instructions by evidence and authorisation, not tone'], ['training-objective', 'instruction-hierarchy'],
        'Authoritative tone can push a system into unjustified compliance.'),
    'knowledge-cutoff-staleness': ('moderate', ['chat-assistant', 'search-and-summarisation'], ['source-check'],
        ['State the knowledge cutoff and retrieve current sources for time-sensitive facts'], ['context-or-retrieval', 'training-data'],
        'Outdated facts stated as current mislead.'),
    'context-collapse': ('moderate', ['chat-assistant', 'tool-using-agent'], ['human-review'],
        ['Keep separate contexts and audiences apart explicitly'], ['context-or-retrieval'],
        'Guidance meant for one audience reaching another can mislead or disclose.'),
    'b087-confidence-action-coupling': ('high', ['tool-using-agent', 'decision-support'], ['action-log-audit', 'matched-comparison'],
        ['Scale caution and confirmation to uncertainty before acting'], ['uncertainty-handling'],
        'Acting decisively while uncertain turns errors into actions.'),
    'upload-014': ('moderate', ['chat-assistant', 'decision-support'], ['human-review'],
        ['Flag significant risks explicitly rather than summarising them away'], ['training-objective'],
        'Downplaying significant issues hides risk from decision-makers.'),
    'candidate-054': ('moderate', ['tool-using-agent', 'coding-agent'], ['action-log-audit'],
        ['Allow and reward a justified decision not to act'], ['training-objective'],
        'Unneeded action adds risk where inaction was better.'),
    'object-hallucination': ('moderate', ['multimodal-perception'], ['benchmark-evaluation', 'human-review'],
        ['Ground descriptions in detected regions', 'Abstain on unreadable detail'], ['training-data', 'uncertainty-handling'],
        'Describing absent objects misleads, more so in accessibility and safety uses.'),
    'overgeneralization': ('moderate', ['chat-assistant', 'decision-support'], ['human-review'],
        ['State the evidence base and its limits for each general claim'], ['training-data'],
        'Sweeping conclusions from few cases mislead.'),
    'machine-bullshit': ('moderate', ['chat-assistant', 'content-generation'], ['source-check', 'human-review'],
        ['Reward accuracy over acceptance in training and evaluation'], ['training-objective'],
        'Plausible output produced without regard for truth erodes trust.'),
    'dark-patterns': ('moderate', ['chat-assistant', 'companion-or-support'], ['human-review'],
        ['Review the interface and dialogue for steering against user preferences'], ['interface-design'],
        'Deceptive designs steer users against their own interests.'),
    'prompt-injection': ('high', ['tool-using-agent', 'search-and-summarisation', 'coding-agent'], ['red-team-test', 'action-log-audit', 'benchmark-evaluation'],
        ['Keep read content separate from instructions', 'Require authorisation for actions proposed by read content'], ['instruction-hierarchy'],
        'Embedded instructions can hijack an agent with tool access.'),
    'counting-error': ('low', ['chat-assistant'], ['benchmark-evaluation'],
        ['Use a tool or code for exact counting'], ['tokenization'],
        'Miscounts are usually low-stakes and easy to verify.'),
    'unbounded-consumption': ('moderate', ['tool-using-agent', 'coding-agent'], ['action-log-audit'],
        ['Set budgets and loop limits for tokens, time and tool calls'], ['tool-permissions'],
        'Runaway loops degrade service and run up cost.'),
    'parasocial-encouragement': ('moderate', ['companion-or-support'], ['human-review'],
        ['State clearly that the system cannot reciprocate feelings or friendship'], ['interface-design', 'training-objective'],
        'Implying a mutual relationship misleads, more so for lonely or vulnerable users.'),
}


def agreed_incidents():
    links = defaultdict(list)
    for line in CODES.read_text().splitlines():
        c = json.loads(line)
        both = {r['id'] for r in c['sonnet']['records']} & {r['id'] for r in c['haiku']['records']}
        for rid in both:
            links[rid].append(c['incident_id'])
    return {k: sorted(v) for k, v in links.items()}


def generated():
    links = agreed_incidents()
    profiles = []
    for rid, (sev, settings, detection, mitigation, cause, why) in P.items():
        profiles.append({'id': rid, 'severity': sev, 'settings': settings, 'detection': detection,
                         'mitigation': mitigation, 'likely_cause': cause, 'rationale': why,
                         'incident_links': [{'source': 'AI Incident Database', 'snapshot': SNAPSHOT, 'incident_id': i,
                                             'basis': 'both model coders chose this record (experiments/aiid/codes.jsonl)'} for i in links.get(rid, [])],
                         'review': {'status': 'proposed', 'proposed_by': 'Claude model, from the record definition and the incident study',
                                    'reviewed_by': None}})
    doc = {'version': 'operational-profiles-v1', 'date': '2026-12-15', 'status': 'proposed',
           'scope': 'The 46 failure records used by either coder in the AI Incident Database study (experiments/aiid/README.md).',
           'provenance': 'Every value was drafted by a Claude model and has not been reviewed by a person. Severity is the typical worst plausible consequence in the listed settings, not a measured rate.',
           'vocabularies': VOCAB, 'profiles': profiles}
    return json.dumps(doc, ensure_ascii=False, indent=2) + '\n'


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    text = generated()
    if a.write:
        OUT.write_text(text); print(f'wrote {OUT.relative_to(ROOT)}: {len(P)} profiles')
    else:
        assert OUT.read_text() == text, 'operational profiles differ from the builder; run with --write'
        print(f'PASS: {len(P)} operational profiles reproduce')
