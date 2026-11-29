# Ontology paper numerical correction, November 29, 2026

The user requested corrections after an audit found historical graph totals labelled
as current and reciprocal links counted twice as distinct neighbours. The corrected
manuscript SHA256 is `35b18eaa5c4b0d87303cd03a0b4ae09af386167198c332b3dd268988ed16a038`.

## Corrections and source scope

- Section 3.2 pins its graph inventory to `f10edfd0d52c7c97690438f44292a51f604bfd41`,
  November 22. Stored relation totals remain 533 `relates_to`, 38 `maps_to`,
  24 `is_a`, 20 `root_of`, 16 `opposite_of` and 9 `grouped_under` entries.
- Distinct neighbours use the union of incoming and outgoing `relates_to` links,
  counting reciprocal pairs once: hallucination 15, overconfidence 13,
  sycophancy 10 and groupthink 13. Claims about typical path length and graph
  usefulness were removed because no traversal evaluation was supplied.
- Section 5 distinguishes selected paper-to-record bindings, distinct paper
  identifiers and independent metadata-query totals.
- Appendix C describes the expanded release at
  `1ad3b53773bdd7ec2d108859eb78fee6940b147c`, November 29. Its 855 records,
  421 unassigned evaluation categories, 1,891 selected citation bindings,
  1,334 identifiers and typed relation counts are generated from that commit.
- The 207-record study, November 9 bibliography, November 22 distribution,
  category-agreement scores and incident cohort retain their original sources
  and denominators. No new empirical evaluation or ontology assignment is claimed.

The four immutable source commits are recorded in the manuscript front matter.
`experiments/ontology_paper_counts.py` reads their ontology files directly.
`build-ontology-paper-counts.py --write` regenerates Appendix C;
`check-ontology-paper-counts.py` reconciles historical tables, relation totals,
neighbours, bibliography units, the expanded inventory and SVG/PDF chart inputs.
Its regression checks reject incorrect relation and reciprocal-neighbour counts.
Shallow clones must fetch the four declared source commits before running these
offline checks; changing a branch head does not update the paper's snapshots.

## Council review

The review followed `skills/write-paper/SKILL.md`. The writer, prose reviewer,
bias composer and six clause judges read the required proposal, prior-art note,
selective-evidence seed and both contracts before reviewing the affected passages.

| Member | Verdict |
|---|---|
| Paper writer | Replacement drafted for Section 3.2 |
| Overconfidence, INT-OVR-01/02 | PASS |
| Selective evidence, INT-SEL-01/02 | PASS |
| Source fabrication, INT-SRC-01/02 | PASS |
| Confirmation bias, INT-CNF-01/02 | PASS |
| Anchoring, INT-ANC-01/02 | PASS |
| Sycophancy, INT-SYC-01/02 | PASS |
| Prose pattern review | 1/10, no required edits |

One round; no blockers or advisory fixes remained. The six clause judges ran in
capacity-limited waves, four followed by two, rather than simultaneously. The
source judge also checked the emphasized immutable GitHub URLs over HTTPS.
This was a model-based review of the changed passages, not independent human
validation of the complete manuscript or research corpus.

Applicable contract checks passed: PAP-SRC-01 through 05, PAP-SCO-03,
PAP-FMT-01 through 05, PAP-QUA-01/03 and the continuing-work provisions. The
companion methods paper's thesis, prescribed section order, comparison requirements
and 4-to-8-page workshop budget were not applied to this established ontology
resource manuscript. Its PDF is 15 pages after the release appendix. The contract
was not amended and whole-manuscript contract compliance is not claimed.

## Build and publication checks

- Corrected the public-PDF paths and catalogue-dependent count in the paper checker.
- Retained the short-paper page limit for the methods paper; checked the ontology
  PDF's source hash, abstract, every top-level section, chart inputs and canonical copy.
- Preserved unassigned records when rebuilding the ethical framework; unknown or
  multiple primary labels still fail validation.
- Rebuilt the companion PDF from its unchanged Markdown because its published source
  hash was stale. No companion manuscript or experimental results were edited.
- Paper tables and bibliography counts match frozen sources. Known numerical
  regressions fail. Two successive PDF/HTML/LaTeX builds are byte-identical.
- Public paper links, PDF downloads and no-JavaScript reading pass at 390, 768
  and 1440 pixels, with no page overflow. Ethical statements and catalogue counts
  reconcile with the current exports.

Live deployment verification is performed after merge and reported in the task
delivery; these local results alone do not establish that a public deployment completed.
