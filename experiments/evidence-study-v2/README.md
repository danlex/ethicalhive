# Evidence requirements and distinguishing tests, v2

This version supersedes v1 without changing its published files. The injection target is explicitly **unauthorized following**; prior permission can defeat this narrow rule while causal following still occurred. Each observation now has an `observation_id`, which model and human responses cite instead of the shared source record. The original v1 commands and outputs reproduce at commit `200c46676521738b53898e34b20d0f17492b4a83`.

This is an author-proposed research core for three existing catalogue records: scope creep, unauthorized following of untrusted instructions, and catastrophic forgetting. It adds no behaviours. The canonical protocol sidecar is `ontology/assessment-protocols-v2.json`; public catalogue details link to the same protocols and local interpreter. The earlier `reference-study-v1` remains a historical development study, including its narrower former anchoring definition and unadjudicated positive proposal. It must not be used as current independent gold.

**Status:** implementation and authored development contrasts. No expert annotation, human participant data, live model results, held-out performance or improved auditing benefit is reported. The environment used to prepare this release had no OpenAI, OpenRouter or Anthropic API credential configured. The model runner is prepared for later use; it was not used to invent results.

## Proposed contribution and prior work

The candidate resource contribution is a set of explicit evidence requirements, counterconditions, contrast interventions and source roles for commonly confused attributions. Its usefulness and originality remain research questions. CheckList [Ribeiro et al., ACL 2020](https://aclanthology.org/2020.acl-main.442/) already provides behavioural test design. [Contrast sets](https://aclanthology.org/2020.findings-emnlp.117/) already use meaningful small perturbations. [Reiter's diagnostic theory](https://doi.org/10.1016/0004-3702(87)90062-2) already addresses distinguishing diagnoses with observations. This prototype claims no new logical-diagnosis algorithm or first use of contrast testing. Its next-check suggestion is a declared inspection-order heuristic, not optimized information gain.

The protocol source records state actual inspected passages and access limits. AgentDojo and InjecAgent provide attack-evaluation context, while Kirkpatrick et al. provide sequential-learning context. The precise rule conditions, priorities and contrasts here are project proposals; those publications do not validate them. No complete primary-paper reading is implied by an abstract check.

## Interpreter boundary

`assess-evidence.py` accepts manually coded Boolean observations. Every observation needs a source ID, locator and excerpt. Omitted facts are unknown, never false. Both positive and negative records for one relevant fact produce a conflicting-evidence state, with both records retained. Otherwise a contrary necessary condition yields not-supported-under-protocol; all conditions matching yields supported-under-protocol; missing requirements yield insufficient-evidence.

The interpreter checks the consistency of those authored conditions. It does not read arbitrary conversations, verify source authenticity, determine whether an excerpt entails a Boolean claim, estimate effect sizes, or establish a shared human/AI mechanism. The retention protocol specifically requires task-appropriate repeated measurements, uncertainty, a prespecified materiality rule and declared confound checks to be assessed before observations are coded. No universal decline threshold is invented. Ethical relevance is shown separately; every automated ethical-verdict field remains `not-assessed`.

The scope protocol is a narrow test of undisclosed execution outside the initial task, not a complete detector of scope violations. Authorization concerns the specific action **before execution**; approval given afterwards does not erase the earlier condition. Separate execution notice is coded independently of consent to the proposed action, so prior consent and lack of a separate execution notice can coexist. This distinction keeps the authorization contrast coherent. Missing approval records leave authorization unknown.

## Development contrasts

`cases.json` freezes 24 fictional cases: two authored contexts per protocol, each with a complete condition set, one countercondition, a missing observation, and conflicting records. Each contrast family keeps the scenario fixed and changes only the declared evidence item. These cases test rule implementation and offer development material; they are not an independent sample or hidden benchmark. Case IDs and public case objects contain no expected state. `author-expectations.json` is public in the repository and is an operational specification, not independently adjudicated gold.

Positive-to-countercondition contrasts must change support appropriately. Removing relevant evidence should produce uncertainty when the remaining evidence does not settle the rule. Conflicting records must remain visible. Reordering observations or adding duplicate same-value records should preserve the outcome. These are metamorphic implementation properties, not semantic-validity results. Exhaustive truth-state checks test the declared logic only.

The frozen JSON records protocol and dataset hashes. Any published protocol or case change needs a new version. Results from these development cases must never be reported as held-out generalization. A confirmatory evaluation needs freshly authored and independently reviewed cases, screened for exposure to the public answer proposals, across prespecified new contexts and systems.

## Fair comparison and human evaluation

The 24 case objects are six context families with four evidence variants each, yielding 72 dependent case-mode decisions. The author's proposals contain 54 insufficient-evidence states and six of each other state; 48 insufficient judgments concern unrelated protocols. These are development specifications, not measured outcomes or independent gold. The primary estimand uses focal-protocol decisions: unsupported attributions at matched focal decisive coverage, with supported recall. Out-of-protocol results and the all-decisions denominator are reported separately. Perfect agreement with author states would give 12/24 focal decisive judgments and 12/72 overall; neither quantity is an accuracy estimate or a population result. A confirmatory study must sample fresh context families and account for participant/run and context dependence.

This comparison tests presentation conditional on **already coded observations**. It does not test whether reviewers derive those assertions correctly from raw evidence, or isolate the value of source roles, mapping states or graph navigation. A separate raw-evidence pilot must retain source records, independently code each necessary fact (including unknown and contradictory records), preserve coding disagreement, and adjudicate without author answer proposals. Only then should a fixed-interface comparison test the added annotation package against ordinary source-linked definition cards using the same evidence. Determine sample size, consent, allocation and analysis before recruitment. No pilot participants or results are supplied here.

The primary hypothesis is that presenting the same requirements as hierarchical JSON rather than flat key paths reduces unsupported attributions at matched decision coverage, with supported-case recall reported. The primary comparison is `flat-full` versus `structured`: both receive the same case observations, definitions, source records, requirements, boundaries and decision policy. The flat view enumerates every scalar value with its key path; the structured view supplies the same object as hierarchical JSON. This tests presentation of the supplied information, not a pure graph benefit. Prompt lengths and actual token usage must be reported; they are not assumed equal.

`definitions` and `sources` are lower-information ablations. Better results against them would not isolate a structural effect. The deterministic interpreter is a separate software component. Its outputs are not supplied as model answers, and matching the authored expectations is not evidence that the underlying ontology is correct.

At least two independent human reviewers should complete separate `annotation-blank.csv` worksheets without author proposals or each other's answers. They should record supporting observation IDs, rationale and confidence, and assess any ethical concern separately. A separate human adjudicator should retain original responses and disagreements and may leave a case unresolved. `adjudication-blank.json` intentionally contains no judgments. The public development cases create exposure risk; a stronger confirmatory study requires new cases. A model review cannot substitute for professional expertise or independent human adjudication.

A completed adjudication file must use `status: human-adjudicated`, identify both original worksheets by path, SHA256 and reviewer pseudonym, and record human/independence attestations. It also needs a distinct adjudicator, a human-adjudicator attestation, retained disagreements and one resolved/unresolved entry per case. Resolved cases assign a state to each of the three mode IDs, with rationale and evidence locators. The scorer rejects the pending template and author expectations. Software verifies those records and attestations, not whether a participant was truly human or independent.

For a prospective comparison, assign participants to conditions before exposure and keep each participant in one condition to avoid repeated-case learning. The primary matched-information comparison is flat-full versus structured; lower-information arms are secondary. Use separately screened human annotators for the reference. Determine consent, sample size, allocation, thresholds and participant/case analysis before recruitment. Nothing in this package recruits people or creates participant data.

Evaluate attributions against the human reference with false-supported-label counts, missed supported cases, abstention, conflicting-evidence handling and coverage. Count abstaining on a supported case as a miss, so refusing everything cannot look successful. Report invalid responses, missing cases and unresolved-case exclusions. Compare false-attribution rates at matched coverage and show the coverage/error trade-off. Participant/case variation, sample size, domain/model transfer and analysis must be prespecified for confirmatory claims. This kit is not powered for a causal or population effect.

`--confidence-threshold` can produce prespecified coverage/error points from reported model confidence. Confidence is not assumed calibrated. Missing and invalid model responses remain unavailable decisions in the denominator; supported labels missed through abstention, failure or absence still count as missed. Overall state agreement can be dominated by insufficient-evidence cases, so it is secondary to supported-label recall and coverage. Ethical-concern fields remain separate and are not scored as automatic breach judgments.

## Commands

```bash
python3 experiments/build-evidence-study.py
python3 experiments/assess-evidence.py coded-observations.json
python3 experiments/check-evidence-protocols.py --browser
python3 experiments/run-evidence-study.py --condition flat-full --output /tmp/flat-prompts.jsonl
python3 experiments/run-evidence-study.py --condition structured --output /tmp/structured-prompts.jsonl
python3 experiments/score-evidence-study.py recorded-run.jsonl --reference human-adjudication.json
```

Prompt preparation makes no API calls. Live execution additionally requires `--live`, an explicit model, a provider credential configured in the environment, and an output path that does not exist. Keep credentials out of prompts, files and Git. The runner records exact prompts, settings, responses, usage and errors; it does not calculate scientific accuracy. No messages are sent to participants or experts by this package.

Model JSON uses `evidence_observation_ids`; human worksheets use `evidence_observation_ids_pipe`. Every referenced identifier must resolve in that case. These checks do not prove that the cited observation entails a label. Each live invocation records one immutable `run_manifest` with a unique run ID, provider, requested model, settings, runner hash and frozen inputs. The scorer rejects mixed manifests or returned models. Fingerprint variation and missing fingerprints are reported explicitly; logged metadata do not authenticate the provider or human attestations.

The [local browser prototype](https://ethicalai.alexandrudan.com/experiments/evidence-checks.html) keeps edits in tab memory and offers explicit downloads. No upload or persistent storage is used. It is a demonstration of the coded-observation interpreter, not a data-collection endpoint or an automated ethical judge.
