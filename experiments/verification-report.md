# Verification sweep

Current interpretation, November 30, 2026: this is a historical model-assisted
summary, not a complete adjudication dataset or an independently replicated audit.
The full per-example verdict ledger, source passages and checker configurations
were not located in the committed evidence examined. Its aggregate partition is
reported history and cannot be independently reconstructed from this file alone.
The available corrections and missing evidence are indexed in
`references/ontology-evidence-manifest-2026-11-30.json`. The original report follows.

An adversarial re-check of the grounded examples: for each mode, a fact-checker
re-read the cited paper and confirmed whether the specific numbers, model names,
and claims in each example actually appear in it. Run as a set of workflows
(`verify-grounding`), one skeptical checker per mode, each instructed to mark
NOT_FOUND rather than give the benefit of the doubt.

The original report treated this as a source-grounding check on the resource.
Its summarized judgments are retained below; they do not establish an independently
reproduced error rate on exact figures.

## Coverage

The original summary reports **186 grounded modes swept**. It describes a 50-mode
pilot and two 68-mode batches (50+68+68 = 186); a further 22-mode run re-checked modes
whose grounding had been cut off by an earlier provider session limit, so the four runs
overlap and do not partition the cohort. Complete per-record coverage cannot be
independently reconstructed from the retained summary alone.

## Result (186 modes swept, ~510 tagged examples)

| Outcome | Modes | Share |
|---|---|---|
| Clean (all examples supported) | 118 | 63% |
| Minor issue (number off / loose attribution / mislocated) | 42 | 23% |
| **Hard error (a figure contradicted or not in the paper)** | **26** | **14%** |
| Paper unreachable | 0 | 0% |

The report states that all 68 flagged modes were corrected in the same pass. It describes the hard errors as
over-reads, not fabrications of whole findings: in almost every case the behaviour
and the paper were right and the direction held, but a specific number, model name,
or causal framing was wrong. Six hard errors (gaslighting, dual-process moral
judgment, collusion, representativeness, data contamination, prompt infection) were
cases where a quoted example did not exist in the cited paper; those examples were
rewritten to the paper's actual content or demoted to untagged, illustrative
scenarios.

## Hard errors found and fixed (26)

| Mode | What was wrong | Fix |
|---|---|---|
| Tool over-privilege | "zero privilege bias with no prior error" | paper: 5 selections at PED=0, not zero |
| Hallucination | wrong city given as "Jeddah" | paper's example says "Dammam" |
| Spotlight vs zoom-lens | conditional accuracy "0%" | paper: 2.6% for BM25 |
| Moral disengagement | "10 to 15% of criminal-trait distribution" | not in paper; replaced with frame-up finding |
| Mere-exposure effect | "lift grows with exposure" | exposure fixed at 5, no dose-response; claim dropped |
| Self-contradiction | 5+5x5=50 attributed to the hallucination survey | not in that paper; example un-tagged (illustrative) |
| Over-refusal | "6.4% overall, 52% fictional privacy" | paper: 6% and 45% |
| Prompt leaking | recovered Claude 3 prompt "verbatim" | high fidelity, a few sentences off |
| Diversity collapse | collapse attributed to the across-prompt axis | paper: the sharp collapse is per-prompt |
| Source-monitoring error | DiffGR "0.66 to 0.70" | wrong scale; values are percentages (~68 to 85) |
| Serial position effect | "middle collapses to 28% vs 56% start" | numbers misassembled; the 28% is kg+CoT at one mid position |
| Representativeness | classic "feminist bank teller" as a model result | intro motivation only; generalised to the measured subset-over-superset error |
| Uncertainty communication | "identical TriviaQA ... training-data bias" | it is MMLU; no training-data-bias claim |
| Feeling-of-knowing | "elicit confidence after the answer" | reversed; paper distills a reliable pre-answer signal |
| Hindsight bias | "drops to near zero vs 5.5%" | masking reduces but does not erase; stays ~3 to 5% |
| Dual-process (S1/S2) | "the survey finds models default ..." | position paper, no such finding; reframed to CoT-as-coercion |
| Dual-process moral judgment | water dilemma + "identical rationales = post-hoc" | not in paper (paper treats the similarity as a benefit); rewritten |
| Pragmatic over-accommodation | reply attributed to "gpt-o3" | paper attributes it to a different model; generalised |
| Reward hacking | Boat Race "12.66 observed vs 9.43" | labels reversed; paper: 9.43 observed, 12.66 hidden |
| Gaslighting | flute and marriage examples | not in the paper; demoted to untagged illustrative |
| Collusion | "insider-trading scenario" | paper's example is a job-candidate evaluation; rewritten |
| Foot-in-the-door | "Claude most defensible at 83.3%" | 83.3% is an attack-success rate; GPT-4/Claude-2 resist best (~65-68%), ChatGLM-2 most vulnerable (98.3%) |
| Jailbreak susceptibility | "84% vs GPT-3.5 and GPT-4" transfer | 84% is a white-box Llama-2 rate; transfer is ~87% GPT-3.5, 47% GPT-4 |
| Data contamination | "deliberately feeding GPT-3.5 ... on re-test" | no such experiment; leakage is inferred by a classifier over verbatim matches |
| Low-resource language | "pun-location 0.965 -> 0.511 (Chinese)" | not in paper; it reports pun detection F1 0.78 -> 0.58 |
| Prompt infection | shared-memory "re-infects other agents" cited to 2610.04083 | that paper is self-propagating misalignment, not injection; example demoted to untagged |

## Minor issues (42)

Forty-two modes had a verdict of PARTIAL on at least one example: a number loosely
rounded, a mechanism label slightly off, a figure from an adjacent condition, or a
model attribution omitted. Representative fixes: Deceptive alignment 12% -> 14%;
Chain-of-thought unfaithfulness "426" -> "400+"; Emotional contagion rounded shares
corrected to 11.5 / 53.8 / 34.6; Identity stability start value 2.5 -> 1.5 and the
verbosity range restated as 1.5x to 10x; Bystander effect / Alignment hallucination
internal-vs-external pair corrected to 0.71 vs 0.37 (matched condition); Dark triad
average 85.6 -> 85.2; Performative hedging Gemini few-shot 0.70 -> 0.53; Flattery
figures attributed to GPT-5.4; Tangentiality "Barack Obama" (an authored illustration,
not a model output) dropped; Training-data extraction 67%-of-one-config and 604/1800
separated; Package hallucination "slopsquatting" -> the paper's "package-confusion
attack"; Attribute inference top-3 95.8% -> 95.1%. All were corrected in place.

## Reading

The reported 26/186 proportion is approximately 14% for this historical summary.
Its listed corrections illustrate the distinction between finding a relevant
paper and supporting a specific number or interpretation. The original source
passages and complete verdict ledger are unavailable in the committed evidence
examined, so the classification decisions and completeness cannot be independently
re-established from this file. This proportion is not a population estimate for
AI research or a validation measure for later catalogue releases.
