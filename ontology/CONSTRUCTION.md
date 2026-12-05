# Construction and curation protocol

Effective from catalogue version 1.4, November 30, 2026. These are current curation
rules, not a claim that all historical records were built under this protocol.
The catalogue includes failure patterns, capabilities, adaptive processes, attacks,
outcomes, system properties, governance concepts, human attributions and proposed
analogies relevant to examining AI behaviour. Inclusion does not establish an
ethical violation, a shared human/AI mechanism or empirical AI support.

## Documented historical assembly

The inputs and migration in `experiments/build-ontology.py` combine the 100-entry
cognitive-concept list, shipped checks, engineering additions, examples and
bibliography files. `experiments/ontology-additions.yaml` retains later additions.
The paper's historical study is the 207-record snapshot at `8798134`.

The candidate integration in `experiments/integrate-behaviour-candidates.py`
added 227 proposed analogies. It compared normalized names and aliases against
the earlier catalogue and recorded enrichment or addition decisions. The editorial
review in `references/semantic-dedup-review-2026-11-06.json` then documented nine
operational overlaps and selected distinctions. Lexical matching does not establish
semantic identity, and neither process established a distinct-mechanism count.

Subsequent source reviews and the sequential PDF queue enriched existing entries
and added records. `references/pdf-reviews/README.md` specifies reading scope,
checksums, duplicate-file decisions, access limits and the distinction between
human findings and proposed AI applications. A review may enrich existing entries
without adding a new one.
These records document parts of construction; they do not recover an exhaustive
conceptual search universe, independent human screening or all rejected candidates.

## Admission and evidence

The public failure catalogue uses `failure-catalogue.json`. To admit a record,
identify an AI model, agent or AI-operated workflow as the actor. Describe the
observable output, action, decision or omission and the conditions under which
it causes harm or defeats an applicable requirement. Keep human responses,
general capabilities and background theories in the research registry. A
human-derived pattern qualifies when it has a specific AI failure condition.
Record empirical evidence, proposed applications and source limits as distinct
annotations.

1. Identify the candidate's subject, triggering conditions, observable response and
   level of explanation. State why it helps examine AI behaviour, use or consequences.
2. Assign a reviewed `record_kind`. A capability is not its failure; an attack is
   not its outcome; a person's response to AI is not an intrinsic model process.
   A proposed analogy must state an observable application and its boundaries.
3. Record each source's identity, actual access depth and the proposition it supports.
   Keep definition support, human evidence, AI evidence, interpretation and contrary
   evidence distinct. A linked source or three-citation target does not establish support.
4. Preserve task, population, model conditions, denominator and uncertainty for reported
   measurements. An illustrative example is not a measured result. A review's cited
   primary studies are not treated as independently read.
5. State what assessment requires: request/output context, interaction history,
   matched conditions, before/after baselines, repeated predictions/outcomes, or
   internal/training access. A candidate symptom does not identify a latent mechanism.
   All `measurability` values are provisional author annotations, not validated
   detection protocols, guarantees or cost estimates.
6. Leave evaluation-category and potential-harm assignments empty where no justified
   relationship is established. A non-failure concept is not assigned harm to satisfy
   the schema. A conditional harmful use requires a separate contextual claim.

## Identity, overlap and disposition

Compare current names and aliases, then examine definitions, examples and operational
boundaries. Lexical lookup is a candidate-generation aid, not an admission decision.

| Disposition | Required rationale |
|---|---|
| Enrich an existing record | Additional evidence or examples without a defensible operational distinction |
| Synonym | Support for identity of meaning in the stated scope, beyond similar wording |
| Subtype | A narrower definition with an additional condition and an explicit `is_a` link |
| Related or overlapping record | A stated difference in subject, trigger, response, purpose or explanatory level |
| Retained shared symptom | An explicit `grouped_under` link and boundary; no automatic identity assertion |
| New record | A useful distinction with sources, examples or a bounded proposed application |
| Hold or reject | Missing applicability, unsupported interpretation, inadequate access, or unresolved identity; record the reason |

Clinical terms do not diagnose a model's feelings, unconscious motives or intent.
Disconfirming results and unsuccessful source searches remain visible. Failure to
find support is not proof that no source or evaluation exists.

## Review, adjudication and maintenance

A disposition ledger records the candidate ID, compared records, source/access
evidence, decision, reviewer role, rationale, unresolved disagreement and changed
fields. Preserve stable IDs and before/after versions. Reviewer disagreement is
resolved by a recorded reason or retained as an open boundary. Model-assisted
review is explicitly labelled; it is not independent human adjudication.

The first release-specific ledger is
`references/ontology-semantic-review-2026-11-30.json`, covering five targeted
records. It is not a completed review of all 855 records. Existing records without
`record_kind` remain unreviewed on that axis; no kind is inferred from a category,
citation count or name. Current validators check the ledger for reviewed records
and preserve existing requirements for all others.

Run the ontology, source-reference, catalogue, map and paper consistency checks
after revisions. Update exports and current metadata together. Keep historical
study snapshots immutable. Reassessment of a historical definition or codebook
is a new analysis, not a reason to rewrite its original experimental outputs.

## Explicit decisions from version 1.5

Store evaluation and harm mapping states separately from their legacy links.
An empty field begins as unassessed. A not-applicable decision needs a rationale;
a disputed link is retained with the objection; a reviewed association needs
scoped relation provenance. The mechanical status migration does not review
the underlying semantics. Keep concept annotations separate from evidence-based
episode judgments using `ontology/episode-assessment.schema.json`.

Use the partial charter crosswalk to expose operational gaps and responsible
human roles. No category assignment alone demonstrates fairness, privacy,
institutional accountability or effective remedy. A theoretical framework is
not inherently a failure pattern. Contextual citations must remain outside
selected behaviour-paper slots when their relevance is only contextual.

`experiments/reference-study-v1/` freezes a scoped, sourced development subset
with passage locators, blank independent annotation worksheets and a graph-assisted
list comparison protocol. Author proposals, source-based cases and authored controls
are explicitly distinguished. The scoring gate requires retained human annotations
and adjudication; its format checks cannot prove human independence. No human
study or interface benefit is claimed by supplying this kit.

## Evidence that cannot be reconstructed

The historical verification summary reports 118 clean, 42 minor and 26 hard-error
outcomes over 186 records. The complete per-example adjudication ledger, inspected
passages and checker configurations were not located among the committed evidence
examined for this revision. The outcome partition cannot be reconstructed from
the summary alone. The original incident source-and-quotation record is likewise
unavailable. Stored parsed rater assignments support score recomputation, but do
not recover exact historical model versions, settings or complete responses.

`references/ontology-evidence-manifest-2026-11-30.json` identifies retained artifacts,
their scope and missing evidence. Newly checked incident sources are recorded with
their actual access and review date; they do not reconstruct the original exercise
or make its selection independent. No new participant study or human annotation
study is claimed by this release.
