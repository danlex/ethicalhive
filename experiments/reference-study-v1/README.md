# Reference study v1

Status: development materials, **no human participants, independent adjudication or usability results**. This is a research prototype linked from the existing catalogue, not a second authoritative behaviour list.

`reference.json` freezes twelve records and sixteen development cases. Its canonical JSON hash excludes only its own `sha256` field; each card also has a hash. Definitions reflect the v1.5 targeted revision, while `prior_baseline_commit` identifies the preceding release. The prior baseline does not contain these new definitions. `provenance.json` pins the definition snapshot in the first content commit; later catalogue growth does not rebuild this study from changing live definitions. The public JSON is an exact copy. No live source updates are implied.

Each card distinguishes the copied catalogue definition from a narrowly supported claim, source role, inspected passage locator, access depth and boundary. “Sourced subset” refers to those explicit claims. It does not mean every word of the broader catalogue definition was empirically established. Abstract-only and first-page readings are stated. Human review/theory papers support human definitions; AI operational extensions and contract clauses remain proposals or normative choices. No full publication text is redistributed.

The subset is purposefully selected to cover failure patterns, a capability, human attribution, an attack, a theoretical framework and difficult operational boundaries. It is not representative of the catalogue's frequency distribution. Cases are development examples, with author-constructed controls and source-based paraphrases labelled separately. The source-assisted task allows multiple labels, no suitable label, and abstention for insufficient evidence. No suitable label and abstention are distinct outcomes. Selecting a benign capability is permitted; a label does not establish a breach.

## Independent annotation protocol

1. A human study owner determines consent, data handling, recruitment and any required institutional review before collecting data. This package recruits nobody.
2. Freeze the kit/codebook and record their hashes. Keep instructional items separate from evaluation cases. The category definitions used in the historical study named evaluated concepts; the prospective task instead supplies scoped reference claims and source locators, so it remains source-assisted rather than a blinded test of construct discovery.
3. Give at least two human annotators separate copies of `annotation-blank.csv`, the frozen references and cases, without author proposals or each other's responses. The author proposals are publicly accessible in this repository; ask about exposure and record exclusions. Independence cannot be inferred merely from separate files or different model calls. A confirmatory evaluation requires fresh held-out cases and screened participants.
4. Each annotator records a pseudonym, decision, labels separated by `|`, source-support judgment, confidence from 0 to 100, rationale, and the supporting claim IDs/passage locators. Use `abstain` when evidence is inadequate, and `no-suitable-label` when the description supports none of the available labels. Retain all original worksheets and disagreements.
5. A separate human adjudicator resolves disagreements against the evidence, documents rationale and locators, and may leave cases unresolved. `adjudication-blank.json` is intentionally pending. A completed file must identify the original worksheets with paths, SHA256 hashes, distinct pseudonyms, human/independence attestations and a separate adjudicator. Each case needs a resolved/unresolved state. No author proposal is an independent answer key.

## Interface protocol

The local [prototype](https://ethicalai.alexandrudan.com/experiments/reference-lab.html) uses the **same card renderer, content and search** in both conditions. The graph condition adds a navigable diagram of the two reciprocal reviewed drift/scope assertions, one undirected adjacency. It does not display unreviewed edges as confirmed relationships. Sparse relation coverage is a design limitation. This is a graph-assisted list comparison, not a test of every graph visualization.

The facilitator assigns one of four schedules before participation: list P then graph Q; graph P then list Q; list Q then graph P; graph Q then list P. P and Q contain eight distinct cases each. No participant repeats a case. Order within each block is fixed and recorded, with no random seed. Case difficulty is not demonstrated equivalent. A confirmatory design must justify assignment, order randomization and analysis of participant and case variation.

The public preview is self-selected and always exports its preview status. It has no upload, cookies or persistent browser storage. Responses and interaction timestamps remain in memory until downloaded. Source links open the cited publication externally. Visible-tab active time includes reading the on-page cards but excludes hidden-tab intervals, including external source reading in another tab. Elapsed timestamps include that reading and other interruptions without distinguishing them. Source-open and navigation events are retained. Both exports record schedule, condition, case order, versions, content hashes, responses, confidence, source-support judgments and timestamps. Closing the tab loses unsaved data.

## Validation and scoring

```bash
python3 experiments/build-reference-study.py
python3 experiments/reference-study.py validate-kit
python3 experiments/reference-study.py validate-annotations completed.csv --complete
python3 experiments/reference-study.py score completed.csv --reference human-adjudication.json
python3 experiments/check-reference-study.py --browser
```

The CLI rejects blank worksheets, unknown labels, hash mismatches and scoring against author proposals or the pending adjudication template. A completed adjudication needs two retained full human worksheets and explicit provenance attestations; the software cannot verify that a person was truly independent. Scoring reports exact decisions/label sets, extra/missed labels and time by interface, with unresolved-case exclusions and denominators. Extra labels are judged against the resolved human reference; greater label count is not automatically better. Confidence and source-support ratings remain subjective observations, not validated calibration measures. No inferential p-values or population confidence intervals are generated.

A pilot would check instructions, task burden, access and logging. This kit is not powered for an interface benefit. A confirmatory study needs a justified sample size, fresh held-out cases, a prespecified analysis and controlled assignment. Nothing here changes the historical study's labels, denominators or results.
