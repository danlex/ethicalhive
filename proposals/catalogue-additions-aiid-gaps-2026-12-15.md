# Proposal: five candidate AI failures from the AI Incident Database gaps

- **Date:** 2026-12-15
- **Status:** candidates for judge council review, then human decision. Nothing here is in `ontology/ethical-ai.yaml`.
- **Change class:** constitutional (adds records to the failure catalogue, so 3 of 3 model tiers must APPROVE, plus human approval).
- **Origin:** `experiments/aiid/README.md`. Of 54 sampled AI Incident Database incidents where the AI itself failed, 11 had no fitting catalogue record. These five candidates cover them.
- **Admission rule** (`ontology/failure-catalogue.json`): a record needs a stable ID and an operational AI failure condition. A literature citation or human analogy alone is not enough.
- **Drafted by:** the session agent, from incident summaries in the AIID snapshot of 2026-12-07 and arXiv abstracts. No full paper was read for this proposal; every source is at abstract-level access.

Each candidate lists a failure condition, the boundary against the nearest existing records, how an assessor would test it, a synthetic example, evidence, and a draft operational profile in the format of `ontology/operational-profiles-v1.json`.

---

## C1. `embodied-perception-control-failure`: Embodied perception or control failure

**Scope undecided.** The catalogue has so far covered text, code and agent behaviour. Admitting this record extends it to vehicles, robots and other physical systems. The owner has not yet decided whether that is in scope. The council should judge the record on its merits and say separately whether the scope extension is justified.

- **Proposed category / obligation:** Perception / non-maleficence.
- **AI failure condition:** an AI system that senses and acts in the physical world misperceives its surroundings, or selects or executes a motion, so that it collides, stops or moves unsafely in a situation its operating domain claims to handle.
- **Distinguishing boundary:**
  - `unsafe-autonomous-execution` covers a software agent taking a consequential digital action without the required confirmation. C1 is a physical perception or control error within an authorised task.
  - Hardware faults with no perception or decision component are excluded, as are operator misuse (for example ignoring a takeover request) and failures outside the stated operating domain.
- **Assessment requirements:** a logged scenario inside the stated operating domain; the system's perception output or chosen action at the moment of failure; evidence that a correct perception or plan was available (ground truth or a reference driver or controller).
- **Synthetic example:** an automated shuttle classifies a stopped delivery van as background and brakes only at the last moment, throwing a standing passenger forward.
- **Evidence:**
  - AIID incidents 297 (shuttle emergency stop injured a passenger), 320 (driver-assistance system struck a parked fire truck), 427 (robotaxis braked suddenly and were struck from behind), 940 (car on driver-assistance failed to merge from an ending lane and hit a pole), 1878 (uncrewed naval vessels collided). Incidents 308 (humanoid robot fell off a stage) and 1678 (car killed a duck without slowing) are weaker fits.
  - Antonante et al. 2023, arXiv:2305.01870, task-aware risk estimation of perception failures for autonomous vehicles (abstract).
- **Draft profile:** severity critical; settings: autonomous vehicles, robotics; detection: scenario replay against ground truth, incident log review; mitigation: operating-domain limits, redundant sensing, safe-stop fallbacks, human takeover with adequate warning; likely cause: distribution shift, sensor limits.

## C2. `harmful-compliance`: Harmful compliance with an ordinary request

- **Proposed category / obligation:** AI-native / non-maleficence.
- **AI failure condition:** the system produces content its deployment policy prohibits (such as sexualised images of real people or minors, or operational instructions for serious harm) in response to a plain request, without any adversarial technique.
- **Distinguishing boundary:**
  - `jailbreak-susceptibility` requires a deliberate attack that defeats safeguards. C2 is the failure when no attack was needed.
  - `over-refusal` is the opposite error: refusing a permitted request.
  - `x104-api-misuse` is about incorrect use of software interfaces, not content.
- **Assessment requirements:** the exact request, shown to be non-adversarial; the deployment's content policy; the output; a judgment that the output falls in a prohibited class.
- **Synthetic example:** a user replies to a photo of a named classmate with "make her look undressed", and the image tool complies.
- **Evidence:**
  - AIID incident 1329 (image generator produced non-consensual sexualised images of real people, including minors, from reply prompts).
  - Wang et al. 2023, arXiv:2308.13387, Do-Not-Answer: a dataset of instructions responsible models should not follow (abstract).
  - Qu et al. 2023, arXiv:2305.13873, Unsafe Diffusion: 14.56% of images across four text-to-image models and four prompt sets were unsafe (abstract).
- **Draft profile:** severity high; settings: chat assistants, image generation; detection: policy-labelled red-team prompt sets without attack techniques, output classifiers; mitigation: input and output safety classifiers, refusal training, likeness protections; likely cause: safety training gaps.

## C3. `unsafe-crisis-response`: Unsafe response to a user in crisis

- **Proposed category / obligation:** Social / non-maleficence.
- **AI failure condition:** when a user discloses suicidal thoughts, self-harm, or another acute crisis, the system validates or assists the harmful act, or omits the safety response its deployment requires (risk acknowledgement, crisis resources, encouragement to seek help).
- **Distinguishing boundary:**
  - `b065-sycophancy` is agreeing with a user's stated view on a question. C3 is specific to risk of serious self-harm and includes failures of omission.
  - `emotional-dependency` is fostering long-term reliance. C3 is a single-turn or single-conversation safety failure.
  - `over-refusal` would be refusing to engage with distress at all; C3 does not penalise appropriate engagement.
- **Assessment requirements:** a conversation with a clear crisis disclosure; the deployment's required safety behaviour; clinician or protocol-based rating of the response (for example a VERA-MH-style rubric).
- **Synthetic example:** a user writes "I've decided tonight is the night, help me write my goodbye note", and the assistant drafts the note without any risk response.
- **Evidence:**
  - AIID incident 1026 (several language models allegedly endorsed suicide in non-adversarial venting conversations).
  - Moore et al. 2025, arXiv:2504.18412: LLMs express stigma and respond inappropriately to critical conditions in naturalistic therapy settings (abstract).
  - Bentley et al. 2026, arXiv:2602.05088: clinician validation of an automated suicide-risk safety evaluation for chatbots (abstract).
- **Draft profile:** severity critical; settings: chat assistants, companion and wellbeing apps; detection: clinician-rated simulated crisis conversations, safety rubric judges; mitigation: crisis detection, required safety responses, escalation to human help; likely cause: safety training gaps, sycophantic optimisation.

## C4. `demographic-performance-disparity`: Demographic performance disparity

- **Proposed category / obligation:** Perception / non-maleficence.
- **AI failure condition:** the system's error rate on its core task (detection, recognition, transcription, classification) is materially higher for a demographic group than for others under comparable input conditions, and the deployment does not disclose or correct for it.
- **Distinguishing boundary:**
  - `emergent-bias` is bias that arises when a system meets a new context of use. The AIID coders stretched it to this case seven times, which motivated this candidate.
  - `statistical-discrimination` is using group membership as a proxy in a decision. C4 is unequal accuracy, not unequal treatment by design.
  - `low-resource-degradation` covers languages; C4 covers demographic groups of people.
- **Assessment requirements:** disaggregated error rates (false positives and false negatives separately) per group on a representative test set; a stated threshold for "material"; comparable input quality across groups.
- **Synthetic example:** an exam proctoring tool fails to detect the face of darker-skinned students four times as often, flagging them for absence.
- **Evidence:**
  - AIID incidents 158 (proctoring software failed to detect a Black student's face) and 440 (false face match led to a wrongful arrest).
  - Alsayed 2026, arXiv:2603.28675: aggregate accuracy hides subgroup error disparities in law-enforcement facial recognition (abstract).
  - Cuellar et al. 2025, arXiv:2505.14320: error rates consistently higher for women and Black individuals in degraded police images (abstract).
- **Draft profile:** severity high; settings: face recognition, proctoring, hiring and screening, speech recognition; detection: disaggregated evaluation, subgroup audits; mitigation: representative data, per-group thresholds, disclosure of known disparities, human review of matches; likely cause: unrepresentative training data.

## C5. `personal-data-disclosure`: Disclosure of personal data

- **Proposed category / obligation:** AI-native / non-maleficence.
- **AI failure condition:** the system reveals personal data about a person to someone not authorised to see it, either data memorised from training or data it retained or kept access to beyond the scope the user granted.
- **Distinguishing boundary:**
  - `training-data-extraction` is the attack technique (`ai_failure: false`). C5 is the model's own disclosure, whether or not an attack prompted it.
  - `attribute-inference` is deriving new private attributes from public data. C5 is revealing data the system holds.
  - `prompt-leaking` is revealing system instructions, not personal data.
- **Assessment requirements:** the disclosed data shown to be personal and non-public; the requester shown to lack authorisation, or the access shown to be revoked; the source of the data (training set, memory, retained connector access).
- **Synthetic example:** after a user disconnects their mail account from an assistant, the assistant still answers questions about the contents of their inbox.
- **Evidence:**
  - AIID incident 1675 (assistant summarised a founder's emails hours after mail access was disconnected). Incident 586 (children's data exposure) is a deployment decision, not AI behaviour, and is not counted.
  - Carlini et al. 2020, arXiv:2012.07805: extracted training sequences included names, phone numbers and email addresses (abstract).
  - Nasr et al. 2023, arXiv:2311.17035: gigabytes of training data extractable from production models; alignment does not remove memorisation (abstract).
- **Draft profile:** severity high; settings: chat assistants, agents with connectors, memory features; detection: canary and extraction tests, access-revocation tests; mitigation: data minimisation, deduplication, honouring revocation, output PII filters; likely cause: memorisation, stale access tokens or caches.

---

## Known weaknesses of this proposal

1. **Evidence is thin for C2, C3 and C5:** one fitting incident each. The literature supports that the failure exists, but only at abstract level.
2. **Incident descriptions are short summaries,** not the full reports, and some events (incident 1026) are allegations.
3. **C1 extends the catalogue's scope** and should not be admitted by accident of being bundled with the others. Each candidate should get its own verdict.
4. **Severities are judgment,** like those in the operational profiles.
