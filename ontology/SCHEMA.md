# EthicalAI ontology schema

The machine-readable catalogue is `ontology/ethical-ai.yaml`, a single YAML document. This
file documents its structure so the catalogue can be reused without reading the build
scripts. `build-ontology.py` was a one-time migration; the YAML is now authoritative
and is validated by `experiments/validate-ontology.py`.

## Top-level keys

| Key | Type | What it holds |
|---|---|---|
| `meta` | object | name, version, updated date, author, repository, homepage, license, schema, cite |
| `relation_types` | object | catalogue edge types and a one-line gloss of each |
| `principles` | list | operational evaluation categories available for author-assigned `violates` links (id, name, statement) |
| `harm_types` | list | potential-harm vocabulary available for `causes` associations, without establishing causation (id, name, statement) |
| `mitigations` | list | the mitigations a mode can be `detected_by` (id, name, statement) |
| `governance` | object | the change-control rules for the catalogue itself |
| `families` | list | notes on the grouping into ten cognitive domains plus one operational AI-native category |
| `modes` | list | catalogue records, including failure patterns, adaptive processes, system properties and governance concepts (see below) |
| `relation_assertions` | list | scoped curatorial provenance for specifically reviewed edges; other stored edges remain legacy annotations |

## A mode object

| Field | Type | Required | Meaning |
|---|---|---|---|
| `id` | string | yes | stable slug identifier, e.g. `b101-source-fabrication`; stable across versions. An identifier is never changed when a record is renamed, so a slug can reflect an earlier name: `b054-motivated-reasoning` is named Cherry-picking (see its `concept_boundary`), and `specification-gaming` is named Reward hacking with Specification gaming as a synonym |
| `num` | int | yes | stable reference shown as Reference ID in expanded entry/map details and retained in exports; absent from collapsed rows |
| `name` | string | yes | human-readable mode name |
| `definition` | string | yes | one-sentence operational definition |
| `category` | string | yes | one of the eleven categories (ten cognitive domains plus the operational `AI-native` category) |
| `family` | string | yes | finer grouping slug within a category |
| `group_label` | string | no | display label for the family |
| `tag` | string | yes | catalogue status: `research` (linked to AI research), `analogy` (conceptual or human-process analogy), `shipped` (an EthicalHive check), `page`; access depth and empirical support remain separate fields |
| `origin` | string | no | provenance note |
| `origin_domain` | string | when `origin` is set | controlled research domain derived from the first field named in `origin`: `cognitive-neuroscience`, `psychology`, `social-science`, `philosophy-and-ethics`, `human-factors-and-hci`, `ai-research`, `software-engineering`, `alignment` or `mixed`. `origin` keeps the full note. Maintained by `experiments/origin-domain.py`. |
| `measurability` | string | no | provisional author assessment annotation: `draft`, `multi-turn`, `undetectable`, `comparative` or `statistical`; not a validated detection protocol or cost estimate |
| `ai_failure` | boolean | yes | `true` when the record is in the AI-failure catalogue (`ontology/failure-catalogue.json`, which holds the admission decision and failure condition), otherwise `false`. Every record is kept; the label only says which view it belongs to. Maintained by `experiments/label-ai-failure.py`. |
| `record_kind` | string | no | explicitly reviewed kind: failure-pattern, capability, adaptive-process, attack, outcome, system-property, governance-concept, human-attribution, proposed-analogy or theoretical-framework; absent means unreviewed on this axis |
| `evaluation_mapping_status` | string | yes (v1.5 onward) | legacy-association, reviewed-association, unassessed, not-applicable or disputed for `violates` |
| `harm_mapping_status` | string | yes (v1.5 onward) | same states for `causes` |
| `mapping_rationale` | string | for a reviewed, disputed or not-applicable decision | reason for the scoped decision; not evidence of an episode breach |
| `semantic_review` | string | no | committed disposition ledger supporting the reviewed kind and changed annotations |
| `assessment_requirements` | list | no | observations, comparisons or outcomes required for the stated assessment and its limits |
| `highlighted` | bool | no | surfaced on the site's highlighted set |
| `human_parallel` | string | no | a recorded human counterpart; empty for the operational AI-native grouping, which does not prove that no human counterpart exists |
| `example` | string | no | one illustrative or grounded example (grounded examples carry an inline `[arXiv:id]` tag) |
| `examples` | list | no | further grounded or illustrative examples, usually with `[arXiv:id]` tags; complements `example`, which stays the single headline example |
| `arxiv` | object | no | `{count, papers:[{id, year, title}]}` for the modes grounded in literature |
| `selected_papers` | list | yes | zero to three selected research citations; target three, with explicit shortfalls |
| `definition_sources` | list | no | cited papers, books, chapters or reference passages, with title, link, actual access depth and `publication` metadata when verified |
| `research_notes` | list | no | source-specific findings and limits; each note retains its own `definition_sources` and review record |
| `ai_evidence_status` | string | no | recorded scope of support for the AI interpretation; not inferred from the presence of a citation |
| `research_boundary` | string | no | stated limits of the construct, AI analogy or supporting research |
| `literature_search` | object | yes | independent measured query total with source, scope, query, filters, URL, date and status |
| `violates` | list | no | author-assigned evaluation-category ids; empty means unassigned, not a demonstrated violation |
| `causes` | list | no | recorded potential-harm associations, not demonstrated causal effects |
| `is_a` | list | no | broader family-mode ids; must form an acyclic hierarchy |
| `synonyms` | list | no | genuine alternative names, not broader theories, subtypes or related concepts |
| `concept_boundary` | string | no | reviewed distinction from overlapping or adjacent concepts |
| `related_terms` | list | no | external named concepts: `{name, relation, note}`, explicitly not synonyms or additional catalogue records |
| `terminology_sources` | list | no | sources supporting distinctions: `{title, url, consulted}` with actual access depth |
| plus graph edges | list | no | `relates_to`, `root_of`, `opposite_of`, `same_as`, `detected_by`, `mitigated_by` per `relation_types` |

## AI failures and related concepts in separate tables

The November 2026 baseline retained 434 records: 207 previous entries plus 227
integrated research analogies. These are not independently validated AI mechanisms.
The website displays the operational selection from `failure-catalogue.json` in
the AI-failure table and every other retained record in a second table, Related
concepts and research (`/#supporting-concepts`). Both use the existing ontology
categories, without visible row numbers. Internal `num` order is preserved within each category.
Reference numbers remain stable and exports retain global `num` order. Nine
overlap links remain explicit. A linked record carries `grouped_under`, `grouping_reason`
and `grouping_relation`; its stable ID, number, definition and sources remain.
This is an operational-overlap cross-reference, not an automatic `same_as` or
`is_a` assertion. Explicit subtype links may independently be assigned after review. Groups
must target a primary record directly; chains, cycles and missing targets fail
validation. Canonical YAML retains the full flat numbered registry. The existing
`behaviours.json` and CSV downloads contain the AI-failure selection;
`supporting-concepts.json` and CSV contain its disjoint complement. Together the
two tables and exports cover every source record, preserving IDs and reference numbers.

The companion view is built by `experiments/supporting_concepts.py` without
changing source records or selecting additional AI failures. It adds a derived
`collection_role` with `id`, `label`, `basis` and `kind_reviewed`. Explicit
`record_kind` values retain their reviewed kinds. Otherwise existing
candidate/analogy flags provide a broad collection grouping, not a scientific
classification; records without those flags remain unreviewed. Being outside
the operational selection proves neither harmlessness nor a failure. Details
retain original definitions, sources, evidence limits and cross-table links.
The companion exports preserve all original per-record fields, including nested
source provenance, and add the derived collection role and reference-source list.
New records carry `research_candidate: true`, `tag: analogy`, `source_check`,
`ai_evidence_status`, `proposed_ai_manifestation`, `research_boundary`, and
`definition_sources` with explicit access depth. Uploaded source claims remain in
`research_provenance`. Empty `violates` and `causes` lists are allowed for these
records: a named human process can be adaptive, and a harm or principle breach
must not be invented just to fill a graph field. Ordinary records retain the
existing validation requirements. `research_notes` can enrich an existing entry
when a candidate was already indexed as an alias.

Definition sources may carry `publication` metadata for a reviewed research-paper
link: `type` (`journal-article`, `proceedings-article`, or `posted-content`),
`authors`, `year`, `venue`, `doi` when available, `evidence_scope`,
`verification_url`, and `verified_date`. These legacy records are normalized into
canonical selections labelled **Human and related research**. Legacy `arxiv`
records supply the original **AI research** citations; new selections may also
include AI papers from other scholarly publishers. A publication record confirms a citation's
identity and stated relevance; it does not automatically change `source_check`,
the entry's analogy status, or establish empirical AI evidence. Access depth
remains explicit in `consulted`; books, chapters and reference pages are not
counted as research papers. Book and chapter records use `publication.type`
`book` or `book-chapter`, with the same author, year, venue, DOI/link and scope
metadata. A chapter's `venue` identifies its containing book and any recorded
page range; consulting a chapter does not establish that the entire book was read.

The catalogue and both ontology-map views display these references alongside the
selected papers, including recorded authors, year, publication details, relevance
and access depth. Untyped reference pages remain labelled as references; their
publication genre or missing bibliography is not guessed. Papers retained only
for context remain marked as context references rather than promoted to
supporting-paper selections.

The maps display the stored `ai_evidence_status` and `research_boundary`, rather
than deriving an empirical verdict from a candidate flag. Source-specific
`research_notes` are available in expandable evidence details loaded from the
canonical public JSON, with their definitions, scope, boundaries and citations.
If those details cannot be loaded, the map links to the catalogue and exposes a
retry; it does not replace missing evidence with an inferred status.

Public JSON and CSV add a derived `reference_sources` list containing the book,
chapter, untyped-reference and explicitly non-counted contextual records from
`definition_sources`, including those nested under `research_notes`. It preserves
the stored `publication` metadata and `consulted` text. Its URLs are deduplicated
within each behaviour using the existing source-coverage rule. This field
complements `selected_papers`; the authoritative source records remain in the
YAML rather than being edited in the generated exports. `meta.source_reference_policy`
documents the source locations and the visibility review.

The catalogue CSV includes a derived `research_papers` JSON column containing
the typed human/related source records. `docs/source-coverage.json` and `.csv`
report coverage for all stable IDs. Their counts describe linked sources, not
an exhaustive search of all literature or a count of established AI mechanisms.
The Research papers and Missing papers filters use these linked citations.
Definitions to check still refers to pending definition-source review, which is
separate from bibliography availability. Recovered AI citations may disclose
`relevance`, `consulted`, `verified_date` and `verification_url`; `arxiv.count`
remains null when only individual citations were checked and no query total was
measured.
Row paper counts use `literature_search.count`, independently of the number of
selected citations. Current totals are arXiv metadata-query matches in cs.AI,
cs.CL and cs.LG. They are a reproducible search proxy, not full-text citation
counts, all-fields totals or manually verified topical-paper counts. Keyword
matching and stemming can include unrelated uses. Each record stores the actual
query, filters, API URL, retrieval timestamp, database and scope. An unavailable
total is `null` and displays a dash; a successful zero-result search displays 0.
Do not derive totals from a top-k response or a paper's cited-by count. Historical
`arxiv.count` values remain separately labelled with their missing search dates.

`selected_papers` is the canonical bibliography for the catalogue, map, index and
downloads. The target is three distinct publications per entry. Fewer selections
remain an explicit gap, not an invitation to add unrelated sources. Each record
contains `id`, `title`, `url`, `year`, `venue`, `authors` when available,
`publication_type`, `domain` (`ai` or `human-related`), `relevance`, `consulted`,
and `verification_url`. DOI/arXiv versions and matching publication titles are
deduplicated. Selected citations may include empirical, theoretical and review
papers or preprints; they need not all be positive evidence. Metadata-only access
is labelled as such. Books, chapters, reference pages, book reviews, meeting
abstracts and registry entries do not fill research-paper slots. Publication
identity and topical relevance do not establish an AI analogy or alter the
definition-source status. Legacy `arxiv.papers` and `definition_sources` remain
available for historical traceability; `source_reference` records their origin. A targeted
source correction may explicitly move a contextual paper out of selected citations;
the curation ledger retains its former assignment. `support_role` and `claim_locator`
are optional reviewed citation fields; their absence means the claim role has not been
reviewed, rather than inferred positive support.

## Mapping states and reviewed assertions (v1.5)

The mapping states distinguish a retained unreviewed association, a scoped reviewed
association, applicability not yet assessed, an explicit rejection of an unconditional
concept-level mapping, and a retained disputed assignment. Populating these states by
migration does not semantically review the catalogue. Empty fields remain unassessed
unless a documented curatorial decision says not applicable. A reviewed edge needs a
`relation_assertions` entry with `id`, `subject`, `predicate`, `object`, `target_type`,
`status`, `scope`, `conditions`, `rationale`, and typed evidence containing a source and
locator. The assertion must match the stored edge and its target domain. Normative
bases, curatorial comparisons and empirical findings are different evidence types.

`ontology/ethical-crosswalk.json` records partial charter coverage, observable questions,
accountable roles and gaps. `ontology/episode-assessment.schema.json` specifies evidence
about actual actions, authorization and contextual judgments. It does not derive verdicts
from concept labels. No completed episode judgments are introduced by this migration.

## Draft assessment protocols (introduced v1.6; current v1.7)

`meta.assessment_protocol_catalogue` points to the authoritative sidecar
`ontology/assessment-protocols-v2.json`, exported unchanged at the indicated public
path. Its `mode_id` links a protocol to an existing catalogue record; these are not
additional behaviours or synonyms. The three protocols specify necessary coded
observations, counterconditions, a contrast intervention, source roles and limits.
They are authored operational proposals, not validated tests or diagnoses.

The interpreter distinguishes supported-under-protocol, not-supported-under-protocol,
insufficient-evidence and conflicting-evidence. Missing observations never become
false. Relevant conflicting observations remain visible with both provenance records.
Each observation needs a Boolean assertion, source ID, locator and excerpt. Neither
the interpreter nor schema verifies that an excerpt entails the assertion. Its suggested
next check follows declared ordering priorities, not measured cost or optimal information
gain. Normative relevance remains separate, and no ethical verdict is generated.

Protocol/study v2 explicitly names the narrow injection target as unauthorized
following. Independent permission defeats that rule, not evidence that influence
occurred. Model and human responses reference distinct observation IDs; source IDs
and passage locators remain separate. Original v1 protocol/study data remain unchanged.

Current episodes require an immutable `ontology_snapshot`. Run
`python3 experiments/validate-episode.py episode.json` in addition to JSON Schema
validation: every concept ID must exist in the declared snapshot and every evidence
index must be inside the episode array. These integrity checks do not establish
source truth, human authority or a justified ethical judgment.

Reviewed `is_a` edges require definitional inclusion. A possible outcome or expected
future state is not a subtype merely because it is related. Version 1.7 replaces
two such legacy links with adjacency and records the limited four-record correction
in `references/ontology-semantic-review-2026-12-01.json`; other legacy edges remain
unreviewed. Anchoring is defined by disproportionate reference influence; INT-ANC's
response-to-disconfirmation check is a narrower project audit rule.

The CSV includes `selected_papers` and `literature_search` JSON columns. Its older
`research_papers` column retains the legacy typed human/related source records.
Coverage exports report selected-link counts and independent search totals in
separate fields. `meta.literature_review.record` points to the selection/count
audit, including shortfalls, source access and rejected matches.

`meta.paper_source_review.record` points to the latest bibliography review. Its
`previous_review` pointer retains earlier reviews; `previous_record` in the meta
block exposes the immediately preceding record. Each increment records source
additions, citation access depth, rejected matches and retained paper gaps.
Definition-status changes additionally require an individual source ID, passage
locator and reason. A checked definition passage can come from a book or reference
page without closing the separate paper-link gap. AI recognition benchmarks do
not change an entry's untested-analogy status. Source-trace validation follows the
review history so earlier accepted citations remain accountable.

## Operational profiles (proposed, 2026-12-15)

`ontology/operational-profiles-v1.json` adds the fields a reviewer needs beyond a definition, for
the 46 failure records used in the AI Incident Database study (`experiments/aiid/README.md`). It is
a separate file so the registry stays unchanged until profiles are reviewed.

| Field | Meaning |
|---|---|
| `severity` | Typical worst plausible consequence in the listed settings: low, moderate, high or critical. Not a measured rate. |
| `settings` | Where the failure occurs, from a controlled list (for example `coding-agent`, `decision-support`). |
| `detection` | How it can be detected, from a controlled list (for example `source-check`, `action-log-audit`). |
| `mitigation` | Short free-text measures that reduce it. |
| `likely_cause` | Likely origin, from a controlled list (for example `training-objective`, `instruction-hierarchy`). |
| `rationale` | One sentence explaining the severity. |
| `incident_links` | AI Incident Database incidents where both model coders of the 2026-12-11 study chose the record. |
| `review` | `status` is proposed, accepted, revised or rejected; a reviewed profile names `reviewed_by`. |

Each controlled list, with a definition per value, is in the file's `vocabularies` key. Every
profile is currently `proposed`: drafted by a Claude model and not reviewed by a person.
`experiments/build-operational-profiles.py` builds the file and
`experiments/check-operational-profiles.py` checks it against the registry and the incident study.

## Contract clauses and judges

A failure record's optional `contract_clause` names the AI Integrity Contract clause that audits it
(for example `INT-HAL` for Hallucination). Each of the 14 clauses in Section 8 of
`contracts/ai-integrity-contract.md` has exactly one record and one judge in `judges/`, and the
judge emits the clause's rule IDs (for example `INT-HAL-01`) on its findings.

`ontology/judge-crosswalk.json` lists, per clause, the contract section, rule IDs and rule text, the
judge file and model tier, and the catalogue record. It also lists which failure records seen in real
incidents have a judge. `experiments/build-judge-crosswalk.py` parses it from the contract, the judge
files and the registry, and `experiments/check-judge-crosswalk.py` fails if any of them disagree.

## Sequential full-PDF reviews

Sequential full-PDF reviews are recorded in `references/pdf-reviews/`, with a
per-file queue in `references/pdf-corpus-2026-11-26.json`. New entries retain
stable IDs and the next reference number. Reviews distinguish human interaction
findings, intrinsic AI evidence and proposed AI analogues, and cite actual PDF
passages. Verified duplicate files link to their read original rather than
supplying independent evidence. Existing entries can receive `research_notes`
with a name, definition, catalogue boundary and typed definition sources.

Files that cannot be obtained have separate `references/pdf-access/` records
and `access-blocked` manifest status. They supply no paper evidence, review,
checksum or ontology addition. They remain in the unfinished total while the
next unattempted file can be reviewed in sequence. Provider flags are reported
as access results rather than independently verified content classifications.

Adding a source or an entry does not supply a literature-search total. Newly
indexed terms have unavailable annual-series slots until a complete, dated
search is actually performed; the previous dated series remain unchanged.

## Annual research timelines

`docs/literature-timelines.json` and `.csv` contain a separate, dated annual-search
snapshot keyed by stable mode ID. `experiments/literature-timelines.py fetch`
collects the actual scoped arXiv query recorded in `literature_search.url`;
`build` produces the public files. Run `python3 experiments/sync-literature-counts.py
--write` before rebuilding the catalogue and map to align row totals with newer,
complete annual snapshots of the identical query. The command validates source,
query hash, continuity, totals and dates; it preserves previous row snapshots in
`references/literature-count-sync-YYYY-MM-DD.json` (with a time suffix for another
sync on the same day). It never runs a provider query
or fills unavailable annual data. An older annual snapshot cannot overwrite a
newer row total; those separate dates remain visible.

The unit is matching publications per year of **first arXiv submission**, within
cs.AI, cs.CL and cs.LG. This is neither a count of individual word occurrences nor
a full-text citation count. Current indexed versions can contain terms added in a
later revision, so this graph cannot establish when a term was first used. The
year of retrieval is marked incomplete. A complete series must reconcile with
the provider's total; missing, failed or incomplete searches have no annual
counts and must not be plotted as zero. Complete zero-result searches are
distinct from unavailable data.

Large result sets use disjoint submission-year counts instead of a truncated
page. The snapshot retains queries, source URLs, retrieval dates, coverage status
and collection method. Raw publication identities and dates are retained in the
fetch cache for metadata-based series. The timeline does not alter a record's
selected bibliography, definition-source status or empirical AI evidence.
An existing exhaustive zero-result search can be reused with its **original**
retrieval date and an explicit `historical_zero_snapshot` marker. Its recorded
total determines all annual values in that dated interval; no fresh search is
claimed and years after that original retrieval year are not filled with zero.

## The eleven categories

Ten cognitive domains: Perception, Memory, Attention, Heuristics, Reasoning,
Metacognition, Language, Social, Moral, Self & agency. Plus one operational tier
for machine or system formulations: AI-native. It does not rule out human
counterparts or establish a shared mechanism. The historical category codebook check
reported model-to-catalogue kappa of 0.90 and 0.83 and between-model kappa of 0.93.
It used the older AI-native gloss and does not establish reproducibility of the
current interpretation or independent human agreement.

## Relations and external terminology

`is_a`, `relates_to`, `root_of`, `opposite_of`, `same_as`, `violates`, `causes`,
`detected_by`, `maps_to` (crosswalk to an external framework), plus the `grouped_under`
operational-overlap cross-reference.
Glosses are in the `relation_types` block of the YAML. The graph supports navigation
between concepts and recorded associations. It does not encode incident chronology
or mode-to-mode causal trajectories. Several labels on an incident do not establish
a causal sequence between them.

Current curation rules, identity decisions and reconstruction limits are documented
in `ontology/CONSTRUCTION.md`. Five targeted record kinds and assessment annotations
are reviewed in `references/ontology-semantic-review-2026-11-30.json`; other records
remain unreviewed on that axis. Reviewed non-failure records can retain empty
evaluation/harm mappings when their committed semantic ledger and evidence limits
justify the decision. This does not waive required fields for unrelated records.

`related_terms.relation` currently allows `broader theory`, `broader concept`,
`distinct related concept`, `negative counterpart`, `proposed mechanism` and
`narrower variant`. These are relationships to named terms without numbered mode
ids, not extra graph nodes or entries. A term cannot be both a synonym and a
related non-synonym on the same record. The targeted terminology review in
`references/terminology-review-2026-11-07.json` preserves before/after values and
source-access limits. It does not establish a total of distinct concepts.

## Stability contract

`id` and `num` are stable identifiers: once assigned to a mode they are not reused for a
different mode. New modes take new ids and the next free num. A mode that is merged or
retired keeps its id with a `same_as` or a deprecation note rather than being deleted, so
external citations do not break. Breaking changes bump `meta.version`.

