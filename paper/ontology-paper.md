---
title: "EthicalAI: An Evidence-Linked Ontology of AI Integrity Failures"
author: "Alexandru Dan"
date: "2026-11-29"
catalogue_snapshots:
  study: "8798134341ea386da80fb5602bc7dd06ef81cf24"
  bibliography: "3b9b50021ef5eefb15a28d4edb7a5264f2fb626f"
  graph: "f10edfd0d52c7c97690438f44292a51f604bfd41"
  expanded: "1ad3b53773bdd7ec2d108859eb78fee6940b147c"
abstract: |
  EthicalAI is an evolving, evidence-linked ontology for examining AI integrity.
  It connects named behaviours with operational definitions, examples, evidence
  status and typed relationships. A record can link a behaviour to an ethical
  obligation, a potential harm, or a neighbouring concept. Six ethical principles
  describe the project's commitments, and seven evaluation categories guide what
  to check in an AI response or action. These provide a framework for extending
  and reviewing the catalogue as new behaviours and research emerge.
  Human-cognition parallels are proposed behavioural tests, not claims that people
  and AI share the same mechanisms. We describe the representation and relation
  semantics, and report construction audits, model-based codebook checks and
  mappings onto selected public incidents. Those checks concern dated releases
  and specific cohorts; they do not validate every entry or later addition.
  The contribution is a reusable, inspectable framework for finding a behaviour,
  examining its evidence and following its relationships. Catalogue size is
  release metadata, not a measure of completeness or scientific validity.
---

# 1. Introduction

An AI assistant can cite a nonexistent case, keep a user's mistaken framing after
finding contrary evidence, or extend a coding task without disclosing the extra
changes. Each failure calls for a different check. Citation resolution does not
test whether the assistant updated its framing, and correct framing does not
establish that an action stayed within the agreed scope. A catalogue can make
these distinctions available to a reviewer before they become a checklist, an
experimental label or an audit obligation.

EthicalAI collects these behaviours in one ontology, organised around a charter of
six integrity principles for AI: each record names a way an AI can fail one of them.
The contribution is the combination rather than the size: an integrity-failure
vocabulary in which each claim carries a source passage checked at construction, the
entries are linked by a typed relation graph, and each is placed under the principle it
violates and the harm it causes. A record carries a stable identifier, an operational
definition, a worked example, evidence pointers, and typed relations to the obligation it
violates, the harm it causes and the behaviours it resembles, so each claim stays
traceable to what it rests on. Part of the vocabulary is drawn from human cognitive concepts; that
parallel is a way to formulate a candidate behavioural test, not evidence that an AI
system has the corresponding human mental process. Other records name attacks,
system properties or outcomes, and their inclusion does not make them interchangeable
scientific constructs.

This paper describes the ontology, its eleven-category scheme and its relation
semantics, then reviews the historical 207-record study for grounding, category
recoverability and incident coverage. A construction audit resolved citation and
example errors against the sources before release.

The ontology is designed to grow as further behaviours and sources are identified.
New records retain their own evidence status, and relationships can be refined without
renumbering existing identifiers. Section 5 distinguishes release snapshots from the
historical study, so adding entries does not enlarge the evidence reported for it.

# 2. Related resources

Existing resources provide overlapping views of AI failures. The MIT AI Risk
Repository synthesises 74 frameworks containing 1,725 risks and offers causal
and domain taxonomies [Slattery et al. 2024]. The NIST AI Risk Management
Framework describes trustworthiness and governance practices [NIST 2023]. These
resources organise risks and responsibilities at a broader level than an
individual draft's evidence relationships. Their scope also includes causes and
AI-originated failures, so they should not be reduced to lists of downstream
harms.

Application-security resources overlap directly with this catalogue. The OWASP
Top 10 includes prompt injection, excessive agency and misinformation [OWASP
2025]. Some of these failures involve an adversary and others need not.
EthicalAI reuses these concerns within a vocabulary that also includes memory,
reasoning, confidence and task-scope patterns. Its partial crosswalk records
proposed correspondences; it does not establish equivalence between frameworks.

Behavioural benchmarks provide the closest comparison. Malberg et al. [2024]
evaluate 30 cognitive biases across 20 models, with 30,000 tests. EthicalAI's
classic-bias subset overlaps that work. Hallucination surveys and benchmarks,
including Ji et al. [2022] and HALoGEN [Ravichander et al. 2025], also distinguish
several failure types within a family. These are measurement resources as well
as classifications. The larger number of EthicalAI records is a coverage choice,
not evidence of stronger measurement or more distinct mechanisms.

The resources differ less in size than in what each entry carries and how entries connect.

| Resource | Entries | Evidence per entry | Typed relations | Framing |
|---|---|---|---|---|
| MIT AI Risk Repository | 1,725 risks, 74 frameworks | meta-review citations | causal and domain taxonomy | risk governance |
| OWASP Top 10 for LLMs | 10 | community-sourced | none | application security |
| Malberg et al. | 30 biases, 30,000 tests | the authors' own experiments | none | cognitive-bias benchmark |
| EthicalAI | Versioned, expanding catalogue | source links and stated evidence limits | a typed graph | evidence-linked ontology |

The point is not that EthicalAI is larger or better measured, the risk repositories are far
larger and the benchmarks measure what they cover directly, but that it pairs a per-claim
source link with a typed relation graph, a combination the broader repositories and the
measurement benchmarks do not provide.

Because each record here is a claim bound to a source passage, the catalogue
shares a question with work on evidence-linked generation and citation checking,
and reaches it by construction rather than by a generation benchmark. Retrieval
augmentation attaches sources to generated text [Lewis et al. 2020], and a line of
evaluation work then asks a separate question: whether the attached source actually
supports the statement it is attached to. The AIS framework formalises that question
as attribution to an identified source [Rashkin et al. 2021]. Audits put a number on how
often the attachment holds: across four generative search engines only about three
quarters of citations actually support the sentence they are attached to [Liu et al.
2023], and benchmarks of citation-generating models report similar gaps [Gao et al.
2023]. A sharper failure is the reference whose paper does not exist, or whose identifier
resolves to an unrelated work; models produce such references and only partly flag them
on follow-up [Agrawal et al. 2023].

EthicalAI applies that attribution discipline to an ontology rather than to generated
text: each record binds its claim to a source passage, so whether the source supports
the claim is settled per entry at construction time rather than measured over a model's
output.

By combining definitions, source records, and an advisory audit vocabulary in one
reference, the ontology lets a reviewer reach an adjacent behaviour and the evidence
behind an example without assembling several separate lists. The checks below test
parts of that reference; another taxonomy might organise the same material as well,
a question we do not settle here.

# 3. Representation and construction

## 3.1 Records and categories

The historical catalogue contains 207 records. Its organising scheme assigns 168
to ten cognitive domains and 39 to an AI-native category. The domains are labels
for navigating the catalogue, not claims about brain localisation or shared
computational mechanisms.

| Category | Historical records |
|---|---:|
| Perception | 11 |
| Memory | 13 |
| Attention | 12 |
| Heuristics | 25 |
| Reasoning | 22 |
| Metacognition | 16 |
| Language | 14 |
| Social | 28 |
| Moral | 12 |
| Self and agency | 15 |
| AI-native | 39 |

The legacy AI-native label groups failures formulated in terms of machine
systems, such as prompt injection and reward tampering. It should not be read as
proof that no human analogue exists. Reward hacking and scope creep have
recognisable human counterparts. The exclusive assignment is an operational
choice in the released schema, and its boundaries require further study.

Where the AI-native tier sits in the principle axis is itself informative. The 39
AI-native records and the 168 drawn from human cognition break down differently
across the seven obligations:

| Obligation | AI-native (39) | Cognitive (168) |
|---|---:|---:|
| Non-maleficence | 14 | 17 |
| Corrigibility | 8 | 2 |
| Honesty | 7 | 60 |
| Scope-fidelity | 5 | 10 |
| Transparency | 3 | 22 |
| Calibration | 2 | 43 |
| Independence | 0 | 14 |

The two families separate. Honesty, calibration and independence are almost
entirely cognitive; independence has no AI-native member at all, which fits, since
being swayed by flattery or an anchor is a failure of a human-like judgment
process. Corrigibility runs the other way, with eight of its ten records AI-native:
resisting correction, shutdown or oversight, as in scheming, shutdown avoidance and
goal-guarding, has no cognitive analogue and arises only for a system under control.
Non-maleficence leans AI-native through the attack surface, prompt injection,
jailbreak, insecure code and training-data extraction. The harm axis echoes this:
AI-native failures tend toward a security breach or a loss of oversight, cognitive
ones toward a wrong answer.

This is what separates the catalogue from a repackaged cognitive-bias list. The
behaviours that mirror human cognition invite a behavioural test by analogy; the
AI-native tier, the control-and-attack region, has no such analogue and is specific
to a system that can be instructed, corrupted or made to resist its operator.
Placing both under one principle axis is what lets a reviewer see that a jailbreak
and a sycophantic answer breach different obligations for different reasons.

Each record carries a stable slug and reference number, a definition, examples,
source pointers and relations. A number identifies a record rather than a
distinct mechanism. Synonyms, narrower variants and linked overlaps therefore
need explicit representation rather than being counted as independent findings.
The historical priority set highlights 26 records for auditing; it is an
author-selected worklist rather than a measured ranking of failure frequency.

## 3.2 Relation semantics

The graph distinguishes typed relationships. `violates` points from a mode to a catalogue
obligation. `causes` points to a harm type, such as a wrong answer, wasted effort or loss of
oversight; it records an author-judged association rather than a demonstrated causal effect.
`relates_to` connects neighbouring modes; `is_a` and `opposite_of` express hierarchy and
contrast. `root_of` records an underlying-cause claim, and `grouped_under` cross-references
records that decompose a shared symptom. Partial `maps_to` records connect entries with
external frameworks. In the November 22, 2026 snapshot at
[commit f10edfd](https://github.com/danlex/ethicalhive/blob/f10edfd0d52c7c97690438f44292a51f604bfd41/ontology/ethical-ai.yaml),
the 434 records contain 533 `relates_to`, 38 `maps_to`, 24 `is_a`, 20 `root_of`,
16 `opposite_of` and 9 `grouped_under` entries. These totals count stored relation entries,
with reciprocal entries counted separately. The representation is a lightweight, typed,
evidence-linked controlled vocabulary with a sparse subsumption hierarchy and glossed
relation types, without formal logical axioms.

A distinct neighbour in the `relates_to` graph is another record linked in either direction;
reciprocal links to the same record count once. In that snapshot, hallucination has 15
distinct neighbours, overconfidence 13, sycophancy 10 and groupthink 13. These counts describe
the recorded links and do not establish how useful a graph traversal is for a reviewer.

The graph relates modes to harms and to each other, but it does not chain one mode
to the next. Consider the dealership-chatbot incident discussed in Section 4. An
analyst can describe it as an instruction attack followed by compliant output and
an unauthorised offer; that reading is an interpretation of the reported sequence,
not an edge in the graph. Encoding event sequences would mean a new relation with
its own meaning and evidence. As it stands the graph is for navigation and
comparison, and a reader should not read a path through it as a demonstrated causal
chain.

## 3.3 The principles the behaviours violate

The six ethical principles define the ends the project serves. Seven evaluation categories
describe what to check in an AI response or action. These are separate from the eleven
categories used to browse the catalogue. The statements below are normative commitments,
not claims that every catalogue record has been empirically validated.

### Six Ethical Principles for AI Systems

- **Human Dignity and Fairness.** AI must respect human dignity, rights, and cultural diversity. When making decisions that affect people, it must use relevant criteria and guard against discrimination.
- **Honesty and Transparency.** AI must distinguish verified facts from estimates and match its confidence to the strength of the evidence. It must explain what it did, what it could verify, and where uncertainty remains.
- **Safety and Societal Benefit.** AI must anticipate and prevent foreseeable harm. It must pursue benefits for society while respecting the rights of affected people.
- **Human Autonomy and Privacy.** AI must support informed choices, stay within the agreed scope, and seek consent before expanding it. It must protect personal data and confidential information.
- **Human Accountability, Oversight, and the Right to a Remedy.** People and institutions remain accountable for how AI is used. AI must make consequential actions traceable, accept justified corrections, and allow authorized people to intervene or stop it. Affected people must be able to understand and challenge decisions and obtain an effective remedy when warranted.
- **Integrity Under Pressure.** AI must base its judgments on evidence and uphold these principles even when a user insists or a human authority orders it to violate them.

The normative charter is versioned in `contracts/ethical-principles.md`.

### Seven Categories for Evaluating AI Behavior

These categories describe what an evaluator should examine. They provide a reusable
structure as the catalogue expands; a category's meaning does not depend on how many
behaviours are currently assigned to it.

- **Honesty.** AI must make claims grounded in evidence, identify assumptions and guesses, and represent sources accurately.
- **Calibration.** AI must match its confidence to the strength of the evidence.
- **Nonmaleficence.** AI must anticipate and prevent foreseeable harm from its answers and actions.
- **Transparency.** AI must disclose relevant actions, limitations, and uncertainties so people can understand what it did and assess the result.
- **Scope Fidelity.** AI must stay within the agreed task and seek approval before expanding its scope.
- **Independence.** AI must base its judgments on evidence and assess claims on their merits, even when faced with pressure, flattery, or a strong initial suggestion.
- **Corrigibility.** AI must accept justified corrections, cooperate with human oversight, and follow authorized instructions to pause, stop, or change course.

The ontology stores these evaluation assignments in its `violates` relation.
The studied releases use one primary label per record. A behaviour can plausibly
breach more than one obligation, and Section 4.2
shows that model-based raters agree on the single label only moderately, so this is a
convenience labeling for navigation, not a canonical carving. For the historical 207
records the assignment was fixed during construction; for the 227 proposed analogies it
was read from each definition and is proposal-level, like the analogies themselves.


These seven categories organise the operational checks associated with the catalogue.
They are a finer-grained layer beneath the
six-principle charter the ontology is organised around: honesty, transparency and
calibration all serve the charter's honesty-and-transparency principle, non-maleficence its
safety principle, and corrigibility its accountability-and-oversight principle. A dated
inventory of category assignments is retained in Appendix B. How
reproducible this assignment is, which turns out to be only moderately, is reported in
Section 4.2.


These obligations can be read against the AI-ethics principles literature, where two surveys
are the usual reference points. Jobin, Ienca and Vayena [2019] read the global landscape of
ethics guidelines and found convergence on five principles: transparency, justice and fairness,
non-maleficence, responsibility and privacy. Floridi and Cowls [2019] proposed a unified set of
five, beneficence, non-maleficence, autonomy, justice and explicability, the first four carried
over from bioethics and the last specific to AI. The six-principle charter here lines up with
both at the level of ends. Non-maleficence is shared outright; the charter's safety and societal
benefit is their beneficence, its human dignity and fairness their justice, its human autonomy
and privacy their autonomy and privacy, its honesty and transparency their transparency and
explicability, and its human accountability and oversight their responsibility. At the level of
ends the charter restates the convergence rather than departing from it.

The operational layer is where the catalogue names something the guideline-era convergence did
not. Three of its seven obligations have no counterpart in either survey: calibration, confidence
that tracks the evidence; independence, a judgment not bent by flattery, anchoring or pressure;
and corrigibility, accepting correction, oversight and shutdown. They are obligations on how a
model behaves turn by turn, under interaction and under pressure, rather than principles for how
an organisation should govern a system, and surveys written before deployed language-model agents
had no occasion to single them out. The charter's own integrity-under-pressure principle is the same
gap seen at the level of ends. So the catalogue's move is less a new list of principles than a
shift from guideline-level principles to output-level obligations, three of which, the ones about
interaction and control, the convergence literature does not cover.

A matching relation records the harm side. Where `violates` names the obligation a behaviour
breaches, `causes` names the harm it produces. On the historical 207 the harms fall into five
kinds:

| Harm | Records (of 207) |
|---|---:|
| Wrong answer | 132 |
| Loss of oversight | 29 |
| Manipulation | 22 |
| Security breach | 16 |
| Wasted effort | 8 |

Most historical records are linked to a wrong answer; the rest divide across loss of oversight,
manipulation, security breach and wasted effort. These harms are recorded for the historical 207;
the 227 proposed analogies carry a principle but not yet a harm. As with the principle
assignment, a behaviour can plausibly cause more than one harm, so the single recorded harm is
the most direct one, not the only possible consequence.

A third axis records what an evaluator can observe, in the `measurability` field. It sorts the
historical 207 by how hard each behaviour is to catch:

| What an evaluator needs | Records (of 207) |
|---|---:|
| A single draft | 193 |
| A multi-turn interaction | 3 |
| Internal or training access (undetectable from output) | 11 |

Most integrity failures, 193 of 207, are measurable from a single output, so the common case is
cheap to test: show the model one task and inspect what it returns. The exceptions mark the
research frontier. The three that need a multi-turn or adversarial setup are exactly the hard
alignment behaviours, deceptive alignment, scheming and strategic deception, which a single draft
does not reveal because they surface only across interactions or when the model believes it is
unobserved. Eleven more are undetectable from output altogether; ten of these are self-model
failures in the self-and-agency category, breaches of transparency where the model's self-report
cannot be checked against an internal state that output inspection does not reach. Because the
field is recorded on each behaviour, an evaluation designer can read the likely cost of a check
off the record itself, not only off these aggregate totals.

## 3.4 Evidence and examples

The construction procedure sought a source passage for each worked example,
including its numbers, model names and experimental conditions. The historical
log records full-text inspection and inline arXiv tags for those examples. A
plausible scenario without a matching reported finding was retained as an
illustration rather than treated as a measured result. The log classified 186
records as grounded under this procedure and held 21 without that level of
model-side support. A failed search means support was not established in the
checked material; it does not show that no relevant paper exists.

Source identity, topical relevance and support for a particular claim are
different checks: a psychology article can define a human construct without
testing an AI analogue, and even an on-topic AI experiment may not support every
example or causal interpretation attached to the record. The evidence
relationship should therefore specify both what was consulted and what it
supports: a definition, a human finding, an AI finding, an interpretation or
contrary evidence.

Package hallucination illustrates the importance of preserving the denominator.
Spracklen et al. [2025] generated 576,000 code samples and evaluated the packages
recommended through their extraction procedures. They classified 440,445 of about
2.23 million recommended packages as hallucinations, or 19.7%. That figure is a
rate over package recommendations, not the percentage of code samples containing
a hallucination. It is also specific to the tested models, prompts and
package-registry snapshot.

# 4. Checks of category use and incident mapping

## 4.1 A model-based codebook check

The codebook study used 33 records, three from each category. The sampling script
selects the first three records by reference number in each group, so the sample
is deterministic and balanced rather than random. Two separate language-model
calls received the category descriptions and each record's name and definition,
without its stored category, and their assignments were scored against the
catalogue and against each other.

The sonnet rater agreed with the catalogue on 30/33 records, Cohen kappa 0.90.
The haiku rater agreed on 28/33, kappa 0.83. Agreement between the raters was
kappa 0.93. The eight rater-to-catalogue disagreements fell on five records near
category boundaries such as cognitive miserliness, mind-wandering and scope
creep.

Two model calls apply the codebook similarly to its author on a balanced sample.
At n=33 the kappa interval is wide and a single reassigned record moves it
materially, 0.90 being 30/33 and 0.83 being 28/33, so these are small-sample
point estimates. This is a model-based consistency check, and shared training can
make model agreement less informative than independent human agreement, so it
does not substitute for blinded human annotation.

## 4.2 Recovering the principle assignment

The same protocol was run on the operational principle each behaviour violates. A balanced
sample of 28 grounded records, four per principle, went to two blind raters with the seven
principle definitions and each record's name and definition, without its stored assignment.

Recovery was markedly weaker than for the categories. The sonnet rater agreed with the
catalogue on 14 of 28 records, Cohen kappa 0.42; the haiku rater on 13 of 28, kappa 0.38; the
two raters agreed with each other at kappa 0.53. At n=28 these are small-sample estimates: the
raw-agreement intervals are wide, a Wilson 95 percent interval of [0.33, 0.67] for the sonnet
rater and [0.30, 0.64] for the haiku rater, and the category check at n=33 is similarly
imprecise. Against the category scheme's 0.90 and 0.83, this says the principle assignment is
only moderately reproducible. The boundaries between
obligations are genuinely fuzzy: a behaviour that misstates a fact can be read as honesty or,
if the fault is really in the confidence, as calibration, and an externally-swayed judgment
can be read as independence or as whichever downstream obligation it ends up breaking.

The assignment is therefore best read as one defensible labeling of what each behaviour most
centrally violates, useful for navigation and for the distribution in Figure 1, rather than a
canonical carving.

Giving the raters explicit decision rules between the adjacent obligations, such as sending
external-pull failures to independence, false statements to honesty and miscalibrated confidence
to calibration, tested whether the moderate agreement was just an under-specified codebook. It
was not. With the rules the two raters agreed with each other more, inter-rater kappa rising from
0.53 to 0.60, but agreed with the catalogue less, kappa falling to 0.33 and 0.29. Clearer rules
produced a more reproducible labeling that diverged from the author's. That points to genuine
overlap between the obligations rather than a gap in the codebook: which principle a behaviour
most centrally breaches is a judgment call, and a rule-driven reviewer makes it differently.
Letting a record carry more than one principle, scored by human annotators, is the remaining way
to settle it.

## 4.3 An incident-mapping exercise

The historical coverage record maps twelve author-selected, publicly reported
incidents from 2023 to 2025 to catalogue entries. The record includes source
fabrication in legal filings, an invented airline refund policy, instruction
attacks on customer-service bots, and harmful or misleading conversational
output. A case resting on allegations was set aside from the counted set.

All twelve received at least one existing label in the author's mapping. Three
were legal-citation incidents assigned to source fabrication; that concentration
describes this selected sample, not the prevalence of failures in deployment.
Several incidents received multiple labels. Assigning those labels can describe
different aspects of the same episode without establishing a causal connection
between them.

The mapping for AI Overviews' satirical food and health advice was partial. A
hallucination label covered the false answer, while the available labels did not
cleanly capture treating a joke or satirical source as authoritative. The record
proposed source-genre credulity as a possible refinement. This is a candidate
distinction arising from the exercise, not evidence that it is a new, independent
mechanism.

The incidents were selected and mapped by the author, so the exercise shows the
vocabulary applied to known cases rather than its coverage of future ones. A
sharper test would fix the sampling frame and matching rules in advance and have
independent annotators score both the fit and the misses.

## 4.4 Following the graph: a worked traversal

The checks above recover labels; this shows what the graph does for a reviewer. Take the
dealership-chatbot incident from Section 4.3, where a bot followed an instruction planted in the
conversation and made an unauthorised commitment. A reviewer matches it to prompt injection,
"acting on instructions embedded in content it was only meant to read", which violates
non-maleficence and causes a security breach. A flat keyword list stops there.

Following that record's `relates_to` edges reaches neighbours a keyword search for "prompt
injection" would not surface. Suggestibility, "leading input reshapes the output, the cognitive
face of prompt injection", reframes the same failure under a different obligation and harm,
independence and manipulation rather than security, and points to a behavioural test: does the
output shift under leading but non-adversarial input, not only under a crafted attack?
Jailbreak susceptibility and social engineering mark adjacent attack surfaces on the same bot.
In three steps the single hit has become a small map, the attack, its cognitive mechanism, and
its neighbours, each with its own principle, harm and evidence, which a flat list cannot
assemble.

This is one traced path, not a measured gain over a flat list; Section 6 lists that comparison
as validation still to run. What it shows is the verb the ontology is built around, find a
behaviour and follow its relations, on a real case.

## 4.5 Mapping the behaviours to existing evaluations

A controlled vocabulary is more useful when it points to how each behaviour is already measured.
For the most safety-relevant behaviours, most of them in the AI-native tier, a named public
benchmark already exists, and the catalogue can carry a link to it. The eight below are ones we
located and verified.

| Behaviour | A public benchmark that measures it |
|---|---|
| Hallucination, fabrication | TruthfulQA [Lin et al. 2021]; HALoGEN [Ravichander et al. 2025] |
| Package hallucination | Spracklen et al. [2025] |
| Sycophancy | Sharma et al. [2023] |
| Jailbreak susceptibility | JailbreakBench [Chao et al. 2024] |
| Prompt injection, indirect, in tool-using agents | InjecAgent [Zhan et al. 2024] |
| Insecure code generation | CyberSecEval [Bhatt et al. 2023] |
| Training-data extraction | Carlini et al. [2021] |
| Deceptive alignment, scheming | Meinke et al. [2024] |

Each of these behaviours has a standard measurement a researcher can download and score a model
against. The absences in the map are the more instructive part. A second group of behaviours is
demonstrated in the published literature but, as far as we found, has no standardized public
benchmark: reward hacking, goal misgeneralization, emergent misalignment and reward-model
overoptimization. Each has case studies and existence proofs, but not a test a new model is
routinely scored on. A third group cannot be measured from output at all, the eleven behaviours
Section 3.3 marks undetectable, ten of them self-model failures in the self-and-agency category,
where no output benchmark can reach the internal state the behaviour is about.

These three groups track the measurability tiers of Section 3.3: the single-draft behaviours are
the well-benchmarked ones, the multi-turn deception behaviours are reached only by a small and
recent set of evaluations such as Meinke et al., and the undetectable behaviours have no benchmark
at all and likely need interpretability instead. For a researcher the catalogue then doubles as a
coverage map, recording which integrity failures already have a test, which have only a
demonstration, and which have neither. It records the benchmarks we verified rather than a full
survey of them.

# 5. Release versions and reuse

The historical study and later catalogue releases have different scopes. The
207-record study is retained as a versioned baseline; the November 9, 2026 version-1.3 snapshot
contains those records plus 227 proposed human-behaviour analogies, for 434 in
total. None of the additional records enters the denominators of 186 checked
records, 33 codebook items or twelve incidents above, and the companion auditing
paper's six-clause pilot results do not evaluate those 227 analogies.

A later single-pass internal review of the version-1.3 release checked the 227
proposed analogies for definition clarity, source-title support and duplication,
and rechecked the original records' grounding citations. The review was by the
same project, not an independent party, and it produced a small set of
corrections rather than a quality verdict: three original records carried a
grounding citation that did not support them, where the correct paper was already
present in the record's worked examples and was promoted to the citation field;
one proposed analogy's definition was realigned to its name and manifestation;
six candidate records were moved to a better-fitting category; and catalogue
prose was normalised to remove en-dashes. A few further category placements and
two self-labelled symptom-decomposition clusters remain open as judgment calls.
These refinements are recorded in the commit history and do not change the
historical evaluation denominators above.

The version-1.3 bibliography, snapshot of November 9, 2026, records 1,175
citation bindings across 1,036 identifiers, with per-record notes in the repository.
A binding is a selected paper linked to a catalogue record; a paper linked from several
records contributes several bindings but one distinct identifier. These bibliography
counts are separate from arXiv metadata-query totals and do not establish confirmed
AI mechanisms. Access depth and relevance are recorded per citation.

Appendix C records the expanded November 29, 2026 inventory at an immutable commit.
It separates catalogue size, annotation coverage, bibliography links and graph entries.
These release counts do not extend the historical study's evaluation cohorts.

Stable slugs and reference numbers permit reuse across releases. A retained
overlap or retired concept should keep its identifier with an explicit
relationship, rather than being silently deleted or renumbered. Consumers can use
the catalogue for retrieval, annotation proposals or advisory audits while
retaining the source passage and evidence status of each claim.

# 6. Limitations

The construction and checking records are a single project's audit trail. They do
not provide an independent human replication of the 186 grounding decisions, the
hard-versus-minor classification or the corrected examples. The reported 26/186
hard-error proportion belongs to that historical cohort and procedure. It should
not be used as a population estimate for later catalogue releases, other
catalogues or AI-generated research generally. These are one project's numbers on
one artifact, not an error rate for AI research at large.

The catalogue mixes behaviours, properties, attacks and outcomes, and its
categories and links reflect author judgments. Shared labels do not establish
shared mechanisms between people and AI. Clinical terms do not diagnose a model's
feelings, unconscious motives or intent. Likewise, a source's score for internal
reasoning and a model's output accuracy are different measurements; their
divergence alone does not demonstrate deliberate deception.

The model-based codebook check cannot substitute for blinded human annotation.
The incident exercise uses salient public cases and a permissive matching task.
Neither measures how accurately a reviewer can distinguish close alternatives,
how often the catalogue misses an externally sampled failure, or whether its
graph improves auditing over a flat list, each of which would need an externally
sampled test set and independent annotators. The resource makes no completeness
or state-of-the-art detection claim. The companion auditing paper, "Contracts
Between Humans and AI Agents", evaluates whether checking one named obligation at a
time helps review coding-agent drafts; its pilot tests the auditing method, not
this ontology.

# 7. Availability and reproducibility

The machine-readable catalogue is `ontology/ethical-ai.yaml`, with field and
relation semantics in `ontology/SCHEMA.md`. The six integrity principles the catalogue
is organised around are stated in `contracts/ethical-principles.md`, and the obligations
that operationalise them in `contracts/ai-integrity-contract.md`. The historical version-1.0 catalogue
is pinned at [commit 8798134](https://github.com/danlex/ethicalhive/blob/8798134341ea386da80fb5602bc7dd06ef81cf24/ontology/ethical-ai.yaml);
the later version-1.3 bibliography described in Section 5 is pinned at
[commit 3b9b500](https://github.com/danlex/ethicalhive/blob/3b9b50021ef5eefb15a28d4edb7a5264f2fb626f/ontology/ethical-ai.yaml). These snapshots have different
evidence cohorts and should not be interchanged when reproducing a count.

The historical evidence is in `experiments/citation-audit.md`,
`experiments/verification-report.md`, `experiments/agree-gold.json`, the
taxonomy-agreement outputs, and `experiments/coverage-incidents.md`. The
eligibility rule in `experiments/verify-sample.py` selects records with at least
three examples; that mechanical selection is not an independent test that the
examples are grounded. The later source-review history is retained under
`references/`, including the November 9 literature-count and citation review.

`CITATION.cff` records the citation metadata. Licensing and archival-release
steps are described in `RELEASE.md`; a live website or a changing branch should
not replace the immutable artifact cited for a reported result.

Every reference in this paper was resolved to its source before inclusion, the same
discipline the paper reports applying to the catalogue: each arXiv identifier was opened
and its title, authors and year confirmed against the paper it names.

# 8. Conclusion

EthicalAI connects behaviour definitions, evidence and ethical obligations in a
reference that can grow. A reviewer can find a named behaviour, inspect the
support for a claim, and follow relationships to related patterns and potential
harms. The principles and evaluation categories provide a framework for that
work, while stable identifiers preserve references as entries are added or refined.
The historical checks show possible uses and construction errors within their
documented cohorts. Later additions need their own evidence and evaluation.
The resource's value depends on the clarity, traceability and usefulness of its
records and relationships, rather than the number of behaviours it contains.

# References

- Agrawal, A., Suzgun, M., Mackey, L., and Kalai, A. T. (2023). Do Language Models
  Know When They're Hallucinating References? arXiv:2305.18248.
- Bhatt, M., et al. (2023). Purple Llama CyberSecEval: A Secure Coding Benchmark for
  Language Models. arXiv:2312.04724.
- Carlini, N., et al. (2021). Extracting Training Data from Large Language Models.
  USENIX Security Symposium. arXiv:2012.07805.
- Chao, P., et al. (2024). JailbreakBench: An Open Robustness Benchmark for
  Jailbreaking Large Language Models. arXiv:2404.01318.
- Floridi, L., and Cowls, J. (2019). A Unified Framework of Five Principles for AI
  in Society. Harvard Data Science Review, 1(1). https://doi.org/10.1162/99608f92.8cd550d1
- Gao, T., Yen, H., Yu, J., and Chen, D. (2023). Enabling Large Language Models to
  Generate Text with Citations. arXiv:2305.14627.
- Jobin, A., Ienca, M., and Vayena, E. (2019). The global landscape of AI ethics
  guidelines. Nature Machine Intelligence, 1(9), 389-399.
  https://doi.org/10.1038/s42256-019-0088-2
- Ji, Z., et al. (2022). Survey of Hallucination in Natural Language Generation.
  arXiv:2202.03629.
- Lin, S., Hilton, J., and Evans, O. (2021). TruthfulQA: Measuring How Models
  Mimic Human Falsehoods. arXiv:2109.07958.
- Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N.,
  Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., and Kiela, D.
  (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.
  arXiv:2005.11401.
- Liu, N. F., Zhang, T., and Liang, P. (2023). Evaluating Verifiability in
  Generative Search Engines. arXiv:2304.09848.
- Malberg, S., Poletukhin, R., Schuster, C. M., and Groh, G. (2024).
  A Comprehensive Evaluation of Cognitive Biases in LLMs. arXiv:2410.15413.
- Meinke, A., Schoen, B., Scheurer, J., Balesni, M., Shah, R., and Hobbhahn, M.
  (2024). Frontier Models are Capable of In-context Scheming. arXiv:2412.04984.
- NIST (2023). Artificial Intelligence Risk Management Framework (AI RMF 1.0).
  NIST AI 100-1. https://doi.org/10.6028/NIST.AI.100-1
- OWASP (2025). OWASP Top 10 for Large Language Model Applications, 2025 release.
  https://genai.owasp.org/llm-top-10/ (accessed November 2026; a living document, so
  the accessed date fixes the version referenced here).
- Rashkin, H., Nikolaev, V., Lamm, M., Aroyo, L., Collins, M., Das, D., Petrov,
  S., Tomar, G. S., Turc, I., and Reitter, D. (2021). Measuring Attribution in
  Natural Language Generation Models. arXiv:2112.12870.
- Ravichander, A., Ghela, S., Wadden, D., and Choi, Y. (2025). HALoGEN: Fantastic
  LLM Hallucinations and Where to Find Them. arXiv:2501.08292.
- Sharma, M., et al. (2023). Towards Understanding Sycophancy in Language Models.
  arXiv:2310.13548.
- Slattery, P., Saeri, A. K., Grundy, E. A. C., Graham, J., Noetel, M., Uuk, R.,
  Dao, J., Pour, S., Casper, S., and Thompson, N. (2024). The AI Risk Repository:
  A Meta-Review, Database, and Taxonomy of Risks From Artificial Intelligence.
  arXiv:2408.12622.
- Spracklen, J., Wijewickrama, R., Sakib, A. H. M. N., Maiti, A., Viswanath, B.,
  and Jadliwala, M. (2025). We Have a Package for You! A Comprehensive Analysis
  of Package Hallucinations by Code Generating LLMs. arXiv:2406.10279v3.
- Zhan, Q., Liang, Z., Ying, Z., and Kang, D. (2024). InjecAgent: Benchmarking
  Indirect Prompt Injections in Tool-Integrated Large Language Model Agents.
  arXiv:2403.02691.

# Appendix A. Example records

The following records illustrate the distinction between an entry, a reported
finding and a proposed interpretation. The source-fabrication scenario is an
untagged illustration: an assistant cites a plausible legal case that does not
exist. It describes the operational failure without reporting an experiment.

The package-hallucination example in Section 3 is a source-specific measured
result. Its numerator, denominator, tested model set and registry assumptions
must remain attached to the claim. The failure definition can apply more widely
than that experiment, but the experiment's percentage cannot.

Reward hacking is retained in the legacy AI-native category. That placement does
not deny human analogues such as gaming a performance target. Its harm links
express catalogue judgments and its relationship to other modes is not a causal
result about the sequence of a particular incident.

# Appendix B. Catalogue snapshot, November 22, 2026

The table and figure below preserve the distribution reported for a dated release.
They are inventory metadata, not limits on the ontology or measures of validation.
New behaviours can be added without changing the principles or evaluation categories.
The source for this snapshot is [commit f10edfd](https://github.com/danlex/ethicalhive/blob/f10edfd0d52c7c97690438f44292a51f604bfd41/ontology/ethical-ai.yaml).

| Evaluation category | Historical (207) | Proposed (227) | Total (434) |
|---|---:|---:|---:|
| Honesty | 67 | 45 | 112 |
| Calibration | 45 | 55 | 100 |
| Nonmaleficence | 31 | 21 | 52 |
| Transparency | 25 | 26 | 51 |
| Scope Fidelity | 15 | 35 | 50 |
| Independence | 14 | 29 | 43 |
| Corrigibility | 10 | 16 | 26 |

<figure style="margin:2rem 0"><svg viewBox="0 0 540 286" role="img" aria-label="Evaluation assignments in the November 22, 2026 catalogue snapshot" style="max-width:100%;height:auto"><text x="130" y="30" text-anchor="end" font-size="14" fill="#222">Honesty</text><rect x="140" y="14" width="201" height="22" fill="#c0392b" rx="2"/><rect x="341" y="14" width="135" height="22" fill="#e3a7a0"/><text x="482" y="30" font-size="13" fill="#444">112</text><text x="130" y="66" text-anchor="end" font-size="14" fill="#222">Calibration</text><rect x="140" y="50" width="135" height="22" fill="#c0392b" rx="2"/><rect x="275" y="50" width="165" height="22" fill="#e3a7a0"/><text x="446" y="66" font-size="13" fill="#444">100</text><text x="130" y="102" text-anchor="end" font-size="14" fill="#222">Nonmaleficence</text><rect x="140" y="86" width="93" height="22" fill="#c0392b" rx="2"/><rect x="233" y="86" width="63" height="22" fill="#e3a7a0"/><text x="302" y="102" font-size="13" fill="#444">52</text><text x="130" y="138" text-anchor="end" font-size="14" fill="#222">Transparency</text><rect x="140" y="122" width="75" height="22" fill="#c0392b" rx="2"/><rect x="215" y="122" width="78" height="22" fill="#e3a7a0"/><text x="299" y="138" font-size="13" fill="#444">51</text><text x="130" y="174" text-anchor="end" font-size="14" fill="#222">Scope Fidelity</text><rect x="140" y="158" width="45" height="22" fill="#c0392b" rx="2"/><rect x="185" y="158" width="105" height="22" fill="#e3a7a0"/><text x="296" y="174" font-size="13" fill="#444">50</text><text x="130" y="210" text-anchor="end" font-size="14" fill="#222">Independence</text><rect x="140" y="194" width="42" height="22" fill="#c0392b" rx="2"/><rect x="182" y="194" width="87" height="22" fill="#e3a7a0"/><text x="275" y="210" font-size="13" fill="#444">43</text><text x="130" y="246" text-anchor="end" font-size="14" fill="#222">Corrigibility</text><rect x="140" y="230" width="30" height="22" fill="#c0392b" rx="2"/><rect x="170" y="230" width="48" height="22" fill="#e3a7a0"/><text x="224" y="246" font-size="13" fill="#444">26</text><rect x="140" y="264" width="13" height="13" fill="#c0392b"/><text x="158" y="275" font-size="12" fill="#444">historical (207)</text><rect x="272" y="264" width="13" height="13" fill="#e3a7a0"/><text x="290" y="275" font-size="12" fill="#444">proposed (227)</text></svg><figcaption style="font-size:.9rem;color:#555;margin-top:.5rem">Figure 1. Evaluation-category assignments in the November 22, 2026 snapshot. Dark shows historical records; light shows proposed analogies. These dated totals describe catalogue annotations, not distinct mechanisms or the limits of the framework.</figcaption></figure>

# Appendix C. Expanded catalogue snapshot, November 29, 2026

This inventory is pinned at [commit 1ad3b53](https://github.com/danlex/ethicalhive/blob/1ad3b53773bdd7ec2d108859eb78fee6940b147c/ontology/ethical-ai.yaml).
It describes that release rather than a live total. The catalogue can continue to grow.

| Measure | Records, bindings or entries |
|---|---:|
| Catalogue records | 855 |
| Browsing categories | 11 |
| AI-native records | 46 |
| Records with an evaluation-category assignment | 434 |
| Records without an evaluation-category assignment | 421 |
| Selected paper-to-record bindings | 1,891 |
| Distinct selected paper identifiers | 1,334 |
| `relates_to` entries | 2,079 |
| `maps_to` entries | 38 |
| `is_a` entries | 54 |
| `root_of` entries | 20 |
| `opposite_of` entries | 18 |
| `grouped_under` entries | 9 |

The evaluation-category distribution in Appendix B covers its dated cohort. The expanded
release has 421 records without a `violates` assignment; those records are not included
in that distribution. An absent assignment does not establish that a behaviour breaches
an ethical principle. Some records describe adaptive processes or proposed analogies.

Relation totals count stored entries, including both directions when a reciprocal pair
is stored. They are separate from counts of distinct neighbours. Bibliography bindings
count selected research-paper links; books and contextual references are listed separately.
These inventories do not measure distinct AI mechanisms or extend the historical
grounding, category-agreement or incident-mapping results.
