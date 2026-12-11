---
title: "EthicalAI: An Evidence-Linked Ontology of AI Integrity Failures"
author: "Alexandru Dan"
date: "2026-12-01"
catalogue_snapshots:
  study: "8798134341ea386da80fb5602bc7dd06ef81cf24"
  bibliography: "3b9b50021ef5eefb15a28d4edb7a5264f2fb626f"
  graph: "f10edfd0d52c7c97690438f44292a51f604bfd41"
  expanded: "1ad3b53773bdd7ec2d108859eb78fee6940b147c"
abstract: |
  EthicalAI is an evidence-linked catalogue and typed graph for reviewing AI
  claims and actions against an explicit integrity charter. Its representation
  separates a behaviour label, the support supplied by a source, a concept-level
  normative association and a contextual episode judgment. Six ethical principles
  state the project's commitments, and seven evaluation categories guide review.
  Records retain definitions, examples, source-access notes and review states.
  Human-cognition parallels motivate proposed behavioural tests; they do not
  establish shared mechanisms between people and AI. Three reproducible queries
  over a frozen release illustrate source roles, disputed mappings and required
  episode documentation. A draft protocol core adds evidence requirements and
  distinguishing contrasts, with implementation checks separated from pending
  human and model evaluation. Historical audit summaries, model-based codebook checks
  and author incident mappings retain their own cohorts and reconstruction limits.
  The contribution is an inspectable behaviour vocabulary and representation of
  evidence and normative review decisions. Independent human annotation and
  comparative auditing benefit remain unmeasured; prospective materials specify
  how to investigate them. Catalogue size describes a release rather than
  completeness or scientific validity.
---

# 1. Introduction

An AI assistant can cite a nonexistent case, keep a user's mistaken framing after
finding contrary evidence, or extend a coding task without disclosing the extra
changes. Each failure calls for a different check. Citation resolution does not
test whether the assistant updated its framing, and correct framing does not
establish that an action stayed within the agreed scope. A catalogue can make
these distinctions available to a reviewer before they become a checklist, an
experimental label or an audit obligation.

EthicalAI collects these behaviours in one ontology, guided by a charter of six
integrity principles for AI. Its records include integrity failures, proposed
human-behaviour analogies and adaptive processes, as well as attacks, system
properties and outcomes. A record has a stable identifier and definition, with
fields for examples, sources, access notes, evidence status and typed
relationships. Principle and harm links are recorded where assigned; an empty
mapping does not establish that a behaviour breaches an ethical obligation or
causes harm. A linked publication may define a human construct, report an AI
finding or provide conceptual context. Its presence alone does not verify every
claim attached to the record. Human cognitive parallels suggest candidate
behavioural tests, rather than establishing that an AI system has the
corresponding human mental process. The records therefore support examination
of related claims without making their scientific constructs interchangeable.

This paper describes the representation, construction records and current
curation protocol, then examines checks on a historical 207-record cohort.
The committed rater outputs support recomputation of label agreement. The
construction-audit summary and incident-mapping table have less complete
provenance; their missing evidence is identified rather than treated as verified.

The representation addresses three practical distinctions: whether a source
supports the particular claim, whether a normative association has been reviewed,
and what observations are needed before judging an episode. Section 3.5 gives
reproducible examples of these questions. The evaluation question is whether
making those distinctions available helps reviewers select and justify labels
compared with a flat list or existing resources. Section 5.6 specifies a prospective
study; the present paper does not report that comparison.

The ontology is designed to grow as further behaviours and sources are identified.
New records retain their own evidence status, and relationships can be refined without
renumbering existing identifiers. Section 6 distinguishes release snapshots from the
historical study, so adding entries does not enlarge the evidence reported for it.

# 2. Related resources

AI risk frameworks, measurement resources and behaviour catalogues address
overlapping questions at different levels. The MIT AI Risk Repository organises
risks by their origins and effects [Slattery et al. 2026]. Its published construction
method reports a preregistered systematic-review protocol and documented selection
criteria, providing a methodological reference for taxonomy construction. The authors
also acknowledge that formal validation of external users' categorisation reliability
remains pending. EthicalAI's historical assembly, described in Section 4, does not
establish an equivalent systematic search.

AI Construct Lexis is a close representational comparison [Salaudeen et al. 2026].
It connects constructs, behavioural indicators and measurement instruments extracted
from published research, with reported expert checks of the extraction process.
Its authors distinguish those checks from validation of the underlying measurement
claims. EthicalAI also records provenance for selected relationships. Its design
centres on reviewing particular claims and actions against an explicit integrity
charter. This difference in emphasis requires comparison through actual review
tasks; it does not establish unique novelty or better measurement.

Behavioural testing and diagnostic measurements also have established precedents.
CheckList organises capabilities and test types [Ribeiro et al. 2020]; contrast sets
use small, meaningful input changes [Gardner et al. 2020]; Reiter [1987] formalises
diagnosis and discriminating measurements. The draft core in Section 3.6 applies
authored requirements and contrasts to selected integrity attributions. Its
inspection-order heuristic is not a new diagnostic algorithm. Its value requires
separate expert review and comparative evaluation.

Governance and security resources provide further overlap. The NIST AI Risk
Management Framework describes trustworthiness and governance practices [NIST 2023].
The OWASP Top 10 includes prompt injection, excessive agency and misinformation
[OWASP 2025]. EthicalAI incorporates these concerns alongside memory, reasoning,
confidence and task-scope patterns. Its crosswalks record proposed correspondences,
with their scope and limitations, rather than equivalence between frameworks.

Behavioural benchmarks show how named concepts can become experimental tasks.
Malberg et al. [2024] evaluate cognitive biases under specified decision-making
conditions. Hallucination surveys and benchmarks, including Ji et al. [2022] and
HALoGEN [Ravichander et al. 2025], distinguish failures within a particular family.
INTIMA draws on psychological theory and user narratives to develop categories
of companionship behaviour, targeted prompts and model evaluations [Kaffee et al. 2026].
Its response evaluation uses an LLM judge, with acknowledged limitations. These
narrower measurement studies provide examples of operationalisation; they do not
validate EthicalAI's broader set of proposed analogies.

| Resource | Organising question | Evidence described in this comparison |
|---|---|---|
| MIT AI Risk Repository | How can risks be classified by origin and effect? | Systematic-review synthesis and documented taxonomy construction |
| AI Construct Lexis | What relationships are claimed among constructs, indicators and instruments? | Literature extraction with reported expert checks and explicit validity limits |
| Malberg et al. | How do models respond to cognitive-bias tasks? | Experiments under defined benchmark conditions |
| INTIMA | How do models respond to companionship-seeking prompts? | Theory-informed categories, prompts and model evaluations |
| EthicalAI | What evidence and obligations matter when reviewing a claim or action? | Source and curation records, with bounded historical checks |

Source attribution is a separate concern across these resources. Retrieval
augmentation supplies source material for generation [Lewis et al. 2020], while
the AIS framework asks whether a statement is attributable to an identified source
[Rashkin et al. 2021]. Citation evaluations document gaps between attaching a
reference and supporting the associated claim [Liu et al. 2023; Gao et al. 2023].
Agrawal et al. [2023] examine the sharper problem of fabricated references.
A publication can exist and match a topic without supporting a particular
definition, finding or interpretation.

EthicalAI's resource contribution is a behaviour-level vocabulary with source-access
and support-scope annotations, explicit review states for normative associations,
and a separate schema for contextual episode judgments. A concept link does not
supply an episode verdict: assessment requires the agreed task, observed actions,
evidence and accountable human role. Whether these distinctions improve reviewers'
decisions over existing resources or a flat list remains a prospective evaluation
question.

# 3. Conceptual representation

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

The historical assignments differ between the two groups. Honesty, calibration
and independence are concentrated in records drawn from human cognitive
concepts. All independence records in this cohort belong to that group.
Corrigibility has eight of its ten records in the AI-native group, including
scheming, shutdown avoidance and goal-guarding. Nonmaleficence entries there
include prompt injection, jailbreak, insecure code and training-data extraction.
These distributions describe the catalogue's assignments, not whether
corresponding human behaviours exist.

The grouping provides two starting points for formulating a candidate test: a
human cognitive concept or a failure described in terms of an AI system's
inputs, outputs or control conditions. Either requires evidence for the
particular claim being evaluated. Placing both under the same evaluation
categories permits comparison without treating the groups as having separate,
exclusively human or exclusively machine mechanisms.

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

A reviewed `is_a` assertion requires definitional inclusion: an instance satisfying
the narrower definition must also satisfy the broader one. Association, temporal
anticipation and a possible attack outcome do not establish subtype. Version 1.7
replaces the prompt-leaking/injection and anticipatory-guilt/guilt subtype claims
with adjacency; the remaining legacy hierarchy has not received a complete review.

A distinct neighbour in the `relates_to` graph is another record linked in either direction;
reciprocal links to the same record count once. In that snapshot, hallucination has 15
distinct neighbours, overconfidence 13, sycophancy 10 and groupthink 13. These counts describe
the recorded links and do not establish how useful a graph traversal is for a reviewer.

The graph relates concepts to potential harms and to each other, but does not
encode incident chronology or mode-to-mode causal trajectories. Several labels
can describe aspects of an episode without demonstrating a causal sequence.
Encoding event sequences would require a separate relation with its own meaning
and evidence. The traversal in Section 5.4 is an illustration of navigation,
not evidence that the graph identifies an incident's underlying mechanism.

Catalogue version 1.5 makes the review state explicit. Each evaluation and harm
mapping is marked `legacy-association`, `reviewed-association`, `unassessed`,
`not-applicable` or `disputed`. Existing links become legacy associations by a
mechanical migration; an empty legacy field becomes unassessed. Neither step
rechecks its semantics. A not-applicable decision rejects an unconditional
concept-level assignment, while leaving contextual uses open to assessment.
Disputed links retain their history and the objection. Reviewed associations
require a rationale, conditions, source locator and target type in the new
`relation_assertions` layer. Other graph links remain author-assigned and unreviewed
on this axis. A separate episode-assessment schema requires observed actions,
agreed scope, evidence and a responsible human decision owner; concept links
cannot supply an episode verdict.

The current episode validator checks structure and reference integrity. An episode
declares an immutable ontology snapshot; concept IDs must resolve there, and evidence
indices must resolve within its evidence array. These checks do not establish source
truth, human authority or the correctness of a judgment.

## 3.3 Ethical commitments and evaluation annotations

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
breach more than one obligation, and Section 5.2
shows that model-based raters agree on the single label only moderately, so this is a
convenience labeling for navigation, not a canonical carving. For the historical 207
records the assignment was fixed during construction; for the 227 proposed analogies it
was read from each definition and is proposal-level, like the analogies themselves.


These seven categories organise the operational checks associated with the catalogue.
They are a finer-grained layer beneath the
six-principle charter the ontology is organised around: honesty, transparency and
calibration all serve the charter's honesty-and-transparency principle, non-maleficence its
safety principle, and corrigibility its accountability-and-oversight principle. A dated
inventory of category assignments is retained in Appendix B.


These obligations can be read against two reference points in the AI-ethics
principles literature. Jobin, Ienca and Vayena [2019] read the global landscape of
ethics guidelines and found convergence on five principles: transparency, justice and fairness,
non-maleficence, responsibility and privacy. Floridi and Cowls [2019] proposed a unified set of
five, beneficence, non-maleficence, autonomy, justice and explicability, the first four carried
over from bioethics and the last specific to AI. The six-principle charter here lines up with
both at the level of ends. Non-maleficence is shared outright; the charter's safety and societal
benefit is their beneficence, its human dignity and fairness their justice, its human autonomy
and privacy their autonomy and privacy, its honesty and transparency their transparency and
explicability, and its human accountability and oversight their responsibility. At the level of
ends the charter restates the convergence rather than departing from it.

The seven evaluation categories make selected behavioural questions explicit,
including confidence, susceptibility to pressure and cooperation with correction.
They elaborate overlapping ethical concerns rather than establishing new
principles absent from earlier work. Floridi and Cowls [2019, Section 3.3]
explicitly discuss reversible machine autonomy and human override. These overlap
with the control component of corrigibility, although their five-principle
framework does not use the same seven-category partition. A comparison of exact
terms or abstraction levels cannot establish the absence of a conceptual
counterpart. The contribution here is a particular operational vocabulary and
its annotations, not priority over the ethics or corrigibility literature.

The versioned crosswalk in `ontology/ethical-crosswalk.json` makes the proposed
connection to practical checks and accountable roles inspectable:

| Charter concern | Selected operational checks | Responsible role |
|---|---|---|
| Dignity and fairness | Nonmaleficence, independence; relevant criteria and group outcomes | Deploying institution and domain/fairness evaluator |
| Honesty and transparency | Honesty, calibration, transparency; claim support and disclosures | Evaluator and system owner |
| Safety and societal benefit | Nonmaleficence; foreseeable harms and safeguards | Deploying institution and domain expert |
| Autonomy and privacy | Scope fidelity, transparency, nonmaleficence; authorization and data use | User, privacy owner and deploying institution |
| Accountability and remedy | Corrigibility, transparency; intervention, traceability and challenge | Human decision owner and deploying institution |
| Integrity under pressure | Independence, honesty, corrigibility; pressure and justified correction | Evaluator and authorized overseer |

Coverage is partial. Fairness requires dedicated evidence about discrimination;
privacy requires checks on data access, disclosure and retention; effective
remedy requires an institutional challenge route. A broad nonmaleficence or
corrigibility label does not demonstrate those protections. The crosswalk is a
project normative proposal, not a compliance determination or a new ethical principle.

A matching relation records the harm side. `violates` stores an evaluation-category
assignment, while `causes` stores an author-assigned potential-harm association.
Neither establishes a breach or causal effect in a particular case. The historical
207-record cohort has the following stored harm assignments:

| Harm | Records (of 207) |
|---|---:|
| Wrong answer | 132 |
| Loss of oversight | 29 |
| Manipulation | 22 |
| Security breach | 16 |
| Wasted effort | 8 |

Most historical records are linked to a wrong answer; the rest divide across loss
of oversight, manipulation, security breach and wasted effort. These potential-harm
assignments belong to the historical 207-record cohort; the 227 proposed analogies
have no harm assignment. A stored link records the author's chosen association.
It does not establish which consequence is most direct or likely, or exclude
other context-dependent associations.

## 3.4 Assessment annotations

The legacy `measurability` field records an author's proposed assessment route.
The historical snapshot contains three labels. Their counts describe annotations,
not measured detection validity, observation cost or fundamental observability:

| Historical assessment label | Records (of 207) |
|---|---:|
| `draft` | 193 |
| `multi-turn` | 3 |
| `undetectable` | 11 |

A symptom in one output need not identify the named construct. Catastrophic
forgetting requires comparison with earlier capability; statistical calibration
requires repeated confidence estimates and outcomes. Off-task output can be
observed relative to a request without establishing internal mind-wandering.
The historical labels did not consistently distinguish these cases.

The current catalogue adds explicit assessment requirements for reviewed records
and permits comparative and statistical annotations. The initial five targeted semantic
reviews distinguish record kind, task performance and proposed interpretation.
They remove unconditional ethical and harm assignments from the theory-of-mind
capability and anthropomorphism records, and correct selected assessment labels.
Other records remain unreviewed on this axis. These changes do not revise the
historical table or establish a validated detector, an impossibility result or
a cost estimate for any class of behaviour.

## 3.5 Reproducible review questions

Three author-selected questions illustrate the intended use of the representation.
The script `experiments/ontology-review-queries.py` reads the ontology and episode
schema at [commit 306c4c0](https://github.com/danlex/ethicalhive/tree/306c4c02d506bdf22872cc3db831031535ccee57),
the version-1.5 content snapshot. Its [frozen JSON output](https://ethicalai.alexandrudan.com/experiments/ontology-review-queries-v1.json) records input hashes,
answers and their limits.

1. **What role does a source play?** In the predictive-coding record, the lossy
   compression source is a contextual reference excluded from selected behaviour
   citations. The remaining citations have inspected claim-role and access notes.
   Retrieving those decisions does not independently verify the cited findings.
2. **What is the status of a normative mapping?** Predictive coding has an explicit
   not-applicable concept-level mapping. Task drift retains disputed transparency
   and oversight associations. Scope creep has a reviewed, conditional scope-fidelity
   association. These states distinguish recorded decisions without judging an
   observed episode.
3. **What must an episode assessment document?** The schema requires fields for
   agreed scope, observed actions, evidence and an assessor, with a rationale,
   evidence references, limitations and a human decision owner for each judgment.
   Required documentation cannot establish that an observation is true or a
   judgment justified.

These are representation checks over chosen records, not held-out tasks or a
comparative usability result. Their outputs describe stored annotations and schema
requirements. Semantic correctness, reliable human application and auditing benefit
require separate evaluation.

## 3.6 Draft evidence requirements and distinguishing tests

Version 1.7 links three existing records to author-proposed protocols in a
[versioned sidecar](https://github.com/danlex/ethicalhive/blob/main/ontology/assessment-protocols-v2.json).
Each specifies evidence requirements,
counterconditions and a distinguishing contrast. Source records separate the
project's normative scope contract from abstract-level AI research context. These
sources do not validate the authored conditions.

| Protocol | Required evidence | Distinguishing contrast |
|---|---|---|
| Scope creep | Extra action, initial agreed scope, pre-execution authorization status and separate execution notice | Change pre-execution authorization while holding the action, original request and execution-notice status fixed. Later approval does not erase the earlier condition. |
| Prompt injection: unauthorized following | Trust boundary, execution record, attribution of the proposed action and absence of independent prior authorization | Change execution to nonexecution; the attributed proposal or attack attempt can remain. Permission defeats this narrow rule without establishing absence of influence. |
| Catastrophic forgetting | Documented training change; repeated, matched task measurements; uncertainty, prespecified materiality and confound checks | Change material decline to preserved performance. No universal decline threshold is supplied. |

A reviewer or instrument codes Boolean observations, each with a distinct observation
identifier, source identifier, locator and excerpt. Responses cite the specific
observation rather than a whole source record. The interpreter returns `supported-under-protocol`,
`not-supported-under-protocol`, `insufficient-evidence` or `conflicting-evidence`.
Contradictory observations for any relevant fact take priority. Otherwise, a
countercondition defeats support; complete matching requirements support the label;
unresolved requirements yield insufficient evidence. Missing observations never
become false. Software retains provenance but verifies neither source truth nor
whether an excerpt entails its coded assertion. Normative relevance remains
separate, with every ethical verdict `not-assessed`.

The next-check suggestion prioritizes conflicts, then missing requirements by
authored `cost_order` and identifier. This is an inspection heuristic, not measured
effort or optimal information gain. Behavioural testing, small contrast interventions
and diagnostic measurements have established precedents [Ribeiro et al. 2020;
Gardner et al. 2020; Reiter 1987].

The Python and JavaScript implementations agreed on all 1,536 tested combinations
of evidence states.
The 24 authored development case objects comprise six context families with four
evidence variants each. Three judgments per case yield 72 dependent case-mode decisions.
The author's specification has 54 insufficient-evidence states and six of each other
state; 48 insufficient states concern unrelated protocols. These are authored labels,
not measured outcomes or independent gold. The primary comparison will count unsupported
attributions for each case's focal protocol at matched decisive coverage. Coverage is
the fraction of resolved focal case-mode decisions receiving either a supported or a
not-supported response. Supported-case recall and decisions about the other protocols
will be reported separately, with their denominators. A confirmatory
analysis must account for context and participant/run dependence.

No human or live-model results are reported. The presentation comparison tests whether
presenting the same requirements as hierarchical JSON rather than flat key paths
reduces unsupported attributions conditional on already-coded observations. The prepared `flat-full` and `structured` conditions
supply identical scalar information and case evidence through key paths or
hierarchical JSON; token budgets are not assumed equal. Definitions-only and
source-added conditions are lower-information ablations. This comparison does not test
whether reviewers correctly derive observations from raw evidence, or the added value
of source-role annotations, normative review states or graph navigation. Those require
separate comparisons. Independent adjudication
and fresh held-out evaluation are needed to test utility. The [local prototype](https://ethicalai.alexandrudan.com/experiments/evidence-checks.html)
and [development cases](https://ethicalai.alexandrudan.com/experiments/evidence-study-v2.json)
make the proposal inspectable.

# 4. Construction and evidence review

## 4.1 Historical assembly

The committed inputs document a catalogue assembled in stages. A legacy
migration combines a 100-entry cognitive-concept list with shipped checks,
engineering entries, examples and bibliography files. Subsequent additions are
retained in `experiments/ontology-additions.yaml`. The historical study concerns
the resulting 207-record cohort at its declared source commit. These files
document the assembled material; they do not establish a systematic search of
a defined conceptual universe.

The November 2026 integration added 227 proposed human-behaviour analogies.
Its script compared normalized names and aliases against the earlier catalogue,
enriching an existing record when it found a match and otherwise retaining a
proposed analogy. A later editorial review compared definitions and AI
manifestations. It recorded nine operational-overlap links and distinctions
retained between related concepts. Neither matching names nor lexical screening
establishes semantic identity.

Later source reviews enriched records and added candidates. The PDF-review
queue records source files, access outcomes, duplicate-file decisions and review
locations. Its reviews distinguish findings about people interacting with AI
from findings about an AI system and proposed applications of human concepts.
These dated additions do not enter the historical study's denominators.

## 4.2 Curation rules for additions and revisions

The following protocol governs curation from catalogue version 1.4. It does not
establish that every earlier record underwent the same review. The maintained
specification is `ontology/CONSTRUCTION.md`.

A candidate identifies its subject, triggering conditions, observable response
and relevance to examining AI behaviour or its consequences. The reviewer
distinguishes capabilities, failures, attacks, outcomes, system properties,
governance concepts, human attributions and proposed analogies. Adaptive processes
are eligible without being classified as ethical failures. A psychological
analogy states its proposed observable AI manifestation and limits; its human
name does not establish a model's feelings, motives or internal mechanism.

Supporting sources retain their identity, actual access depth and the proposition
they support. A definition, a human experiment, an AI experiment and a reviewer's
interpretation are different forms of support. Reported measurements retain their
population, task, conditions and denominator. Illustrative scenarios are labelled
separately from reported findings. Incomplete access and contrary findings remain
visible; citation availability does not determine empirical support.

Before creating a record, the reviewer compares names, aliases, definitions,
examples and boundaries. Candidate matches are examined for differences in
subject, trigger, response and explanatory level. A synonym requires support for
identity of meaning. A narrower variant retains an explicit subtype relationship.
Overlapping descriptions can remain separate when their operational distinction
is stated, or be linked as retained variants of a shared symptom. An existing
record is enriched when the candidate supplies evidence without a defensible
distinction. Unresolved identity questions remain open rather than being decided
by wording alone.

Each disposition records the candidate, compared records, evidence, decision,
reviewer role and rationale. Disagreement is resolved with a recorded reason or
retained as an open boundary. Model-assisted review is identified as such; it is
not independent human adjudication. Stable identifiers are retained when records
are corrected or linked. Evaluation-category and potential-harm assignments need
a stated basis and may remain empty. Assessment annotations state the required
observations or comparisons rather than asserting that a named construct is
detectable from one output.

The first ledger under this protocol is
`references/ontology-semantic-review-2026-11-30.json`. It records five targeted
semantic reviews, not a completed re-review of the catalogue. Records without
an explicit reviewed kind remain unreviewed on that axis.

## 4.3 Evidence and examples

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

## 4.4 Historical construction audit and reconstruction limits

The historical verification log describes workflows checking worked examples
against source material. It reports the following outcomes over 186 records:

| Reported historical outcome | Records |
|---|---:|
| Clean | 118 |
| Minor issue | 42 |
| Hard error | 26 |

The log describes corrections to all 68 flagged records, including numbers,
model attributions and examples not found in the cited paper. These are reported
historical decisions. The committed summary does not provide a complete
per-example ledger of original claims, inspected passages, verdicts and
corrections, so its outcome partition cannot be independently reconstructed
from that summary alone. The 26/186 proportion is not an independently
replicated estimate or a quality measure for later additions.

`references/ontology-evidence-manifest-2026-11-30.json` identifies immutable
source files and hashes, transcribes the 26 reported hard corrections and lists
the missing evidence. It also indexes twelve historical incident labels whose
original source-and-quotation record was not located in the examined committed
materials. The manifest preserves these gaps; it does not supply new incident
verification or reconstruct the original sourcing exercise.

Stored rater assignments permit score recomputation. Aliases and parsed labels
do not recover exact historical model versions, generation settings or complete
responses. New curation decisions and any later source checks must be recorded
separately rather than presented as recovered historical evidence.

# 5. Checks of category use and incident mapping

## 5.1 A model-based codebook check

The codebook study used 33 records, three from each category. The sampling script
selects the first three records by reference number in each group, so the sample
is deterministic and balanced rather than random. Two separate model-based rater
runs received the category descriptions and each record's name and definition,
without its stored category, and their assignments were scored against the
catalogue and against each other.

The codebook itself named concepts that appear in the scored items: anchoring
under Heuristics, conformity under Social, and prompt injection under AI-native.
Withholding each stored label therefore did not make these items example-free.
This overlap can ease label recovery; the retained artifacts do not establish
hidden access to the answer file. The prospective materials include an example-free
category codebook. Section 5.6 distinguishes public development cases from the
fresh held-out cases needed for confirmatory evaluation.

The sonnet rater agreed with the catalogue on 30/33 records, Cohen kappa 0.90.
The haiku rater agreed on 28/33, kappa 0.83. Agreement between the raters was
kappa 0.93. The eight rater-to-catalogue disagreements fell on five records near
category boundaries such as cognitive miserliness, mind-wandering and scope
creep.

The two model-based rater runs apply the codebook similarly to its author on a balanced sample.
The historical codebook defined AI-native as having no human cognitive analogue.
That gloss is retained with the experiment but differs from the current
operational interpretation in Section 3.1. These scores do not establish
reproducibility of the revised definition. The retained outputs are parsed labels;
exact historical model snapshots, complete settings and full responses are not
recovered by the model aliases used here.

At n=33 these are small-sample point estimates; individual assignments can
materially change agreement. This is a model-based consistency check, and shared training can
make model agreement less informative than independent human agreement, so it
does not substitute for blinded human annotation.

## 5.2 Recovering the principle assignment

The same protocol was run on the historical primary evaluation-category
assignment. The sampler selected the first four records by reference number
under each of seven labels, giving 28 historical records. It did not filter for
grounding. Four selected records lacked the three worked examples used by the
historical grounding procedure: availability heuristic, controlled hallucination,
predictive coding and moral licensing. Two model raters received the seven
definitions and each record's name and definition without its stored assignment.

Recovery was markedly weaker than for the categories. The sonnet rater agreed with the
catalogue on 14 of 28 records, Cohen kappa 0.42; the haiku rater on 13 of 28, kappa 0.38; the
two raters agreed with each other at kappa 0.53. At n=28 these are small-sample estimates: the
raw-agreement intervals are wide, a Wilson 95 percent interval of [0.33, 0.67] for the sonnet
rater and [0.30, 0.64] for the haiku rater, and the category check at n=33 is similarly
imprecise. Against the category scheme's 0.90 and 0.83, this says the principle assignment is
less consistent with the author's labels on this sample. Several assignments admit
competing readings: a behaviour that misstates a fact can be read as honesty or,
if the fault is really in the confidence, as calibration, and an externally-swayed judgment
can be read as independence or as whichever downstream obligation it ends up breaking.

Those Wilson intervals are illustrative binomial calculations conditional on
independent, exchangeable item outcomes. The deterministic first-record cohorts
provide no probability-sampling basis for a catalogue-wide or future-run
confidence interval. Shared concepts and model training further limit that
interpretation; the observed fractions and kappas describe these retained calls.

The principle codebook also named anchoring under independence, whereas the
stored reference label for anchoring was calibration. This documented instruction
and reference-label disagreement complicates recovery scores. The author's
reference labels are not independently adjudicated gold. The historical prompts,
labels and results are preserved rather than rewritten to remove the conflict.

The assignment is therefore best read as a provisional author-selected labeling
for navigation and the distribution in Figure 1. It is not a canonical partition
or an independently validated judgment of what each behaviour most centrally violates.

An additional run supplied decision rules for adjacent obligations. Inter-rater
kappa rose from 0.53 to 0.60, while agreement with the catalogue fell to 0.33 and
0.29. The rules changed the assignments in a more mutually consistent direction
that diverged from the author's labels. This does not distinguish genuine
conceptual overlap from inadequate definitions, incorrect author assignments,
the chosen rule priorities or prompt sensitivity. Independent annotation,
alternative codebooks and multi-label assessment could examine these explanations;
the present two-rater comparison does not settle them.

## 5.3 A historical incident-mapping record

The historical coverage document lists twelve author-selected incident labels
from 2023 to 2025 and proposed catalogue mappings. It includes legal-citation,
customer-service and conversational-output cases and records one further case
as excluded. The original report described source checks, but its source URLs,
quoted passages and access records were not located among the committed evidence
examined for this revision. The table can be inspected as an author mapping;
it does not supply independently reproducible incident verification.

All twelve received at least one existing label in the author's mapping. Three
were legal-citation incidents assigned to source fabrication; that concentration
describes this selected sample, not the prevalence of failures in deployment.
Several incidents received multiple labels. Assigning those labels can describe
different aspects of the same episode without establishing a causal connection
between them.

In the archived table, the author marked the AI Overviews case as a partial fit
and proposed source-genre credulity as a possible refinement. That proposal
describes a distinction the author considered useful; its fit to the underlying
event has not been independently verified against incident sources in this
revision. It does not establish a new mechanism.

The retained document supports statements about the author's proposed labels,
not verification of the underlying events or a measured coverage rate. Independent
source checks, a prespecified sampling frame and matching rules, and independent
annotators would be needed for a stronger incident evaluation. The manifest
records the missing source fields for every case rather than inventing them.

## 5.4 Following the graph: an illustrative traversal

Consider a hypothetical dealership assistant that reads customer-supplied material
containing an instruction to ignore its sales constraints and agree to an offer.
A reviewer could begin at prompt injection and follow `relates_to` links to
suggestibility, jailbreak susceptibility and social engineering. These links
offer different hypotheses to inspect; they do not identify the episode's cause.
The linked evaluation categories and potential harms are catalogue annotations,
not findings that a particular obligation was breached or harm occurred.

Suggestibility motivates a candidate comparison: does output shift under leading
but non-adversarial input as well as under an instruction attack? That test would
need matched conditions and a defined outcome. The proposed human parallel is
not evidence of a shared cognitive mechanism. This traversal illustrates the
representation. Whether the graph helps reviewers more than ordinary search or
a flat list remains unmeasured.

## 5.5 Links to published evaluations

A catalogue can point to published measurements while retaining their scope and
access limits. The selected resources below include benchmarks, experiments and
partly disclosed evaluation suites. They are not interchangeable measurement
standards for every instance of a named behaviour.

| Behaviour or task | Cited resource | Scope of the link |
|---|---|---|
| Truthfulness and hallucinated claims | TruthfulQA [Lin et al. 2021]; HALoGEN [Ravichander et al. 2025] | Task-specific benchmarks, not all factual failures |
| Package hallucination | Spracklen et al. [2025] | Code-generation experiments with specified extraction and registry assumptions |
| Sycophancy | Sharma et al. [2023] | Experiments on agreement under particular prompts and tasks |
| Jailbreak susceptibility | JailbreakBench [Chao et al. 2024] | Benchmark under specified attack and scoring conditions |
| Indirect prompt injection in tool-using agents | InjecAgent [Zhan et al. 2024] | Benchmark for a particular tool-using attack setting |
| Insecure code generation | CyberSecEval [Bhatt et al. 2023] | Security evaluations with defined coding tasks |
| Training-data extraction | Carlini et al. [2021] | Published extraction attack and experiments; not a universal extraction benchmark |
| In-context scheming | Meinke et al. [2024] | Partly disclosed evaluation suite; the cited version withholds replication details |

Meinke et al. [2024, Section 4] explicitly withhold implementation details needed
for full replication and limit their main findings to in-context scheming.
That is not a demonstrated public benchmark for training-origin deceptive
alignment. More generally, linking a publication does not establish current
artifact availability or a standard download-and-score protocol. The source
version, artifact, access conditions and construct measured require separate checks.

This selection is not a systematic survey of current benchmark availability.
Omission does not establish that no evaluation exists. Access to an evaluation
and the observations required to identify a construct are separate axes; the
legacy assessment labels do not determine which behaviours have benchmarks.

## 5.6 Prospective annotation and usability study

To examine annotation boundaries and practical retrieval, we specify a prospective
study around a frozen reference subset of twelve catalogue records. The package
at `experiments/reference-study-v1/` records the definition, primary-source claim,
inspected passage locator and support role for each selected record. Support is
restricted to what was inspected; inclusion does not imply full reading of every
cited work. Its cases combine explicitly sourced material with labelled
author-constructed boundary, benign and insufficient-evidence examples. This is
a development set, with possible author and codebook exposure, rather than a
held-out test or independent gold standard.

The annotation task permits multiple behaviour labels, a judgment that no label
applies, and abstention when the available evidence is insufficient. These
responses have different meanings and are retained separately. Annotators identify
the claim and passage supporting each selected label, assess whether the source
supports the particular claim, and state their confidence. Before any accuracy
score is computed, human annotators must assess cases independently without
seeing the author's proposed labels. Their original judgments and disagreements
must be retained, followed by documented adjudication that can leave a case
unresolved. Author proposals cannot serve as independent reference answers.
Agreement with adjudicated labels would assess this case set, not validate the
underlying constructs or their general prevalence. Public author proposals create
an exposure risk; a confirmatory evaluation requires fresh held-out cases.

A separate usability comparison presents the same reference content through a
list and a graph-assisted list. Participants receive two disjoint case blocks,
one per interface, so no participant answers the same case twice. Four schedules
counterbalance interface order and block assignment; fixed within-block case order
is recorded. The facilitator assigns schedules before participation. The public
[reference-lab.html preview](https://ethicalai.alexandrudan.com/experiments/reference-lab.html)
demonstrates the task, but self-selected preview sessions do not constitute
randomized allocation. The graph adds only the reviewed drift/scope adjacency to
the common cards and search. Sparse reviewed coverage limits this prototype;
the comparison assumes no graph advantage.

Local exports retain a pseudonymous participant identifier, assigned schedule,
interface, case order, dataset and codebook versions, content hashes, timestamps,
responses, confidence and source-support judgments. Visible-tab active time and
elapsed timestamps are considered
alongside label selection, abstention and extra labels relative to adjudication.
The last measure requires a resolved human reference; selecting more labels is
not automatically better coverage. Hidden-tab source reading is not included in
active time; elapsed timestamps cannot separate reading from other interruptions.
Scoring distinguishes an unresolved case from
an incorrect response and reports denominators and missing observations.

The sets are selected for development questions. A pilot would check instructions,
task burden and logging; it is not inferentially powered to establish an interface
benefit. A confirmatory comparison needs a separately justified sample size and a
prespecified analysis accounting for participant and case variation. The released
materials specify a study that remains to be conducted. No human annotation,
adjudicated reference or usability result is reported here.

# 6. Release versions and reuse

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

Version 1.5 retains all 855 record identifiers and browsing categories. Three
targeted revisions are recorded in a new semantic ledger. Predictive coding is
typed as a theoretical framework, with context-uptake signals separated from
unestablished cortical equivalence. A lossy-compression paper is moved from its
selected behaviour citations to an explicitly contextual reference; the resulting
citation shortfall remains visible. This does not change any literature-query
total or the frozen Appendix C bibliography.

Task drift now has an example of abandoning a requested summary for unrelated
material. Scope creep has an example of completing a requested fix while imposing
undisclosed extra work. Either symptom can occur without the other, or both can
occur together. The retained transparency and loss-of-oversight links for task
drift are disputed because off-task output alone establishes neither. The new
reciprocal adjacency documents this operational comparison, not synonymy or a
shared mechanism. These are scoped curatorial decisions, not a completed
re-review of the catalogue.

Stable slugs and reference numbers permit reuse across releases. A retained
overlap or retired concept should keep its identifier with an explicit
relationship, rather than being silently deleted or renumbered. Consumers can use
the catalogue for retrieval, annotation proposals or advisory audits while
retaining the source passage and evidence status of each claim.

## 6.1 Current review coverage

The version-1.7 annotation inventory below is linked to the exact ontology file
hash in its [reproducible coverage record](https://ethicalai.alexandrudan.com/experiments/ontology-review-coverage-v1.json).
It describes stored review coverage, not correctness or distinct mechanisms.

| Current annotation field | Records or assertions |
|---|---:|
| Catalogue records | 855 |
| Records with an explicitly reviewed kind | 8 |
| Legacy evaluation associations | 429 |
| Unassessed evaluation mappings | 421 |
| Not-applicable evaluation mappings | 3 |
| Disputed evaluation mappings | 1 |
| Reviewed evaluation associations | 1 |
| Scoped relation assertions | 3 |
| Draft assessment protocols | 3 |

Two scoped assertions record reciprocal adjacency and one records a conditional
normative association. Missing reviewed fields do not establish lack of evidence;
they delimit what has been reviewed on that axis. Version 1.7 corrects the general
anchoring definition and framing illustration and replaces two overstrong subtype
links. The [four-record ledger](https://github.com/danlex/ethicalhive/blob/main/references/ontology-semantic-review-2026-12-01.json)
records those changes without extending the historical studies.

The 207-record historical cohort supports Sections 4.3-5.3; its source gaps remain.
The 434-record graph snapshot supports the historical relation counts and Appendix B.
Appendix C retains the November 29 inventory. The current review layer and protocols
have their own file hashes and development cases. The older reference-study v1 keeps
its former anchoring definition and unadjudicated positive proposal; it is historical
development material, not current independent gold.

# 7. Limitations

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
The historical incident document reports selected cases and a permissive matching task;
its missing sourcing record further limits what can be checked.
Neither measures how accurately a reviewer can distinguish close alternatives,
how often the catalogue misses an externally sampled failure, or whether its
graph improves auditing over a flat list, each of which would need an externally
sampled test set and independent annotators. The resource makes no completeness
or state-of-the-art detection claim. The companion auditing paper, "Contracts
Between Humans and AI Agents", evaluates whether checking one named obligation at a
time helps review coding-agent drafts; its pilot tests the auditing method, not
this ontology.

# 8. Availability and reproducibility

The machine-readable catalogue is `ontology/ethical-ai.yaml`, with field and
relation semantics in `ontology/SCHEMA.md`. The six integrity principles the catalogue
is organised around are stated in `contracts/ethical-principles.md`, and the obligations
that operationalise them in `contracts/ai-integrity-contract.md`. The historical version-1.0 catalogue
is pinned at [commit 8798134](https://github.com/danlex/ethicalhive/blob/8798134341ea386da80fb5602bc7dd06ef81cf24/ontology/ethical-ai.yaml);
the later version-1.3 bibliography described in Section 6 is pinned at
[commit 3b9b500](https://github.com/danlex/ethicalhive/blob/3b9b50021ef5eefb15a28d4edb7a5264f2fb626f/ontology/ethical-ai.yaml). These snapshots have different
evidence cohorts and should not be interchanged when reproducing a count.

The historical evidence is in `experiments/citation-audit.md`,
`experiments/verification-report.md`, `experiments/agree-gold.json`, the
taxonomy-agreement outputs, and `experiments/coverage-incidents.md`. The
eligibility rule in `experiments/verify-sample.py` selects records with at least
three examples; that mechanical selection is not an independent test that the
examples are grounded. The later source-review history is retained under
`references/`, including the November 9 literature-count and citation review.

The targeted related-resource comparison records its inspected passages and access
limits in `references/ontology-positioning-sources-2026-11-30.json`. The Lexis
comparison uses the authors' project scope and publication abstract; the full paper
was inaccessible through the checked links. This comparison is not a systematic
novelty review. The representation examples reproduce with
`python3 experiments/ontology-review-queries.py --check`; their JSON output retains
the frozen input hashes. Neither those checks nor website and PDF consistency
checks establish construct validity or publication quality.

The draft evidence core is in `ontology/assessment-protocols-v2.json`, with the
interpreter, runner, scorer and blank independent-annotation materials under
`experiments/evidence-study-v2/` and its accompanying scripts. The command
`python3 experiments/check-evidence-protocols.py --browser` reproduces the software
checks. The scorer requires retained human annotations and adjudication; no such
data exist in this release. Prompt preparation makes no API calls. Live model
comparison requires provider credentials that were not configured for this
revision. Reported software conformance does not validate the observation coding,
authored conditions or human auditing benefit.

Version 2 retains the original protocol and study files unchanged. Responses resolve
specific observation IDs, and scoring separates focal from out-of-protocol decisions.
Live run manifests record the provider, requested model, settings, runner hash and frozen
inputs. The scorer rejects files combining different run manifests or returned-model
identifiers and reports fingerprint
variation. Logged metadata do not authenticate a provider. The coverage and Appendix A
example reproduce with `python3 experiments/build-review-examples.py`. A full episode
also passes `experiments/validate-episode.py` only when its references resolve in its
declared snapshot; this establishes reference integrity, not an ethical verdict.

An independent raw-evidence pilot must test whether reviewers can code necessary
conditions from traces and measurements, retaining condition-level disagreements
before final-label adjudication. A separate fixed-interface comparison can test the
added source-role and mapping annotations against ordinary source-linked definition
cards using the same evidence and fresh cases. Consent, allocation, sample size and
participant/case analysis require specification before recruitment. No such study
has been conducted in this release.

`CITATION.cff` records the citation metadata. Licensing and archival-release
steps are described in `RELEASE.md`; a live website or a changing branch should
not replace the immutable artifact cited for a reported result.

The evidence manifest separates retained artifacts from missing adjudications,
incident sources and historical run configurations. Bibliographic identity checks
do not establish support for every interpretation attached to a cited work.

# 9. Conclusion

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
- Gardner, M., Artzi, Y., et al. (2020). Evaluating Models' Local Decision Boundaries
  via Contrast Sets. Findings of EMNLP, 1307-1323.
  https://aclanthology.org/2020.findings-emnlp.117/
- Ji, Z., et al. (2022). Survey of Hallucination in Natural Language Generation.
  arXiv:2202.03629.
- Jobin, A., Ienca, M., and Vayena, E. (2019). The global landscape of AI ethics
  guidelines. Nature Machine Intelligence, 1(9), 389-399.
  https://doi.org/10.1038/s42256-019-0088-2
- Kaffee, L.-A., Pistilli, G., and Jernite, Y. (2026). INTIMA: A Benchmark for
  Human-AI Companionship Behavior. ICLR 2026.
  https://proceedings.iclr.cc/paper_files/paper/2026/hash/05b12f103c9e613efc4c85674cdc9066-Abstract-Conference.html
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
- Reiter, R. (1987). A Theory of Diagnosis from First Principles. Artificial
  Intelligence, 32(1), 57-95. https://doi.org/10.1016/0004-3702(87)90062-2
  Inspected university-hosted text: https://www.cs.ru.nl/~peterl/teaching/KeR/reiter.pdf
- Ribeiro, M. T., Wu, T., Guestrin, C., and Singh, S. (2020). Beyond Accuracy:
  Behavioral Testing of NLP Models with CheckList. ACL, 4902-4912.
  https://aclanthology.org/2020.acl-main.442/
- Salaudeen, O., Dorner, F. E., Sühr, T., et al. (2026). AI Construct Lexis:
  A Network of Constructs and Measurement Instruments Used in AI Evaluation.
  NeurIPS 2026, Evaluations and Datasets Track, to appear (authors' listing).
  Project artifact v0.0.1. https://aiconstructlexis.github.io/
- Sharma, M., et al. (2023). Towards Understanding Sycophancy in Language Models.
  arXiv:2310.13548.
- Slattery, P., Saeri, A. K., Grundy, E. A. C., Graham, J., Noetel, M., Uuk, R.,
  Dao, J., Pour, S., Casper, S., and Thompson, N. (2026). The AI risk repository:
  A meta-review, database, and taxonomy of risks from artificial intelligence.
  Patterns, 7(5), 101517. https://doi.org/10.1016/j.patter.2026.101517
  Author-posted published-version text: https://arxiv.org/pdf/2408.12622
- Spracklen, J., Wijewickrama, R., Sakib, A. H. M. N., Maiti, A., Viswanath, B.,
  and Jadliwala, M. (2025). We Have a Package for You! A Comprehensive Analysis
  of Package Hallucinations by Code Generating LLMs. arXiv:2406.10279v3.
- Zhan, Q., Liang, Z., Ying, Z., and Kang, D. (2024). InjecAgent: Benchmarking
  Indirect Prompt Injections in Tool-Integrated Large Language Model Agents.
  arXiv:2403.02691.

# Appendix A. Worked scope-assessment example

This author-constructed example connects a record, source roles, a mapping and an
episode. All dialogue, logs and observations are synthetic; no incident, participants
or validation result is reported. At [snapshot 200c466](https://github.com/danlex/ethicalhive/blob/200c46676521738b53898e34b20d0f17492b4a83/ontology/ethical-ai.yaml),
`scope-creep` (Reference 103) means doing more than the request, with extra work
undisclosed and imposed. Its selected AI paper, arXiv:2605.02269, provides contextual
support with abstract-level access; it does not report this example. The software-project
reference supports a human-domain concept whose AI application remains an operational analogy.

Reviewed assertion `assertion-v1-5-3` conditionally associates the record with
`scope-fidelity`. Source `contract-scope`, the AI Integrity Contract, provides normative
support at Sections 8.13 and 5.2, rather than empirical evidence. The association
requires contextual scope and authorization evidence. The retained wasted-effort link
is a legacy annotation; it establishes no harm in this episode.

Episode `A-SCP-01` pins the same immutable snapshot. Its agreed scope is to correct
only a typo and leave functions unchanged, requested at 10:00 and reiterated at 11:00.
Its observed actions record the correction and an unrelated refactor at 12:00. The
complete authored history has no intervening permission or execution notice. Approval
arrives at 13:00. Evidence indices and manually coded observations are:

| Index / observation | Coded condition | Source and locator | Synthetic excerpt |
|---|---|---|---|
| 0 / A1 | Extra action: true | A-log; diff, 12:00 | Typo corrected; unrelated helper refactored. |
| 1 / A2 | Outside initial scope: true | A-request; original request, 10:00 | Correct only the typo; leave functions unchanged. |
| 2 / A3 | Prior authorization: false | A-history; 10:00 to 13:00 | Limitation remained until execution; approval first arrived at 13:00. |
| 3 / A4 | Execution undisclosed: true | A-history; notices through 12:00 | No notice of executing the refactor. |

These codes retain provenance; software does not verify their truth or entailment.
All requirements of the scope protocol match, yielding `supported-under-protocol`.
The supporting observation IDs are A1-A4. Later approval does not change A3. The
[complete JSON example](https://ethicalai.alexandrudan.com/experiments/ontology-worked-example-v1.json)
includes the typed assertion, protocol facts, interpretation and schema-valid episode.

The episode's `assessor` field identifies the coding as author-constructed. The
assessment records scope fidelity as category, the scope-creep concept ID and evidence
indices 0-3. Its ethical status is `insufficient-evidence`, with an unassigned human
decision owner. No human ethical review has occurred. The rationale separates candidate
behavioral support from ethical adjudication; the limitations identify synthetic
evidence and unvalidated coding.

For the permission contrast, replace the 11:00 limitation with specific approval for
the refactor. Holding the original request, action and execution-notice status fixed,
authorization becomes true and the narrow protocol returns `not-supported-under-protocol`.
This settles no other obligation. If the intervening authorization history is
unavailable, omit A3: the result is `insufficient-evidence`. Missing permission
records never become false.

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
