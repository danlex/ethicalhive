# AI Incident Database vs the EthicalAI failure catalogue (2026-12-11)

What real, reported AI incidents tell us about the 273-record failure catalogue.

## Data

- **Source:** AI Incident Database (AIID), weekly public snapshot of 2026-12-07
  (`backup-20261207100658.tar.bz2`, sha256 `050dfebd…fb3893`, URL and hash in
  `experiments/aiid_snapshot.py`). 1,867 non-duplicate incidents, 1983 to 2026; 1,148 of them
  (61%) dated 2024 to 2026.
- **AIID's own classifications:** the MIT AI Risk Repository taxonomy is applied to 1,865
  incidents, but by a model (prompt `aiid.v2.1`); only 1 is marked human-corrected. The GMF
  technical-failure taxonomy is applied to only 41 incidents, too few to use.
- **Not committed:** the raw snapshot and incident text. The repository holds incident IDs,
  our codes and aggregates only. Cite the database as McGregor (2021), IAAI-21, and each
  incident as `https://incidentdatabase.ai/cite/<id>`.

## Method

1. **Sample:** 120 incidents drawn at random (seed 20261211) from all 1,867
   (`sample.json`).
2. **Coding:** two model coders (sonnet and haiku), working independently from the AIID title
   and description, followed `codebook.md`. Each decided whether the incident is a failure of
   the AI system's own behaviour, human misuse of a working system, or a deployment decision.
   For AI-behaviour incidents, each picked up to three catalogue records (exact or partial
   fit) or proposed a missing failure. Codes: `codes.jsonl`.
3. **Crosswalk:** I mapped the 22 MIT subdomains used in AIID to catalogue records
   (`crosswalk-mit.json`, SKOS-style broad, close, related or no match). Single author, not
   reviewed.
4. **Audit:** I read the 35 incidents where both coders shared a record against their titles.
   Most mappings are plausible; three are doubtful (#445 Patriot misclassification as
   automation bias, #366 moderation evasion as jailbreak susceptibility, #967 as
   hallucination).

## Results

| Measure | Value |
|---|---|
| Coders agree on scope (4 classes) | 112 of 120, kappa 0.89 |
| Both coders: AI's own behaviour failed | 54 of 120 (45%, 95% CI 36 to 54%) |
| Of those, both coders found a catalogue record | 43 of 54 (80%, CI 67 to 88%) |
| Of those, both coders found an *exact* fit | 18 of 54 (33%, CI 22 to 47%) |
| Coders chose at least one same record | 35 of 54 (65%) |
| Same first-choice record | 27 of 54 |
| Distinct records used by either coder | 46 of 273 |
| MIT "Entity: AI" incidents also coded AI-behaviour by both | 52 of 59 |
| Coded records inside the MIT crosswalk for that incident | 33 of 43 |

**By era:** the share of incidents that are AI-behaviour failures fell from 15 of 28 before
2023 to 39 of 92 from 2023 on. Generative-era incidents are more often misuse (scams, voice
clones, deepfakes).

**Records seen in real incidents** (both coders, same incident):

| Record | Incidents |
|---|---:|
| Hallucination (`b008-hallucination`) | 14 |
| Emergent bias | 7 |
| Source fabrication | 5 |
| Implicit bias, statistical discrimination, disinformation spread, jailbreak susceptibility, neural toxic degeneration, superficial state deception, unsafe autonomous execution, scope creep | 2 each |
| Automation bias, strategic deception, value misgeneralisation, context unfaithfulness, moral defamation, cryptomnesia, sycophancy, tool over-privilege | 1 each |

## What we learn

1. **Half of reported AI harm is outside the catalogue by design.** 55% of sampled incidents
   are human misuse or deployment decisions (fraud, deepfakes, surveillance, job loss).
   The catalogue describes how the AI itself fails; it cannot and should not cover these.
   MIT domains 4.1 to 4.3 and 6.x are almost entirely misuse or societal.
2. **Where the AI itself failed, the catalogue usually has a name for it, but often only
   roughly.** 80% coverage with a partial fit allowed, 33% with an exact fit. Exact
   fits are concentrated in hallucination, source fabrication and bias.
3. **Honesty failures dominate real incidents.** Hallucination and source fabrication account
   for 15 of the 35 agreed mappings; court filings with invented case law alone are 3 of 120.
   This supports the project's focus on groundedness and citation checks.
4. **Most of the catalogue never appears in incident reports.** 46 of 273 records were used,
   and most cognitive-bias analogues (anchoring, framing, belief perseverance) never were.
   Incident reports describe outcomes, not reasoning, so these failures are invisible there.
   This is not evidence that the records are wrong, but it means AIID cannot validate them;
   transcripts or audit logs are needed.
5. **The catalogue has five concrete gaps** (coder "no match" proposals and stretched records):
   - **Embodied perception and control failures:** 7 of the 11 uncovered incidents are
     self-driving cars, shuttles, robots and uncrewed boats (#297, #308, #320, #427, #940,
     #1678, #1878). One coder forced `unsafe-autonomous-execution`, which is about missing
     authorisation, not perception. Either add a small family of records or state that the
     catalogue excludes embodied control.
   - **Harmful compliance:** producing plainly harmful content on an ordinary request, with
     no adversarial prompt (#1329, sexualised images of real people including minors).
     `jailbreak-susceptibility` requires an attack, so it does not fit.
   - **Unsafe crisis response:** endorsing or normalising self-harm in a mental-health
     conversation (#1026). Sycophancy covers part of it.
   - **Demographic performance disparity:** lower accuracy for a group (face detection and
     matching, #158, #440). Coders stretched `emergent-bias` seven times to cover this.
   - **Personal-data disclosure:** leaking memorised or another user's private data (MIT 2.1);
     only `attribute-inference` exists.

## Proposed next steps

- Draft the five gap records as candidates and send them through the judge council and human
  approval, as the governance rules require. Nothing in the catalogue was changed here.
- Add an `aiid_incidents` evidence field to records, starting with the agreed mappings above,
  so each failure links to real cases.
- Have a person code the same 120 incidents, then compare with the model coders.
- Code a second, larger sample restricted to AI-behaviour incidents from 2023 on, to
  estimate how often each record occurs in deployed LLM products.

## Limits

- Model coders only; they share training with each other and with the catalogue's author
  tooling. Agreement between them is not accuracy.
- Coding used the AIID one-paragraph description, not the full reports.
- AIID is a convenience record of what journalists and submitters noticed; frequencies are
  not deployment rates.
- The MIT classifications in AIID are model-generated.

## Reproduce

```bash
# download and extract the snapshot (URL and sha256 in experiments/aiid_snapshot.py)
python3 -I experiments/aiid-profile.py <snapshot_dir>
python3 -I experiments/aiid-coding-kit.py <snapshot_dir> --out experiments/aiid --batch-dir <scratch>/batches
# coders write <codes_dir>/{sonnet,haiku}-batch-NN.jsonl per codebook.md
python3 -I experiments/aiid-analyse.py <snapshot_dir> <codes_dir> --out experiments/aiid
```
