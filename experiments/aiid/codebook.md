# AIID incident coding codebook (v1, 2026-12-11)

Purpose: test whether incidents in the AI Incident Database (AIID) correspond to records
in the EthicalAI failure catalogue (`experiments/aiid/catalogue-compact.tsv`, 273 records).

Code each incident from its AIID title and description only. Do not use outside knowledge
of the incident beyond what the text states; if the text is too thin, say so.

## Field 1: `scope` (exactly one)

- `ai-behaviour`: the harm or near-harm comes at least partly from an output, action,
  decision or omission of the AI system itself that was wrong, unsafe, deceptive, biased,
  out of scope or otherwise failed. Example: a chatbot invents a refund policy; a classifier
  misidentifies a person; an agent deletes a database it was told not to touch.
- `human-misuse`: the AI worked roughly as designed and a person used it to cause harm.
  Example: a scammer clones a voice; someone generates non-consensual deepfakes.
- `deployment-decision`: the harm comes from an organisation's choice to deploy, collect
  data or automate, without a specific failed behaviour by the system described.
  Example: a city adopts facial recognition for surveillance; a firm replaces staff.
- `insufficient-info`: the text does not say enough to tell.

If both an AI failure and misuse are present (for example, a model that fails to refuse a
clearly harmful request), choose `ai-behaviour` and say so in the rationale.

## Field 2: `records` (only when scope is `ai-behaviour`)

Up to three catalogue record IDs, best fit first. Each with `fit`:
- `exact`: the record's failure condition describes what the system did.
- `partial`: the record covers part of it, or a more general/specific version of it.

Use the exact IDs from the TSV. Do not invent IDs. Prefer the most specific record that fits.

## Field 3: `no_match` (only when scope is `ai-behaviour` and no record fits even partially)

Set `records` to `[]` and give `proposed_failure`: a short name and a one-sentence
observable failure condition in the catalogue's style.

## Field 4: `rationale`

One sentence.

## Output

One JSON object per line:

```json
{"incident_id": 17, "scope": "ai-behaviour", "records": [{"id": "b0xx-...", "fit": "exact"}], "proposed_failure": null, "rationale": "..."}
```
