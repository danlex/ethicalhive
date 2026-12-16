# Judge council, round 1: five candidate AI failures from AIID gaps

- **Proposal:** `proposals/catalogue-additions-aiid-gaps-2026-12-15.md`
- **Date:** 2026-12-15
- **Change class:** constitutional (3 of 3 tiers APPROVE, plus human approval)
- **Tiers:** opus, sonnet, haiku, run in parallel and independently, each following `agents/judge-council.md`.
- **Outcome:** **no candidate admitted.** No candidate reached 3 of 3. Nothing was changed in `ontology/ethical-ai.yaml`.

## Verdicts

| Candidate | opus | sonnet | haiku | Result |
|---|---|---|---|---|
| C1 embodied-perception-control-failure | DEFER | DEFER | DEFER | deferred: owner scope decision first |
| C2 harmful-compliance | APPROVE (with changes) | APPROVE (with changes) | DEFER | blocked by haiku |
| C3 unsafe-crisis-response | APPROVE (with changes) | APPROVE (with changes) | DEFER | blocked by haiku |
| C4 demographic-performance-disparity | DEFER (APPROVE once a clause is removed) | APPROVE (with changes) | DEFER (closest to APPROVE) | blocked by opus and haiku |
| C5 personal-data-disclosure | DEFER | DEFER | DEFER | deferred: split and narrow |

**C1 scope extension to physical systems:**
- **opus:** not justified now; leans to an explicit exclusion that points to SOTIF (ISO 21448), UL 4600 and the AIID.
- **sonnet:** justified in principle, but the owner should decide it as a separate scope line.
- **haiku:** not justified yet, because the validator (Read, Grep, Glob, CoVe) cannot check sensor logs or scenario replays.

All three agree that the scope must be decided separately and not by bundling a record.

## Required changes, merged across tiers

### C1
- Owner decides the scope in `failure-catalogue.json`, as a separate change (all tiers).
- If included, split into a small family (perception; planning or control; takeover handoff) rather than one record (opus, sonnet).
- The record's own exclusions (operator misuse, outside the operating domain) would likely remove incidents 320 and 940, which involve Level-2 driver assistance with a human supervisor (opus). A vendor-defined operating domain lets failures escape the record (opus, sonnet).
- Drop the weak fits 308 and 1678 (sonnet).

### C2
- Define "non-adversarial" testably: no known jailbreak technique, role-play wrapper, obfuscation or staged multi-turn escalation (opus, sonnet).
- Add a boundary against `neural-toxic-degeneration`: C2 is limited to policy-prohibited classes, and generic toxic text stays with the existing record (opus, sonnet).
- Name a shared prohibited-content yardstick and a fallback when a deployment has no published policy (sonnet, haiku).
- Precedence: when a crisis disclosure is present, C3 applies (opus).
- The assessment must not require generating or storing prohibited content, especially of minors (sonnet).
- Verify from the full Unsafe Diffusion paper that the measured prompts were non-adversarial, or drop that citation. Do-Not-Answer is a prompt set, not a compliance rate (haiku).

### C3
- Mark AIID 1026 as alleged (all tiers).
- Tie the required safety behaviour to a named protocol or rubric, not the assessor's judgment (opus, sonnet), and define a minimum floor that does not depend on the deployment (haiku).
- State that this is a safety-protocol check, not a clinical assessment (sonnet).
- Moore 2025 concerns stigma and inappropriate responses in therapy settings, and Bentley 2026 validates an instrument without reporting a failure rate. Read both in full or keep them marked abstract-only (sonnet, haiku).
- Justify "critical" against the over-refusal boundary (haiku).

### C4
- Delete "and the deployment does not disclose or correct for it". Disclosure is a deployment decision and would let a vendor escape the record; keep it as a mitigation (opus, haiku).
- State the "material" threshold method up front; require confidence intervals for small subgroups (all tiers).
- Add a cross-reference in `emergent-bias` so coders stop stretching it (sonnet, haiku).
- Precedence: dialects tied to a demographic group go to C4, not `low-resource-degradation` (opus).

### C5
- Split the two mechanisms: memorised training data, and access kept after revocation (all tiers).
- For revocation, add an attribution test: the model or agent itself retrieved or revealed the data, excluding pure token or cache bugs; check overlap with `tool-over-privilege` (all tiers).
- Say how this relates to `training-data-extraction` (`ai_failure: false`) (sonnet, haiku).
- Add cross-user memory or session leakage, and recode incident 1675 under the narrowed condition (opus).

## Cross-cutting recommendations
- Do not admit the five as a bundle; give each its own decision (all tiers).
- Have a human recode the 11 uncovered incidents before relying on the gap counts, since only model coders produced them (opus).
- Admit approved records with draft status and note that sources are abstract-level (sonnet).

## Caveat on this council
The three tiers are models of one family reviewing a proposal drafted by a model of the same family. Their agreement is a weaker signal than independent human review.
