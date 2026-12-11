# Reading list: ethical AI work connected to EthicalHive (2026-11-18)

New sources only. Every arXiv ID below was checked against the arXiv API on 2026-11-18 and is **not** yet cited anywhere in `references/`, `paper/` or `EthicalAI.md` (checked against the 1,343 IDs already in the repo). Books marked *[not fetched]* are listed from general knowledge and need a publisher check before citing (PAP-SRC).

Each item says which part of the project it touches.

## 1. Rubrics and contracts as measurement specifications (the paper's core claim)

| Source | Why it matters here |
|---|---|
| Roy et al., *PReMISE: Policy Rubrics as Measurement Specifications for LLM Judges*, [2605.30803](https://arxiv.org/abs/2605.30803) (2026) | Closest prior work to "contract-grounded auditing". Treats a rubric as a measurement specification and audits rubric sets. Must be cited and distinguished in `paper/draft.md`. |
| Chen et al., *Graph-Structured Rubrics: Compiling Rubrics into Typed Evaluation Graphs for LLM Judges*, [2608.12097](https://arxiv.org/abs/2608.12097) (2026) | Compiles a rubric into a typed graph with gating operators. Comparable to our verdict rule (any BLOCK → BLOCK, any FLAG → REVISE). |
| Lim et al., *Reliable to Expressive: A Curriculum for Rubric-Following Safety Judges*, [2606.09165](https://arxiv.org/abs/2606.09165) (2026) | Reports false-negative swings up to 0.24 from rubric wording alone. Directly relevant to our severity-calibration open problem. |
| *Generating and Refining Dynamic Evaluation Rubrics for LLM-as-a-Judge*, [2605.30568](https://arxiv.org/abs/2605.30568) (2026) | Dynamic rubrics, the opposite design choice to our fixed, governed contract. A useful contrast. |
| *Learning to Judge: LLMs Designing and Applying Evaluation Rubrics*, [2602.08672](https://arxiv.org/abs/2602.08672) (2026) | Same contrast: model-written rubrics compared with a human-governed constitution. |
| Cook et al., *TICKing All the Boxes: Generated Checklists Improve LLM Evaluation and Generation*, [2410.03608](https://arxiv.org/abs/2410.03608) (2024) | Checklist decomposition baseline, close to our per-clause judges. |
| Doddapaneni et al., *Finding Blind Spots in Evaluator LLMs with Interpretable Checklists*, [2406.13439](https://arxiv.org/abs/2406.13439) (2024) | A method for probing where an evaluator misses errors. Could be reused to stress-test the 14 clause judges. |
| *RocketEval: Efficient Automated LLM Evaluation via Grading Checklist*, [2503.05142](https://arxiv.org/abs/2503.05142) (2025) | Checklist grading with small models. Relevant to running judges on the Haiku tier. |
| Guan et al., *Deliberative Alignment: Reasoning Enables Safer Language Models*, [2412.16339](https://arxiv.org/abs/2412.16339) (2024) | The model reasons over a written specification at inference time. The same idea as a contract, applied at training time. |
| Mu et al., *Rule Based Rewards for Language Model Safety*, [2411.01111](https://arxiv.org/abs/2411.01111) (2024) | Fine-grained written rules graded by an LLM. Close to our rule IDs (`INT-*`). |

## 2. Judge bias and why the council uses three model tiers

| Source | Why it matters here |
|---|---|
| Verga et al., *Replacing Judges with Juries: Evaluating LLM Generations with a Panel of Diverse Models*, [2404.18796](https://arxiv.org/abs/2404.18796) (2024) | Direct empirical support for the multi-tier judge council: a panel of diverse models reduces intra-model bias. |
| Liu et al., *Judging the Judges: Confidence and Disagreement in Rubrics as Rewards*, [2610.21179](https://arxiv.org/abs/2610.21179) (2026) | Shows that the choice of judge alone produces a large spread in scores, and proposes ensembles. Supports the council design. |
| Wang et al., *Large Language Models are not Fair Evaluators*, [2305.17926](https://arxiv.org/abs/2305.17926) (2023) | Position bias in LLM judges. A threat to validity for pairwise council reviews. |
| Gu et al., *A Survey on LLM-as-a-Judge*, [2411.15594](https://arxiv.org/abs/2411.15594) (2024) | Recommends against using the same model as generator and judge. Matches our "Circularity" limitation. |
| Li et al., *LLMs-as-Judges: A Comprehensive Survey on LLM-based Evaluation Methods*, [2412.05579](https://arxiv.org/abs/2412.05579) (2024) | Taxonomy for the related-work section. |

## 3. Scalable oversight: weak checkers, strong drafters

| Source | Why it matters here |
|---|---|
| Bowman et al., *Measuring Progress on Scalable Oversight for Large Language Models*, [2211.03540](https://arxiv.org/abs/2211.03540) (2022) | The framing for a Sonnet or Haiku validator auditing an Opus drafter. |
| Kenton et al., *On scalable oversight with weak LLMs judging strong LLMs*, [2407.04622](https://arxiv.org/abs/2407.04622) (2024) | Compares debate, consultancy and direct QA with weaker judges. Relevant to the "negotiate" step, where the main session disputes flags. |
| Burns et al., *Weak-to-Strong Generalization*, [2312.09390](https://arxiv.org/abs/2312.09390) (2023) | Background on limits of weaker supervisors. |
| *Debate Helps Weak-to-Strong Generalization*, [2501.13124](https://arxiv.org/abs/2501.13124) (2025) | Uses an ensemble of weak models for supervision, as the council does. |

## 4. Sycophancy in multi-agent and memory settings (learning loop risks)

| Source | Why it matters here |
|---|---|
| Mao et al., *Agents Don't Just Agree, They Remember: Persistent Sycophancy in Self-Improving Personal Agents*, [2607.10526](https://arxiv.org/abs/2607.10526) (2026) | **High priority.** A user's claim written to memory is later read back as trusted context. This is exactly the risk of `recent-overrides.md` biasing future audits. |
| *MemSyco-Bench: Benchmarking Sycophancy in Agent Memory*, [2607.01071](https://arxiv.org/abs/2607.01071) (2026) | Same risk, with a benchmark we could borrow. |
| Kasprova et al., *Too Polite to Disagree: Sycophancy Propagation in Multi-Agent Systems*, [2604.02668](https://arxiv.org/abs/2604.02668) (2026) | Risk for the validator–agent negotiation and the council: agents defer to each other. |
| *Peacemaker or Troublemaker: How Sycophancy Shapes Multi-Agent Debate*, [2509.23055](https://arxiv.org/abs/2509.23055) (2025) | Same, in debate settings. |
| *The Price of Agreement: LLM Sycophancy in Agentic Financial Applications*, [2604.24668](https://arxiv.org/abs/2604.24668) (2026) | A domain example for the sycophancy check. |

## 5. Accountability, auditing and documentation

| Source | Why it matters here |
|---|---|
| Raji et al., *Closing the AI Accountability Gap: Internal Algorithmic Auditing (SMACTR)*, [2001.00973](https://arxiv.org/abs/2001.00973) (FAT* 2020) | Grounds the case log and governance flow in established internal-audit practice. |
| Mitchell et al., *Model Cards for Model Reporting*, [1810.03993](https://arxiv.org/abs/1810.03993) (2019) | A template for documenting the validator's own limits and override rate. |
| Gebru et al., *Datasheets for Datasets*, [1803.09010](https://arxiv.org/abs/1803.09010) (2018) | A template for documenting the hybrid benchmark suites. |
| Huang et al., *Collective Constitutional AI: Aligning a Language Model with Public Input*, [2406.07814](https://arxiv.org/abs/2406.07814) (FAccT 2024) | How a constitution gets legitimate input. Relevant if community hive submission is re-enabled. |

## 6. Human factors: the "human decides" step

| Source | Why it matters here |
|---|---|
| Parasuraman & Manzey, *Complacency and Bias in Human Use of Automation: An Attentional Integration*, Human Factors 52(3), 2010, [doi:10.1177/0018720810376055](https://doi.org/10.1177/0018720810376055) | The standard review of automation bias. Training does not remove it. Advisory findings can be rubber-stamped, so a low override rate is ambiguous. |
| Manzey et al. 2012, *J. Cognitive Engineering and Decision Making* (degree of automation and performance with decision aids) | Follow-up on how automation level affects reliance. *[title to verify]* |

## 7. Books

| Book | Why it matters here |
|---|---|
| Luciano Floridi, *The Ethics of Artificial Intelligence: Principles, Challenges, and Opportunities*, OUP 2023 | Unified view of AI ethics principles and governance. Background for the contract's principles. |
| Travis LaCroix, *Artificial Intelligence and the Value Alignment Problem*, Broadview Press 2025 | Reframes bias, fairness and transparency as value alignment. Close to how our catalog groups failure modes. |
| Brian Christian, *The Alignment Problem*, 2020 *[not fetched]* | Accessible history of specification and reward problems. |
| Stuart Russell, *Human Compatible*, 2019 *[not fetched]* | Argues for machines uncertain about human preferences, which defer to humans. That is the philosophy behind "advisory, not blocking". |
| Daniel Kahneman, Olivier Sibony, Cass Sunstein, *Noise: A Flaw in Human Judgment*, 2021 *[already cited in `references/pdf-reviews/`, found 2026-12-11]* | "Noise audits" of judges. Directly applicable to measuring variance across our clause judges and council tiers. |
| Daniel Kahneman, *Thinking, Fast and Slow*, 2011 *[already cited in `references/pdf-reviews/`, found 2026-12-11]* | Source of anchoring and confirmation framings used by the v5 checks. |
| Arvind Narayanan & Sayash Kapoor, *AI Snake Oil*, 2024 *[not fetched]* | Supports the honest "not SOTA" positioning (PAP-SCO-03). |
| Mark Coeckelbergh, *AI Ethics*, MIT Press 2020 *[not fetched]* | Short introduction to responsibility and accountability. |

## Suggested next steps

1. Read PReMISE (2605.30803) and Graph-Structured Rubrics (2608.12097) before the next draft. A reviewer will ask how contract-grounded auditing differs from them.
2. Add persistent-sycophancy (2607.10526) to the known limitations of the fast learning loop.
3. Cite Replacing Judges with Juries (2404.18796) as evidence for the three-tier council.
4. Use the *Noise* framing to report variance across judges, not only accuracy.
