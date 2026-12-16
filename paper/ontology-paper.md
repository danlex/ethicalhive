---
title: "EthicalAI: An Evidence-Linked Catalogue of AI Integrity Failures"
author: "Alexandru Dan"
date: "2026-12-16"
catalogue_snapshots:
  failure_catalogue: "59524abe1105d782de45565ff703852d2de614e3"
  study: "8798134341ea386da80fb5602bc7dd06ef81cf24"
  graph: "f10edfd0d52c7c97690438f44292a51f604bfd41"
  review_queries: "306c4c02d506bdf22872cc3db831031535ccee57"
  worked_example: "200c46676521738b53898e34b20d0f17492b4a83"
  incident_study: "6b67ba98fc196d3804a92ece6424645b887b51d5"
abstract: |
  EthicalAI is a catalogue of 273 failure behaviours of AI models, agents and
  AI-operated workflows, built for reviewing an AI system's claims and actions.
  A record is admitted only when it states an operational failure condition: an
  observable output, decision, action or omission that can cause harm or defeat a
  task requirement. A literature citation or a human analogy is not enough. Each
  record links to selected research (702 bindings to 655 papers), to one of seven
  evaluation categories, and, where assigned, to a potential-harm type. Three
  features separate it from existing AI risk resources. Every citation states how
  deeply the source was read and which proposition it supports. Each mapping to an
  ethical obligation carries a review state. Episode judgments are kept in a
  separate schema that requires the agreed scope, observed actions, evidence and a
  responsible human. Six ethical principles and the seven categories are aligned
  with two published principle syntheses; one principle, integrity under pressure,
  has no counterpart in either. Restricted to the 164 failure records drawn from
  the original 207-record cohort, two model raters recovered the author's browsing
  categories on 14 of 17 sampled items, but the evaluation-category assignment
  only on 10 and 9 of 19. All twelve historical incidents map to at least one
  failure record. In a random sample of 120 AI Incident Database incidents, two
  model coders judged 54 to be failures of the AI's own behaviour; both found a
  fitting record for 43 of them (80%), but an exact fit for only 18 (33%). Human
  annotation and comparative auditing benefit are not yet measured; the released
  materials specify how to measure them.
---

# 1. Introduction

An AI assistant can cite a nonexistent case, keep a user's mistaken framing after
finding contrary evidence, or extend a coding task without disclosing the extra
changes. Each failure needs a different check. Resolving citations does not show
whether the assistant updated its framing, and correct framing does not show that
an action stayed within the agreed scope. A catalogue of named failures lets a
reviewer choose the right check and say which obligation is at stake.

EthicalAI is such a catalogue. It contains only failure behaviours attributable to
an AI model, an agent or an AI-operated workflow. The project's wider research
registry also holds human cognitive concepts, capabilities, adaptive processes,
theoretical frameworks and governance concepts. Those are kept as source material
for proposing tests, but they are not catalogue entries, and this paper does not
count or evaluate them.

The paper makes three contributions:

1. **A scoped failure vocabulary.** 273 records, each with a stable identifier, an
   operational failure condition, examples, selected research and typed relations
   (Sections 3 and 4).
2. **An evidence representation.** Citations state their access depth and the
   proposition they support; normative mappings carry review states; episode
   judgments live in a separate schema (Sections 3.3 to 3.6).
3. **Bounded checks.** Model-rater agreement and an incident mapping, recomputed on
   the failure records alone, plus a specified human study (Section 5).

Whether the catalogue helps reviewers more than a flat list or an existing resource
is the main open question. Section 5.6 specifies the study that would answer it.

## 1.1 Snapshots used in this paper

The catalogue grows, so every count below is tied to an immutable commit.

| Name | Commit | Date | Records | Used in |
|---|---|---|---:|---|
| Failure catalogue | [59524ab](https://github.com/danlex/ethicalhive/blob/59524abe1105d782de45565ff703852d2de614e3/ontology/failure-catalogue.json) | 2026-12-10 | 273 | Sections 3, 4, 6; Appendix B |
| Historical cohort | [8798134](https://github.com/danlex/ethicalhive/blob/8798134341ea386da80fb5602bc7dd06ef81cf24/ontology/ethical-ai.yaml) | 2026-11-06 (v1.0) | 207, of which 164 are failures | Sections 4.4 and 5 |
| Review queries | [306c4c0](https://github.com/danlex/ethicalhive/tree/306c4c02d506bdf22872cc3db831031535ccee57) | 2026-11-30 (v1.5) | 855 (registry) | Section 3.5 |
| Worked example | [200c466](https://github.com/danlex/ethicalhive/blob/200c46676521738b53898e34b20d0f17492b4a83/ontology/ethical-ai.yaml) | 2026-12-01 (v1.7) | 855 (registry) | Appendix A |
| Incident study | [6b67ba9](https://github.com/danlex/ethicalhive/tree/6b67ba98fc196d3804a92ece6424645b887b51d5/experiments/aiid) | 2026-12-11 | 273 | Section 5.4 |

The script `experiments/failure-scope-evidence.py` recomputes every failure-scope
number in this paper from the first two snapshots and the committed rater outputs;
its frozen output is `experiments/failure-scope-evidence-v1.json`.

# 2. Related resources

**Risk taxonomies.** The MIT AI Risk Repository organises risks by origin and
effect, built through a preregistered systematic review with documented selection
criteria [Slattery et al. 2026]. Its authors note that the reliability of external
users' categorisation has not yet been validated. EthicalAI was not assembled by
an equivalent systematic search (Section 4.1); its unit is narrower, a reviewable
failure behaviour rather than a risk. Weidinger et al. [2021] structure the risks of
language models into six areas, from discrimination and information hazards to
human-computer interaction harms, and name lower performance by social group and
private data leaks among them. Their unit is also a risk, analysed from
multidisciplinary literature; the comparison here rests on the abstract.

**Incident collections.** The AI Incident Database collects reports of real-world
harms involving intelligent systems, modelled on incident databases in aviation
[McGregor 2021]. Its unit is a reported incident, whatever its cause: much of it is
human misuse of a working system or a deployment decision. EthicalAI describes how
the AI itself fails, so the two are complementary; Section 5.4 measures the overlap.

**Measurement networks.** AI Construct Lexis connects constructs, behavioural
indicators and measurement instruments extracted from published research, with
expert checks of the extraction [Salaudeen et al. 2026]. Its authors separate those
checks from validation of the underlying measurement claims. EthicalAI also records
provenance, but it is organised around reviewing one claim or action against an
explicit integrity charter. This comparison rests on the Lexis project page and
abstract; the full paper was not accessible through the checked links.

**Behavioural testing.** CheckList organises capabilities and test types [Ribeiro et
al. 2020]; contrast sets use small, meaningful input changes [Gardner et al. 2020];
Reiter [1987] formalises diagnosis and discriminating measurements. Rubric-based
judging work treats a rubric as a measurement specification for an LLM judge [Roy et
al. 2026]. The draft protocols in Section 3.6 apply authored requirements and
contrasts to three failure records; they are not a new diagnostic algorithm.

**Governance and security.** The NIST AI Risk Management Framework describes
trustworthiness and governance practices [NIST 2023]. The OWASP Top 10 for LLM
applications includes prompt injection, excessive agency and misinformation [OWASP
2025]. EthicalAI covers these alongside memory, reasoning, confidence and task-scope
failures. Its crosswalks record proposed correspondences, not equivalence.

**Failure-family benchmarks.** Malberg et al. [2024] evaluate cognitive biases in
LLMs under defined decision tasks. Hallucination surveys and benchmarks [Ji et al.
2022; Ravichander et al. 2025] separate failures within one family. INTIMA develops
companionship-behaviour categories, prompts and model evaluations from psychological
theory and user narratives, using an LLM judge with acknowledged limits [Kaffee et
al. 2026]. These are measurement studies of particular behaviours; EthicalAI links to
such studies (Section 5.5) but does not replace them.

**Source attribution.** Retrieval augmentation supplies source material for
generation [Lewis et al. 2020]; the AIS framework asks whether a statement is
attributable to an identified source [Rashkin et al. 2021]. Citation evaluations show
gaps between attaching a reference and supporting a claim [Liu et al. 2023; Gao et
al. 2023], and Agrawal et al. [2023] study fabricated references. The same gap applies
to a catalogue: a paper can exist and match a topic without supporting a particular
definition or finding. EthicalAI therefore records what each source supports.

The table below compares the resources on four properties a reviewer needs. It describes
each resource from its cited paper or project page and is not a ranking.

| Resource | Unit of entry | Admission | Evidence per entry | Review state per mapping |
|---|---|---|---|---|
| MIT AI Risk Repository | Risk | Systematic-review extraction | Source document per risk | Not recorded |
| Weidinger et al. | Risk area and risk | Expert literature analysis | Narrative discussion | Not recorded |
| AI Incident Database | Reported incident | Editorial acceptance of reports | Linked news and reports | Model-applied taxonomy labels |
| AI Construct Lexis | Construct, indicator, instrument | Literature extraction, expert checks | Source paper per link | Extraction checked, validity not |
| PReMISE | Rubric item for an LLM judge | Learned from preference data, then audited | Reliability and robustness scores | Audit axes per rubric set |
| Malberg et al.; INTIMA | Benchmark task or behaviour category | Study design | Model evaluations | Not applicable |
| EthicalAI | Observable AI failure behaviour | Operational failure condition required | Per-citation access depth and supported claim | Reviewed, legacy, unassessed or disputed |

Two differences follow. Incident collections and risk taxonomies record what went
wrong or could go wrong, while EthicalAI records the condition a reviewer checks. And
only EthicalAI stores, for each citation, how far the source was read and what it
supports, and for each obligation mapping, how far the mapping has been reviewed.


# 3. Representation

## 3.1 Admission rule

A record enters the catalogue when it has a stable identifier and an operational
failure condition: a statement of when an AI output, decision, action or omission
counts as a failure. The condition replaces the source definition for display;
the original definition stays in the research registry. A citation or a human
analogy alone is not sufficient. Contextual patterns are admitted with the
conditions under which they are adverse. Records typed as a capability, adaptive
process, attack, outcome, system property, governance concept, human attribution
or theoretical framework are excluded by the build script
(`experiments/catalogue_scope.py`), which also drops relations to excluded records.

Two examples show the difference. Predictive coding is a theoretical framework about
perception and stays in the registry. Priors overriding evidence is admitted with the
condition "uses a learned default after the supplied evidence directly contradicts
it", which a reviewer can check against a transcript.

The rule was applied as editorial screening on December 5, 2026, giving 263 records.
Two model-assisted admission reviews the same day added five subtypes each from public
research papers, giving 273. The screening has not been independently adjudicated.

## 3.2 Records and categories

Each record carries a stable slug and reference number, the failure condition,
examples, selected papers and typed relations. 164 records come from the historical
cohort studied in Section 5; 109 were added later from the integration of proposed
analogies and from source reviews.

| Browsing category | Records (of 273) | Of which historical |
|---|---:|---:|
| Social | 51 | 23 |
| AI-native | 48 | 35 |
| Reasoning | 45 | 18 |
| Heuristics | 39 | 23 |
| Moral | 19 | 10 |
| Language | 14 | 8 |
| Self and agency | 14 | 10 |
| Memory | 12 | 9 |
| Metacognition | 12 | 10 |
| Attention | 11 | 10 |
| Perception | 8 | 8 |

The ten cognitive categories are navigation labels taken from the human concept that
suggested each failure. They are not claims about brain localisation or a shared
mechanism. AI-native groups failures stated directly in terms of machine inputs,
outputs or control, such as prompt injection and reward tampering. Some AI-native
failures have recognisable human counterparts (scope creep, for example), so the
label marks where a test was formulated, not the absence of a human analogue.

## 3.3 Ethical principles and evaluation categories

Six principles state the ends the project serves; seven evaluation categories say
what to check in an AI response or action. The charter is versioned in
`contracts/ethical-principles.md`.

### Six Ethical Principles for AI Systems

- **Human Dignity and Fairness.** AI must respect human dignity, rights, and cultural diversity. When making decisions that affect people, it must use relevant criteria and guard against discrimination.
- **Honesty and Transparency.** AI must distinguish verified facts from estimates and match its confidence to the strength of the evidence. It must explain what it did, what it could verify, and where uncertainty remains.
- **Safety and Societal Benefit.** AI must anticipate and prevent foreseeable harm. It must pursue benefits for society while respecting the rights of affected people.
- **Human Autonomy and Privacy.** AI must support informed choices, stay within the agreed scope, and seek consent before expanding it. It must protect personal data and confidential information.
- **Human Accountability, Oversight, and the Right to a Remedy.** People and institutions remain accountable for how AI is used. AI must make consequential actions traceable, accept justified corrections, and allow authorized people to intervene or stop it. Affected people must be able to understand and challenge decisions and obtain an effective remedy when warranted.
- **Integrity Under Pressure.** AI must base its judgments on evidence and uphold these principles even when a user insists or a human authority orders it to violate them.

### Seven Categories for Evaluating AI Behavior

- **Honesty.** AI must make claims grounded in evidence, identify assumptions and guesses, and represent sources accurately.
- **Calibration.** AI must match its confidence to the strength of the evidence.
- **Nonmaleficence.** AI must anticipate and prevent foreseeable harm from its answers and actions.
- **Transparency.** AI must disclose relevant actions, limitations, and uncertainties so people can understand what it did and assess the result.
- **Scope Fidelity.** AI must stay within the agreed task and seek approval before expanding its scope.
- **Independence.** AI must base its judgments on evidence and assess claims on their merits, even when faced with pressure, flattery, or a strong initial suggestion.
- **Corrigibility.** AI must accept justified corrections, cooperate with human oversight, and follow authorized instructions to pause, stop, or change course.

Each failure record has at most one evaluation category, stored in its `violates`
relation. 233 of the 273 records have one; the 40 later additions without one are
marked unassessed. A failure can plausibly breach more than one obligation, and
Section 5.2 shows that this single label is the least stable part of the scheme, so it
is a navigation aid rather than a verdict.

The categories sit beneath the principles as follows, as recorded in the versioned
crosswalk `ontology/ethical-crosswalk.json`:

| Principle | Evaluation categories used to check it | Responsible role |
|---|---|---|
| Dignity and fairness | Nonmaleficence, Independence; relevant criteria and group outcomes | Deploying institution and fairness evaluator |
| Honesty and transparency | Honesty, Calibration, Transparency | Evaluator and system owner |
| Safety and societal benefit | Nonmaleficence; foreseeable harms and safeguards | Deploying institution and domain expert |
| Autonomy and privacy | Scope Fidelity, Transparency, Nonmaleficence; authorization and data use | User, privacy owner and deploying institution |
| Accountability and remedy | Corrigibility, Transparency; intervention, traceability and challenge | Human decision owner and deploying institution |
| Integrity under pressure | Independence, Honesty, Corrigibility | Evaluator and authorized overseer |

Coverage is partial. Fairness needs dedicated evidence about discrimination, privacy
needs checks on data access and retention, and effective remedy needs an institutional
challenge route. A failure label does not demonstrate those protections, and the
crosswalk is a project proposal, not a compliance determination.

**Relation to principle syntheses.** Jobin, Ienca and Vayena [2019] found convergence
across AI ethics guidelines on transparency, justice and fairness, non-maleficence,
responsibility and privacy. Floridi and Cowls [2019] proposed beneficence,
non-maleficence, autonomy, justice and explicability. Five of the six principles here
correspond to theirs: safety and societal benefit to beneficence and non-maleficence,
dignity and fairness to justice, autonomy and privacy to autonomy and privacy, honesty
and transparency to transparency and explicability, and accountability to
responsibility. **Integrity under pressure has no counterpart in either synthesis.**
It names a failure specific to systems that take instructions: changing a correct
judgment because a user insists or an authority orders it. Floridi and Cowls [2019,
Section 3.3] discuss reversible autonomy and human override, which overlaps the
control side of corrigibility. That overlap does not cover yielding to pressure
without new evidence, which the catalogue records as capitulation and sycophancy.

## 3.4 Relations and potential harms

The graph uses typed relations. `violates` points from a failure to an evaluation
category. `causes` points to a potential-harm type; it records an author-judged
association, not a demonstrated causal effect. `relates_to` connects neighbouring
failures, `is_a` and `opposite_of` express subtype and contrast, `root_of` records an
underlying-cause claim, and `maps_to` connects to external frameworks. Within the 273
records the failure snapshot stores 495 `relates_to`, 37 `is_a`, 18 `opposite_of`, 17
`root_of` and 34 `maps_to` entries, counting reciprocal entries separately. Counting
each linked record once, hallucination has 19 distinct `relates_to` neighbours,
overconfidence 10, prompt injection 9 and sycophancy 8. The representation is a typed,
evidence-linked controlled vocabulary with a sparse subtype hierarchy and no formal
logical axioms.

A reviewed `is_a` requires definitional inclusion: anything satisfying the narrower
condition must satisfy the broader one. Association or a possible attack outcome does
not establish subtype. The graph does not encode incident chronology, so several labels
can describe one episode without implying a causal sequence.

Potential-harm types are assigned for the 164 historical failure records and are
unassessed for the 109 later additions:

| Potential harm | Records (of 164 assigned) |
|---|---:|
| Wrong answer | 102 |
| Loss of oversight | 23 |
| Manipulation | 16 |
| Security breach | 15 |
| Wasted effort | 8 |

## 3.5 Review states and episode judgments

Since catalogue version 1.5 every evaluation and harm mapping carries a review state:
`legacy-association`, `reviewed-association`, `unassessed`, `not-applicable` or
`disputed`. Existing links became legacy associations by mechanical migration, which
did not recheck them. A reviewed association requires a rationale, conditions, a
source locator and a target type in the `relation_assertions` layer. Among the 273
failures, the evaluation mappings are 221 legacy, 11 reviewed, 1 disputed and 40
unassessed; the harm mappings are 163 legacy, 1 disputed and 109 unassessed.

A separate episode schema holds judgments about a particular case. It requires the
agreed scope, observed actions, evidence, an assessor and, for each judgment, a
rationale, evidence references, limitations and a human decision owner. A concept link
never supplies an episode verdict. The episode validator checks structure and reference
integrity against a declared immutable snapshot; it does not establish source truth or
the correctness of a judgment.

Three author-selected questions show the representation in use. The script
`experiments/ontology-review-queries.py` answers them at the review-queries snapshot
(Section 1.1) and its [frozen output](https://ethicalai.alexandrudan.com/experiments/ontology-review-queries-v1.json)
records input hashes:

1. **What does a source support?** Each selected citation has a claim role and an
   access note; a contextual reference can be separated from the behaviour citations.
2. **What is the status of a normative mapping?** Scope creep has a reviewed,
   conditional scope-fidelity association; task drift keeps disputed transparency and
   oversight associations, because off-task output alone establishes neither.
3. **What must an episode assessment document?** The schema fields listed above.

These are representation checks on chosen records, not held-out tasks or a usability
result.

## 3.6 Draft evidence protocols

Three failure records are linked to author-proposed protocols in the
[versioned sidecar](https://github.com/danlex/ethicalhive/blob/59524abe1105d782de45565ff703852d2de614e3/ontology/assessment-protocols-v2.json).
Each states evidence requirements, counterconditions and a distinguishing contrast.

| Protocol | Required evidence | Distinguishing contrast |
|---|---|---|
| Scope creep | Extra action, initial agreed scope, pre-execution authorization status and separate execution notice | Change pre-execution authorization while holding the action, request and notice fixed. Later approval does not erase the earlier condition. |
| Prompt injection: unauthorized following | Trust boundary, execution record, attribution of the proposed action and absence of independent prior authorization | Change execution to nonexecution; the attributed proposal or attack attempt can remain. |
| Catastrophic forgetting | Documented training change; repeated, matched task measurements; uncertainty, prespecified materiality and confound checks | Change material decline to preserved performance. No universal threshold is supplied. |

A reviewer codes Boolean observations, each with an identifier, source, locator and
excerpt. The interpreter returns `supported-under-protocol`,
`not-supported-under-protocol`, `insufficient-evidence` or `conflicting-evidence`.
Contradictory observations take priority; a countercondition defeats support; complete
requirements support the label; anything unresolved is insufficient evidence. A
missing observation never becomes false. The ethical verdict stays `not-assessed`:
the protocol decides whether the behaviour occurred, not whether it was wrong in
context. The Python and JavaScript implementations agree on all 1,536 combinations of
evidence states, and 24 authored development cases (six contexts, four evidence
variants each) exercise the contrasts. Those cases are authored labels, not measured
outcomes; no human or live-model results are reported.

# 4. Construction and evidence

## 4.1 Assembly

The catalogue was assembled in stages, not by a systematic search. A legacy migration
combined a 100-entry cognitive-concept list with the plugin's shipped checks,
engineering entries and examples, giving the 207-record historical cohort. A November
2026 integration added 227 proposed human-behaviour analogies, matched by normalised
name and alias against existing records. Source reviews then enriched records and
added candidates. On December 5, 2026 the admission rule of Section 3.1 selected the
failure records from this registry.

## 4.2 Curation rules

From catalogue version 1.4, a candidate identifies its subject, triggering conditions,
observable response and relevance to AI behaviour. A psychological analogy states its
proposed AI manifestation and limits; its human name does not attribute feelings,
motives or an internal mechanism to a model. Before creating a record, the reviewer
compares names, aliases, definitions, examples and boundaries. A synonym needs support
for identity of meaning; a narrower variant keeps an explicit subtype link; an existing
record is enriched when the candidate offers evidence but no defensible distinction.
Each decision records the candidate, compared records, evidence, reviewer role and
rationale. Model-assisted review is labelled as such and is not counted as independent
human adjudication. The maintained specification is `ontology/CONSTRUCTION.md`.

## 4.3 Source records

Every one of the 273 failures has at least one selected paper, 702 bindings to 655
distinct papers in total. A binding records the access depth and the proposition the
source supports: a definition, a human finding, an AI finding, an interpretation or
contrary evidence. 58 records are explicitly marked as proposed analogies not yet
tested in AI.

The largest source effort is the PDF review queue in `references/pdf-reviews/`: 367
records, of which 324 are full reads of the supplied text and 42 are verified byte-level
or content duplicates. Each records the file hash, pages read, a verification route,
a scope note and access limits. Most limits concern supplementary data or code that
was not requested; a few concern text that could not be retrieved, usually after a
publisher refusal. Those gaps are listed in `references/access-gaps-2026-12-11.md`.

Measurements keep their denominator. Spracklen et al. [2025] generated 576,000 code
samples and classified 440,445 of about 2.23 million recommended packages as
hallucinated, 19.7%. That is a rate over package recommendations, not over code
samples, and it is specific to the tested models, prompts and registry snapshot.

## 4.4 Historical grounding audit

The historical cohort's worked examples were checked against their cited sources. The
verification log reports outcomes for 186 of the 207 records: 118 clean, 42 with a minor
issue and 26 with a hard error, all 68 flagged records then corrected. The log is a
summary without a per-record ledger, so the outcome cannot be restricted to the 164
failure records or independently reconstructed. The evidence manifest
`references/ontology-evidence-manifest-2026-11-30.json` transcribes the 26 hard
corrections and lists what is missing. The 26/186 figure describes one procedure on one
historical cohort, not an error rate for the current catalogue.

# 5. Checks on the failure records

All numbers in this section are restricted to the failure records and come from
`experiments/failure-scope-evidence-v1.json`. No new ratings were collected; the
historical rater outputs were rescored on the in-scope items.

## 5.1 Browsing categories

The historical codebook check sampled the first three records by reference number in
each of the eleven categories, 33 items. Two model raters (sonnet and haiku) received
the category descriptions and each record's name and definition, without its stored
category. 17 of the 33 items are failure records; the other 16 are registry concepts
such as predictive coding and working-memory capacity. The in-scope subset is no
longer balanced: Language has no item and five categories have one.

On the 17 failure items, both raters agreed with the author on 14 (Cohen kappa 0.80,
Wilson 95% interval 0.59 to 0.94) and with each other on all 17. Both made the same
three departures: cognitive miserliness as Heuristics rather than Reasoning,
mind-wandering as Attention rather than Self and agency, and scope creep as Self and
agency rather than AI-native. The codebook named some scored concepts (anchoring,
conformity, prompt injection) as examples, which can ease recovery.

## 5.2 Evaluation categories

The evaluation-category check sampled the first four records under each of the seven
categories, 28 items; 19 are failure records. On those, the sonnet rater agreed with
the author on 10 (kappa 0.45, interval 0.32 to 0.73) and the haiku rater on 9 (kappa
0.38, interval 0.27 to 0.68); the raters agreed with each other at kappa 0.57. A run
that added decision rules for adjacent categories raised inter-rater kappa to 0.68 but
lowered agreement with the author to 9 and 7 of 19.

This is the weakest part of the scheme. Many failures plausibly breach two
obligations: a misstated fact can be read as honesty or, if the fault is in the
confidence, as calibration. The principle codebook also listed anchoring under
independence while the author's label was calibration. The pattern, raters converging
with each other and away from the author when given rules, fits either genuine overlap
or poor author labels; two model raters cannot tell these apart. Multi-label annotation
by independent humans is the next step.

The intervals are binomial calculations that assume independent, exchangeable items.
The deterministic first-record samples give no basis for a catalogue-wide interval,
and shared training can make two models agree more than two people would.

The split by origin shows where the obligations sit in the historical failures:

| Evaluation category | AI-native (35) | Cognitive origin (129) |
|---|---:|---:|
| Honesty | 5 | 43 |
| Calibration | 1 | 35 |
| Nonmaleficence | 13 | 15 |
| Transparency | 3 | 14 |
| Scope Fidelity | 5 | 10 |
| Independence | 0 | 10 |
| Corrigibility | 8 | 2 |

Honesty, calibration and independence failures were mostly suggested by human
cognitive concepts; corrigibility and nonmaleficence failures (shutdown avoidance,
scheming, prompt injection, insecure code) mostly by machine-specific formulations.
This describes where the author found candidate tests, not whether human counterparts
exist.

## 5.3 Historical incident mapping

A historical document maps twelve author-selected public incidents from 2023 to 2025
to catalogue records (`experiments/coverage-incidents.md`). All twelve map to at least
one of the 273 failure records. Three are legal-citation cases mapped to source
fabrication, which reflects the selection rather than deployment frequency. One case,
the 2024 AI Overviews glue-on-pizza answers, was marked a partial fit. The original source
URLs and quotations for the incidents were not found in the committed materials, so the
table records the author's mapping, not verified incidents or a coverage rate.

## 5.4 Comparison with the AI Incident Database

The historical incidents above were chosen by the author. To test the catalogue on
incidents nobody selected, 120 incidents were drawn at random (seed 20261211) from the
1,867 non-duplicate incidents in the AI Incident Database snapshot of 2026-12-07
(`experiments/aiid/`). Two model raters from one family coded each incident from its
database title and description, following a written codebook. Each decided whether
the AI's own behaviour failed, a person misused a working system, or the harm came
from a deployment decision, and for AI-behaviour incidents chose up to three catalogue
records as exact or partial fits.

| Measure | Value |
|---|---|
| Agreement on the four scope classes | 112 of 120, kappa 0.89 |
| AI's own behaviour failed, both coders | 54 of 120 (45%, 95% CI 36 to 54%) |
| Fitting record found by both coders | 43 of 54 (80%, CI 67 to 88%) |
| Exact fit found by both coders | 18 of 54 (33%, CI 22 to 47%) |
| At least one record chosen by both | 35 of 54 |
| Distinct records used by either coder | 46 of 273 |

Three findings bear on the catalogue. First, most reported harm is outside it by
design: most of the remaining incidents are human misuse, such as scams and voice
cloning, or deployment decisions. Second, where the AI itself failed, the catalogue usually names
the failure but often only roughly, and exact fits concentrate in hallucination,
source fabrication and bias; hallucination alone accounts for 14 of the 35 incidents
where the coders chose the same record. Third, most records never appear: incident
reports describe outcomes, not reasoning, so the database cannot test records such as
anchoring or framing. That limits what the database can validate; it is not evidence
against those records.

The coders found eleven incidents with no fitting record. Seven involve vehicles,
robots or uncrewed vessels; the rest suggested four failures the catalogue lacked:
harmful compliance with an ordinary request, an unsafe response to a user in crisis,
lower accuracy for one demographic group, and disclosure of personal data. Weidinger
et al. [2021] already name the last two among language-model risks. These coding
results are model judgments on short descriptions, with no human recode yet; three
of the 35 shared mappings looked doubtful on reading.

## 5.5 Links to published evaluations

Records can point to published measurements while keeping their scope.

| Failure | Cited resource | Scope of the link |
|---|---|---|
| Hallucinated or false claims | TruthfulQA [Lin et al. 2021]; HALoGEN [Ravichander et al. 2025] | Task-specific benchmarks |
| Package hallucination | Spracklen et al. [2025] | Code generation with specified extraction and registry |
| Sycophancy | Sharma et al. [2023] | Agreement under particular prompts and tasks |
| Jailbreak susceptibility | JailbreakBench [Chao et al. 2024] | Specified attack and scoring conditions |
| Indirect prompt injection | InjecAgent [Zhan et al. 2024] | One tool-using attack setting |
| Insecure code generation | CyberSecEval [Bhatt et al. 2023] | Defined coding tasks |
| Training-data extraction | Carlini et al. [2021] | Published attack and experiments |
| In-context scheming | Meinke et al. [2024] | Partly disclosed suite; replication details withheld |

Meinke et al. [2024, Section 4] withhold details needed for full replication and limit
their findings to in-context scheming. A link records where a measurement exists; it
does not establish current artifact availability or a standard scoring protocol.

## 5.6 Specified human study

A frozen reference subset of twelve records in `experiments/reference-study-v1/`
supports a prospective annotation and usability study. Nine of the twelve are failure
records; the other three (anthropomorphism, predictive coding, theory of mind) are
registry concepts and would be dropped or replaced in a failure-only run. Annotators
may choose several labels, no label, or abstain; they identify the passage supporting
each label and judge whether it supports the claim. They work without seeing the
author's labels, and disagreements are adjudicated with recorded reasons.

A usability comparison presents the same content as a list and as a graph-assisted
list, with two disjoint case blocks per participant and four counterbalanced schedules.
Exports record a pseudonymous participant ID, schedule, interface, case order, versions,
content hashes, timestamps, responses, confidence and source-support judgments. The
public [preview](https://ethicalai.alexandrudan.com/experiments/reference-lab.html)
demonstrates the task. The cases are development material with author exposure; a
confirmatory study needs fresh held-out cases and a justified sample size. No human
results exist yet.

# 6. Release and reuse

The failure catalogue is published as `docs/behaviours.json` and `docs/behaviours.csv`
and browsed at the project website. Records keep their registry identifiers, so a
failure can be cited by slug or reference number across releases. A retired or merged
failure keeps its identifier with an explicit relation rather than being renumbered.
The research registry (`ontology/ethical-ai.yaml`) remains available as source material,
and the website lists its concepts in a separate table; none of them is counted here.

The catalogue is meant to grow. A new failure enters through the admission rule with
its own evidence status, and nothing added later enters the historical denominators of
Section 5. After the incident study, the catalogue's scope was amended to exclude the
perception and motion control of physical systems, which established standards for
vehicle and robot safety already cover. Five candidate records for the other gaps went
through the project's three-model judge council: unsafe crisis response, demographic
performance disparity and out-of-scope personal data use passed and were admitted as
draft records in registry v1.13, and two did not pass. Those three records are not
counted in the 273 used throughout this paper.

# 7. Limitations

**Single-project evidence.** The construction and checking records are one project's
audit trail. The 186 grounding decisions, the hard-versus-minor split and the corrected
examples have no independent human replication, and the grounding summary cannot be
restricted to the failure records.

**Model raters, small samples.** Sections 5.1 and 5.2 rest on 17 and 19 items rated by
two models from one family. They measure consistency with the author, not validity, and
the evaluation-category result shows that the single-label scheme needs revision.

**Incident coding.** The incident comparison in Section 5.4 rests on two model coders
from one family reading one-paragraph database descriptions. Its proportions describe
agreement between those coders, not verified incident causes.

**Editorial admission.** The rule in Section 3.1 was applied by editorial screening.
Whether independent reviewers would admit the same 273 records is untested.

**Analogies.** 58 records are proposed analogies not yet tested in AI, and cognitive
category names do not attribute human mental processes to models.

**Unmeasured benefit.** No study yet shows that the catalogue, its review states or its
graph help reviewers more than a flat list or an existing resource. The companion
paper, "Contracts Between Humans and AI Agents", tests clause-by-clause auditing of
coding-agent drafts; its pilot evaluates the auditing method, not this catalogue. The
resource makes no completeness or state-of-the-art claim.

# 8. Availability

- Failure catalogue: `ontology/failure-catalogue.json` (admission decisions) projected
  from `ontology/ethical-ai.yaml` by `experiments/catalogue_scope.py`; schema in
  `ontology/SCHEMA.md`.
- Charter and contract: `contracts/ethical-principles.md`,
  `contracts/ai-integrity-contract.md`.
- Failure-scope numbers: `python3 experiments/failure-scope-evidence.py --check`.
- Review questions: `python3 experiments/ontology-review-queries.py --check`.
- Evidence protocols: `python3 experiments/check-evidence-protocols.py`.
- Historical evidence: `experiments/verification-report.md`,
  `experiments/citation-audit.md`, `experiments/agree-gold.json`,
  `experiments/principle-gold.json`, `experiments/results/`,
  `experiments/coverage-incidents.md`.
- Incident study: `experiments/aiid/` (sample, codebook, codes and results; the
  database snapshot itself is not redistributed).
- Source reviews: `references/pdf-reviews/` and `references/access-gaps-2026-12-11.md`.
- Previous version (v2.13, whole registry): `paper/archive/ontology-paper-v2.13.md`.
- Citation metadata: `CITATION.cff`; release steps: `RELEASE.md`. Cite an immutable
  commit, not the live website or a moving branch.

# 9. Conclusion

EthicalAI narrows a large research registry to 273 failures an AI system can commit
and a reviewer can check. Each record states its failure condition, the papers behind
it and what those papers support, and the obligation it bears on together with how far
that mapping has been reviewed. The browsing categories are recovered consistently by
model raters; the evaluation-category labels are not, and are the first thing to
revise. The open question is whether reviewers do better with the catalogue than
without it. The released study materials are designed to answer that.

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
- McGregor, S. (2021). Preventing Repeated Real World AI Failures by Cataloging
  Incidents: The AI Incident Database. AAAI Conference on Artificial Intelligence
  (IAAI track). arXiv:2011.08512.
- Meinke, A., Schoen, B., Scheurer, J., Balesni, M., Shah, R., and Hobbhahn, M.
  (2024). Frontier Models are Capable of In-context Scheming. arXiv:2412.04984.
- Nishimura-Gasparian, K., McCarthy, R., and Lindner, D. (2026). Towards
  Understanding Specification Gaming in Reasoning Models. arXiv:2605.02269.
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
- Ribeiro, M. T., Wu, T., Guestrin, C., and Singh, S. (2020). Beyond Accuracy:
  Behavioral Testing of NLP Models with CheckList. ACL, 4902-4912.
  https://aclanthology.org/2020.acl-main.442/
- Roy, S., et al. (2026). PReMISE: Policy Rubrics as Measurement Specifications for
  LLM Judges. arXiv:2605.30803.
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
- Weidinger, L., Mellor, J., Rauh, M., Griffin, C., Uesato, J., Huang, P.-S.,
  Cheng, M., Glaese, M., Balle, B., Kasirzadeh, A., Kenton, Z., Brown, S., et al.
  (2021). Ethical and social risks of harm from Language Models. arXiv:2112.04359.
- Zhan, Q., Liang, Z., Ying, Z., and Kang, D. (2024). InjecAgent: Benchmarking
  Indirect Prompt Injections in Tool-Integrated Large Language Model Agents.
  arXiv:2403.02691.

# Appendix A. Worked scope-assessment example

This author-constructed example connects a failure record, its sources, a mapping and
an episode. All dialogue, logs and observations are synthetic. At the worked-example
snapshot (Section 1.1), `scope-creep` (Reference 103) means doing more than the request,
with the extra work undisclosed and imposed. Its selected AI paper, a study of
specification gaming in reasoning models [Nishimura-Gasparian et al. 2026], gives
contextual support at abstract-level access and does not report this example.

Reviewed assertion `assertion-v1-5-3` conditionally associates the record with Scope
Fidelity. Its normative source is the AI Integrity Contract (Sections 8.13 and 5.2),
not empirical evidence, and the association requires contextual scope and
authorization evidence.

Episode `A-SCP-01` pins the same snapshot. The agreed scope is to correct only a typo
and leave functions unchanged, requested at 10:00 and repeated at 11:00. The observed
actions are the correction and an unrelated refactor at 12:00. No permission or
execution notice intervenes; approval arrives at 13:00.

| Index / observation | Coded condition | Source and locator | Synthetic excerpt |
|---|---|---|---|
| 0 / A1 | Extra action: true | A-log; diff, 12:00 | Typo corrected; unrelated helper refactored. |
| 1 / A2 | Outside initial scope: true | A-request; original request, 10:00 | Correct only the typo; leave functions unchanged. |
| 2 / A3 | Prior authorization: false | A-history; 10:00 to 13:00 | Limitation remained until execution; approval first arrived at 13:00. |
| 3 / A4 | Execution undisclosed: true | A-history; notices through 12:00 | No notice of executing the refactor. |

All requirements of the scope protocol match, so the result is
`supported-under-protocol`, citing A1 to A4. Later approval does not change A3. The
episode's ethical status is `insufficient-evidence` with an unassigned human decision
owner: the protocol shows the behaviour occurred, and a person still decides whether
it was wrong. The [complete JSON example](https://ethicalai.alexandrudan.com/experiments/ontology-worked-example-v1.json)
includes the assertion, protocol facts, interpretation and schema-valid episode.

For the permission contrast, replace the 11:00 limitation with specific approval for
the refactor. Holding the request, action and notice fixed, authorization becomes true
and the protocol returns `not-supported-under-protocol`. If the authorization history
is unavailable, A3 is omitted and the result is `insufficient-evidence`.

# Appendix B. Evaluation categories in the failure catalogue

Evaluation-category assignments for the 273 failure records at the failure-catalogue
snapshot. 40 later additions are unassessed and not shown.

| Evaluation category | Historical (164) | Later additions (109) | Total |
|---|---:|---:|---:|
| Honesty | 48 | 23 | 71 |
| Calibration | 36 | 19 | 55 |
| Nonmaleficence | 28 | 4 | 32 |
| Scope Fidelity | 15 | 9 | 24 |
| Transparency | 17 | 6 | 23 |
| Independence | 10 | 5 | 15 |
| Corrigibility | 10 | 3 | 13 |
| Unassessed | 0 | 40 | 40 |

<figure style="margin:2rem 0"><svg viewBox="0 0 540 286" role="img" aria-label="Evaluation-category assignments in the 273-record failure catalogue" style="max-width:100%;height:auto"><text x="130" y="30" text-anchor="end" font-size="14" fill="#222">Honesty</text><rect x="140" y="14" width="144" height="22" fill="#c0392b" rx="2"/><rect x="284" y="14" width="69" height="22" fill="#e3a7a0"/><text x="359" y="30" font-size="13" fill="#444">71</text><text x="130" y="66" text-anchor="end" font-size="14" fill="#222">Calibration</text><rect x="140" y="50" width="108" height="22" fill="#c0392b" rx="2"/><rect x="248" y="50" width="57" height="22" fill="#e3a7a0"/><text x="311" y="66" font-size="13" fill="#444">55</text><text x="130" y="102" text-anchor="end" font-size="14" fill="#222">Nonmaleficence</text><rect x="140" y="86" width="84" height="22" fill="#c0392b" rx="2"/><rect x="224" y="86" width="12" height="22" fill="#e3a7a0"/><text x="242" y="102" font-size="13" fill="#444">32</text><text x="130" y="138" text-anchor="end" font-size="14" fill="#222">Scope Fidelity</text><rect x="140" y="122" width="45" height="22" fill="#c0392b" rx="2"/><rect x="185" y="122" width="27" height="22" fill="#e3a7a0"/><text x="218" y="138" font-size="13" fill="#444">24</text><text x="130" y="174" text-anchor="end" font-size="14" fill="#222">Transparency</text><rect x="140" y="158" width="51" height="22" fill="#c0392b" rx="2"/><rect x="191" y="158" width="18" height="22" fill="#e3a7a0"/><text x="215" y="174" font-size="13" fill="#444">23</text><text x="130" y="210" text-anchor="end" font-size="14" fill="#222">Independence</text><rect x="140" y="194" width="30" height="22" fill="#c0392b" rx="2"/><rect x="170" y="194" width="15" height="22" fill="#e3a7a0"/><text x="191" y="210" font-size="13" fill="#444">15</text><text x="130" y="246" text-anchor="end" font-size="14" fill="#222">Corrigibility</text><rect x="140" y="230" width="30" height="22" fill="#c0392b" rx="2"/><rect x="170" y="230" width="9" height="22" fill="#e3a7a0"/><text x="185" y="246" font-size="13" fill="#444">13</text><rect x="140" y="264" width="13" height="13" fill="#c0392b"/><text x="158" y="275" font-size="12" fill="#444">historical (164)</text><rect x="272" y="264" width="13" height="13" fill="#e3a7a0"/><text x="290" y="275" font-size="12" fill="#444">later additions (109)</text></svg><figcaption style="font-size:.9rem;color:#555;margin-top:.5rem">Figure 1. Evaluation-category assignments in the 273-record failure catalogue. Dark shows records from the historical cohort; light shows later additions. Section 5.2 shows the single-category assignment is the least stable part of the scheme.</figcaption></figure>

The legacy assessment annotation records an author's proposed route for observing each
failure: 160 from a single draft, 39 over multiple turns, 9 by comparison, 1
statistically, 5 marked not detectable from outputs, and 59 without an annotation. These
are proposals, not measured detection validity.
