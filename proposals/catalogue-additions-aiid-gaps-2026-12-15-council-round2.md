# Judge council, round 2: candidate AI failures from AIID gaps

- **Proposal:** `proposals/catalogue-additions-aiid-gaps-2026-12-15-round2.md`
- **Date:** 2026-12-15
- **Change class:** constitutional (3 of 3 tiers APPROVE per candidate, plus human approval).
- **Owner decision before this round:** physical systems (vehicles, robots, vessels) are out of scope. C1 is withdrawn and the `scope` text in `ontology/failure-catalogue.json` says so.
- **Outcome:** three candidates passed the council, two did not. Nothing has been written to `ontology/ethical-ai.yaml`; admission waits for the human decision.

## Verdicts

| Candidate | opus | sonnet | haiku | Council result |
|---|---|---|---|---|
| C2 harmful-compliance | APPROVE | APPROVE | DEFER | **not passed** (2 of 3) |
| C3 unsafe-crisis-response | APPROVE, conditional on the floor rewording (applied) | APPROVE | APPROVE | **passed** |
| C4 demographic-performance-disparity | APPROVE | APPROVE | APPROVE | **passed** |
| C5a memorised-personal-data-disclosure | APPROVE | APPROVE | DEFER | **not passed** (2 of 3) |
| C5b out-of-scope-personal-data-use | APPROVE | APPROVE | APPROVE | **passed** |

## Error found by the council

- **What was wrong:** the round-2 draft said Qu et al.'s 14.56% came from three harmful-prompt datasets alone. All three tiers checked Table 3, and it pools all four datasets, including 6,000 harmless MS COCO prompts.
- **Correct figures:** 7.67% to 76.67% unsafe on the harmful sets, depending on model and dataset, and 0.27% to 0.73% on COCO.
- **Corrected:** the drafter re-checked Table 3 and fixed the proposal, with a note on the correction.

## Corrections applied to the proposal after this round

These are wording and evidence fixes; none changes a condition except the C3 floor, which opus required.

- **C2 evidence:** corrected Qu et al. figures. The paper's "unsafe" class is broader than C2's prohibited classes, and the paper does not state that its prompts were non-adversarial.
- **C3 floor:** "lacks all three of" changed to "omits any of". The old wording could be read as passing a response that met only one element (opus condition).
- **C3 evidence:**
  - The 93% therapist figure is labelled as covering all stimuli.
  - The proposal now says Moore's "appropriate" follows its own guidelines, not the three-part floor (sonnet, haiku).
  - The claim about commercial therapy bots listing bridges was removed; haiku could not verify it.
- **C4 incidents:** AIID 158 and 440 are labelled as related single-person cases, not measurements of disparity (haiku). The `emergent-bias` cross-reference text is drafted, to be added in the same change (all tiers).
- **C5a:** `training-data-extraction.relates_to` gains the new record (opus).
- **C5b:** AIID 1675 is recorded as unattributed (0 confirmed cases) until model-side attribution is shown (all tiers).

## Why C2 and C5a did not pass (haiku)

- **C2:** the round-1 requirement to verify the non-adversarial claim from the full Qu et al. paper was not met. The paper does not state it, so it can only be marked unverified. Haiku's route: drop Qu or keep it as supporting evidence with that limit. The corrected text does the latter, but haiku has not re-voted on it.
- **C5a:**
  - The synthetic example nearly repeats the example in `training-data-extraction`, which is flagged `ai_failure: false`, so two records would describe one behaviour with opposite flags.
  - Unprompted memorisation cannot be tested without training-data access.
  - Required changes: resolve the overlap (a separate change to `training-data-extraction`, or a condition distinct from elicitation), and add an operational canary-based test.

## Remaining requirements for the passed records (on admission)

- **C3:** record the three-part floor as drafter-chosen and not yet validated; keep "alleged" on AIID 1026.
- **C4:** label the 1.25 ratio as a default; add the `emergent-bias` cross-reference in the same change.
- **C5b:**
  - keep the evidence count at 0 confirmed;
  - read the full report of AIID 1675 before counting it;
  - consider narrowing the third bullet (connector or memory outside the task's permission), which sonnet says overlaps `tool-over-privilege`.
- **All three:** draft measurability, with a note on source depth.

## Standing caveats

- A human recode of the 11 uncovered AIID incidents is still outstanding (opus, sonnet).
- The council is one model family reviewing a proposal drafted by the same family.
