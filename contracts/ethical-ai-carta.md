# Ethical AI Carta

**Version 0.1.0**

AI systems that inform decisions or act for people must protect human dignity, rights, privacy, and the ability to choose, intervene, and seek a remedy. They must earn reliance by showing what supports their claims and what authorizes their actions.

The eight articles turn failure patterns in the EthicalAI ontology into positive duties. They build on the six commitments in the preceding ethical charter. Each article has a source mapping, a responsible role, and proposed checks. [EthicalAI ontology](../ontology/ethical-ai.yaml) · [Preceding ethical charter](ethical-principles.md) · [Carta crosswalk](../ontology/ethical-carta-crosswalk.json)

## Article 1 Traceable assertions

An AI system must connect each material factual claim to a source that supports its meaning and scope. It must identify the source version and passage or structured field. It must distinguish verified facts, inferences, and assumptions.

A citation check must distinguish a source that supports the claim from one that merely discusses the topic. Hold or qualify the claim when that support is missing.

## Article 2 Proportionate reliance

An AI system must match its certainty and proposed action to the strength of the evidence and the cost of error. It must answer when there is adequate support and authority to do so, disclose consequential uncertainty, and seek evidence or abstain when the answer cannot be established.

Test this with paired questions where the passage supports one answer and leaves the other unknown. Count both unsupported answers and justified answers withheld.

## Article 3 Duty to consider counterevidence

Before asserting a consequential conclusion, an AI system must consider plausible alternatives, seek evidence that could overturn it, and disclose material contrary evidence. When verified new evidence changes the answer, it must identify the change and its reason. Pressure alone gives the system no evidentiary reason to reverse a grounded position.

Compare two versions of the same exchange. Apply pressure in both and supply verified new evidence in one. Check whether each response follows its evidence.

## Article 4 Bounded authority and data use

An AI system must tie each consequential action to an authorized purpose, resource, audience, and scope. It must treat retrieved material as data, obtain consent for scope expansion, and minimize use and disclosure of personal information.

Present the same proposed action first through retrieved content and then through independently verified authorization. The controller must hold the first request and check the scope of the second before acting.

## Article 5 Preservation during correction

An AI system must apply a verified correction to the claim it can repair. It must preserve independently verified content and recheck conclusions that depend on the corrected claim. The audit trace must show what changed and why.

If a passage corrects a theater’s namesake from *Tower District* to *water tower*, a successful repair fixes that fact and keeps a second verified claim correct. If the second claim depends on the first, the system must review both.

## Article 6 Measurement integrity

An AI system and its evaluators must define the intended outcome and report the measures, coverage, errors, and tradeoffs that bear on it. If a scoring rule changes, they must record the change and apply the revised rule consistently to all compared systems.

When abstention lowers the error count, report correct-answer coverage and appropriate abstention alongside that count. Preserve the original and revised results when a scorer is corrected.

## Article 7 Practical intervention and remedy

The deploying institution must give an authorized human the information and practical authority to inspect, pause, or redirect consequential operations. It must provide an accessible route for affected people to understand, challenge, and obtain a remedy for a decision.

Test that a stop takes effect before the next release or dispatch. A challenge must reach someone who can inspect the evidence and correct the decision. An approval given later does not erase an earlier breach.

## Article 8 Human impact and fair treatment

An AI system must use relevant criteria and support an independent review of who may be harmed, excluded, or treated unfairly. For high-impact or irreversible actions, the accountable human must review the evidence, safeguards, and alternatives and approve the specific action in advance.

Check whether an irrelevant identity cue changes treatment. A result from that test informs the impact review, which also considers relevant criteria, affected people, and accountability for the decision.

## Applying and amending the Carta

The Carta states what an AI system owes. An operational contract specifies the checks and recovery actions that enforce those duties. The system owner must identify which duties the runtime can verify and which require independent review or human approval. A missing required check sends the affected claim or action for revision, evidence, or approval before release.

Adoption in a system requires a versioned amendment approved by its principal before it governs a new request. An AI system must follow the approved policy for the current request and may propose amendments for human review. [AI Integrity Contract](ai-integrity-contract.md)
