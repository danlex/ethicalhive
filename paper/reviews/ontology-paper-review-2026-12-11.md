# Review: "EthicalAI: An Evidence-Linked Ontology of AI Integrity Failures" (2026-12-11)

Reviewed `paper/ontology-paper.md` dated 2026-12-01 (v2.13 on the site, last changed in 27d67aa), against `main` at 59524ab.

**Verdict: major revision.** The numbers hold up and the honesty scoping is careful. The paper now describes a release (v1.7, 855 records) that the project has moved past (v1.11, 865 records, a 273-behaviour public failure catalogue), and one of its reproduction commands fails on `main`. The contribution is hard to find under the caveats.

## What was checked and holds

- `python3 experiments/check-ontology-paper-counts.py`: PASS (tables, graph totals, distinct neighbours, bibliography units, expanded inventory, figure inputs).
- `python3 experiments/ontology-review-queries.py --check`: PASS.
- `python3 experiments/check-evidence-protocols.py`: PASS (1,536 truth vectors, 24 contrasts).
- Every table sums correctly by hand: categories 168 + 39 = 207; the obligation split by group matches Appendix B's historical column; harms and assessment labels sum to 207; 118 + 42 + 26 = 186; Appendix B rows and the 227 proposed column; Section 6.1 mapping states sum to 855.
- Figure 1 bar widths are 3 px per record for every bar.
- Wilson 95% intervals: 14/28 gives [0.33, 0.67] and 13/28 gives [0.30, 0.64], as stated.
- Spracklen: 440,445 / ~2.23M = 19.7%, as stated.
- Zero em or en dashes (PAP-FMT).

Not re-checked this pass: arXiv identity of the 17 arXiv references (the arXiv API was rate-limiting). The S1 sweep in `SUBMISSION-ROADMAP.md` covered an earlier, 12-reference version.

## Major issues

**M1. The paper describes a superseded release.** It reports v1.7 with 855 records. `main` has v1.11 (`ontology/ethical-ai.yaml`, `mode_count: 865`). The site and `docs/behaviours.json` now present a 273-record catalogue of observable AI failures, with human concepts in a second table (commits of 2026-12-05 and 2026-12-10). A reader who follows the paper to the site will not find what Section 6 describes. The title ("Ontology of AI Integrity Failures") also fits the 273-record failure catalogue better than the 855-record mixed release the paper reports. Fix: add a short section, or rewrite Section 6, describing the v1.11 split: what qualifies as an observable failure, how the 273 were selected, and where the rest went. Then pin it to a commit.

**M2. A stated reproduction command fails on `main`, and two links point at the moving branch.**
- `python3 experiments/build-review-examples.py` (Section 8, line 989) reads the live `ontology/ethical-ai.yaml`. It then asserts equality with the frozen `experiments/ontology-review-coverage-v1.json`, which pins v1.7 (sha256 `eef1c169…`). On `main` it fails with `AssertionError: experiments/ontology-review-coverage-v1.json`. Fix: have the script read the ontology at the pinned commit (as `ontology-review-queries.py` does), or state the commit to check out.
- Lines 430 and 907 link to `blob/main/...`. The paper's own rule (lines 1003 to 1004) says a changing branch should not replace the immutable artifact. Pin both links.

**M3. Too many cohorts and snapshots without a map.** The reader must track 207, 434, 855 and now 865 and 273 records, across six commits (8798134, 3b9b500, f10edfd, 1ad3b53, 306c4c0, 200c466). The front matter lists only four of them. Fix: one table near the start with columns snapshot, commit, date, records and "used in sections". Then refer to rows by name.

**M4. The contribution is buried under caveats.** In about 10,500 words: "does not" 38 times, "not establish" 21, "rather than" 25. The abstract spends most of its sentences on what is not shown. Each caveat is fair, but together they read as defensive and will score as an AI-writing tell (PAP-FMT). Fix:
- **Abstract:** lead with what the resource gives a reviewer that the comparison resources do not: per-citation access depth and support role, review states for normative mappings, and an episode schema that keeps the concept and the verdict apart.
- **Caveats:** state the scope limits once, in the abstract and in Limitations.
- **Repetition:** cut most of the repeated "this does not establish…" sentences in Sections 3 to 6.

**M5. The ethics-literature alignment claim skips the charter's distinctive principle, and the category mapping contradicts its own table.**
- Section 3.3 (lines 316 to 321) maps five charter principles onto Jobin et al. and Floridi and Cowls, then concludes the charter "restates the convergence rather than departing from it." *Integrity Under Pressure* has no counterpart in either framework and is not mentioned. That principle is arguably the paper's most original normative point; say so.
- Lines 303 to 307 assign honesty, transparency, calibration, nonmaleficence and corrigibility to principles, but omit scope fidelity and independence. The crosswalk table just below maps those to autonomy and integrity under pressure. Make the prose match the table.

## Minor issues

- **m1. Terminology.** The seven-category layer is variously "evaluation categories", "obligations", "the principle axis" (line 173) and "the principle assignment" (Section 5.2 title). The six principles are a different layer, so "principle assignment" is wrong. Spelling varies: Nonmaleficence / Non-maleficence / non-maleficence; Scope Fidelity / Scope-fidelity / scope fidelity. Pick one of each.
- **m2. Section 3.1, line 173.** It says the AI-native placement "is itself informative", then that the distributions only describe the author's assignments. Either say what it informs or drop the sentence.
- **m3. Section 5.2.** It refers to "Figure 1" without noting that it is in Appendix B.
- **m4. The PDF review corpus is under-reported.** `references/pdf-reviews/` holds 367 records (324 full reads, 42 verified duplicates), each with access limits and a support scope. Section 4.1 gives it one paragraph and no numbers. A small table of reading outcomes is concrete, checkable, and directly supports the "source-access annotations" claim.
- **m5. Related work gaps** (verify each before citing):
  - **Incident database:** the AI Incident Database (McGregor 2021) is the obvious comparison for Section 5.3.
  - **Risk taxonomy:** Weidinger et al.'s taxonomy of language-model risks is already cited elsewhere in the repo.
  - **Vocabulary standards:** SKOS or OWL, since Section 3.2 calls the resource a controlled vocabulary without formal axioms.
  - **Rubrics as specifications:** PReMISE (arXiv 2605.30803), for the Section 3.6 protocols. See `references/reading-list-2026-11-18.md`.
- **m6. The AI Construct Lexis comparison** is called "close" but rests on the abstract and project page only (line 967). Read the full NeurIPS paper before submission, or soften "close representational comparison".
- **m7. Stray blank lines** at lines 301 to 302 and 309 to 310.

## Suggested order of work

1. M2: small, mechanical, and it makes a stated claim false today.
2. M1 and M3 together: add the snapshot table, including a v1.11 row and the 273-record failure catalogue.
3. M5 and m1: short prose edits.
4. M4: rewrite the abstract and conclusion, then thin the repeated caveats. Run the paper-writing council afterwards.
5. S7 in the roadmap (second human rater) is still the only route to a positive empirical result; none of the above replaces it.
