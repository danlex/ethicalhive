# Sources we do not have yet (2026-12-11)

What the project cites or should read but has not obtained in full. Three groups: papers not yet in the repo or Drive, originals the PDF reviews could not reach, and patents (none tracked until now).

Checked against `main` at 59524ab (1,636 distinct arXiv IDs in `references/`, `ontology/`, `paper/`, `docs/behaviours.json`). Patent titles, status and priority dates were read from Google Patents on 2026-12-11 unless marked *[snippet only]*.

## 1. Papers not yet in the repo or Drive

All 30 arXiv items in `references/reading-list-2026-11-18.md` are still absent from the catalogue and the PDF reviews. The five that matter most for the papers:

| Source | Needed for |
|---|---|
| Roy et al., *PReMISE: Policy Rubrics as Measurement Specifications for LLM Judges*, [2605.30803](https://arxiv.org/abs/2605.30803) | Closest prior work to the contracts paper (`paper/benchmark-paper.md`). A reviewer will ask how it differs. |
| Chen et al., *Graph-Structured Rubrics*, [2608.12097](https://arxiv.org/abs/2608.12097) | Same: rubric composition compared with our clause families and verdict rule. |
| Lim et al., *Reliable to Expressive: Rubric-Following Safety Judges*, [2606.09165](https://arxiv.org/abs/2606.09165) | Severity calibration, the open problem in the contracts paper (7 of 8 REVISE cases got BLOCK). |
| Verga et al., *Replacing Judges with Juries*, [2404.18796](https://arxiv.org/abs/2404.18796) | Evidence for the three-tier judge council. |
| Mao et al., *Persistent Sycophancy in Self-Improving Personal Agents*, [2607.10526](https://arxiv.org/abs/2607.10526) | Risk in the fast learning loop: `recent-overrides.md` is user-written memory read back as context. |

Not yet in the repo (other sources):

- Parasuraman & Manzey, *Complacency and Bias in Human Use of Automation*, Human Factors 52(3), 2010, [doi:10.1177/0018720810376055](https://doi.org/10.1177/0018720810376055). Paywalled (SAGE). This is the standard automation-bias review, and the catalogue's automation-bias entries cite later work but not this one.
- Floridi, *The Ethics of Artificial Intelligence*, OUP 2023 (book). Only Floridi's 2019 editor letter is read.

Already covered, no action needed: Kahneman, Sibony and Sunstein, *Noise* (2021) and Kahneman (2011) are cited in the PDF reviews.

## 2. Originals the PDF reviews could not reach

The 367 records in `references/pdf-reviews/` have 324 full reads and 42 verified duplicates. Of 459 access-limit notes, most are about raw data or code that was "available on request" and was not requested. That data does not block the catalogue. The gaps below are text the reviews wanted and could not get, usually because the publisher returned 403:

| Review | Source | What is missing |
|---|---|---|
| 0240 | Douer & Meyer, *Theoretical, Measured and Subjective Responsibility in Aided Decision Making* (2020; arXiv [1904.13086](https://arxiv.org/abs/1904.13086)) | The final 37-page journal version (2021). Publisher returned 403, so only the arXiv manuscript was read. |
| 0269 | Chopra, *The Architecture of Moral Responsibility* (Philosophy & Technology 2026, [doi:10.1007/s13347-026-01165-7](https://doi.org/10.1007/s13347-026-01165-7)) | The book under review was not available. Wolf's book and Watson's chapter were also not read. |
| 0272 | Jovchevski & Buijsman, *What is Wrong With Automation Bias?* (2026, [doi:10.1007/s13347-026-01090-9](https://doi.org/10.1007/s13347-026-01090-9)) | The underlying review it critiques (abstract only) and the unpublished Grauwde manuscript. |
| 0199 | Biller-Andorno & Ferrario, *AI support for ethical decision-making around resuscitation* (medRxiv 2020) | The published journal article and figures. medRxiv and BMJ returned 403. |
| 0198 | Yousef et al., *AI in ophthalmology: trust, bias, and responsibility* (Front. Ophthalmol. 2026) | Questionnaire contents not retrieved. |
| 0250 | Ladak & Wilks, *Robots, Chatbots, Self-Driving Cars* (2025) | ACM version and AsPredicted preregistration (403). |
| 0254 | Nijssen & Müller, *Can you count on a calculator?* (HCI 2023) | Publisher full text and supplement (403). |
| 0265 | Edwards & Edwards, *Does the Correspondence Bias Apply to Social Robots?* (2022) | The Bartneck original it relies on. |

University library access or an author email would close most of these. Ask for the Douer & Meyer final version first: it has the most claims resting on it.

## 3. Patents (new: not tracked anywhere in the repo before)

EthicalHive is MIT-licensed and advisory. These filings are prior art to position the papers against, not a legal opinion. A *Pending* application's claims can change.

| Patent | Title | Status / priority | Overlap with EthicalHive |
|---|---|---|---|
| [US12645945B1](https://patents.google.com/patent/US12645945B1/en) (Intuit Inc) | Multi-tiered hierarchical language model judging system for efficient and accurate model evaluation | Active, priority 2025-07-31 | Judges escalate from smaller to larger models on low confidence. Our council runs three tiers in parallel and requires agreement, so the mechanism is different. |
| [US20250238629A1](https://patents.google.com/patent/US20250238629A1/en) | Language model hallucination detection | Granted, priority 2024-01-21 | Black-box hallucination detection from inputs and outputs. Overlaps the Groundedness check. |
| [US20250378472A1](https://patents.google.com/patent/US20250378472A1/en) | Large language model operations | Pending, priority 2024-06-11 | Compares an output with the source the model itself cites. Overlaps source-fabrication checks. |
| [US12073180B2](https://patents.google.com/patent/US12073180B2/en) (Unlikely Artificial Intelligence Ltd) | Computer implemented methods for the automated analysis or use of data, including use of a large language model | Active, priority 2021-08-24 | Fact-checking LLM output against a structured knowledge representation. |
| [US20260017491A1](https://patents.google.com/patent/US20260017491A1/en) *[snippet only]* | Detecting candidate hallucinations in outputs of a RAG-enhanced LLM | Not verified (rate-limited) | RAG hallucination detection, re-prompting. |
| [US12639355](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12639355) *[snippet only]* | Identifying hallucinations in large language model output | Not verified | The model returns a derivation trace that is then checked. Close to Chain-of-Verification. |
| [US20240394512](https://patents.justia.com/patent/20240394512) *[snippet only]* | Hallucination detection | Not verified | Gating a downstream action on a hallucination check. |

Searches for patents on sycophancy detection, contract- or rubric-grounded judging, and pre-execution audits of coding-agent actions returned no patent filings. These are the parts of EthicalHive with the least patent prior art found so far. That is a search result, not a freedom-to-operate finding.

## Suggested next steps

1. Download the five priority papers in section 1 into the Drive EthicalAI folder so the PDF review pipeline can read them.
2. Request the Douer & Meyer final version and the Parasuraman & Manzey review through library access.
3. Add a short patents paragraph to the related-work section of the contracts paper, citing US12645945B1 as the nearest judge-system filing.
