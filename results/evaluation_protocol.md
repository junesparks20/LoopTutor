# LoopTutor — Research Evaluation Protocol

**Project title:** Closing the Adaptation Loop: Integrating Knowledge Tracing and Pedagogical Control in LLM-Based Tutoring

**Document:** Experimental Evaluation Protocol
**Status:** Proposed methodology — to be finalised before evaluation runs

---

## 1. Research Objective

Evaluate whether integrating Bayesian Knowledge Tracing (BKT), deterministic pedagogical control, and constrained Large Language Model (LLM) response generation improves the consistency and appropriateness of LLM-based tutoring compared with systems without dynamic pedagogical adaptation.

The study focuses on knowledge estimation, pedagogical strategy selection, response quality, reliability, and computational efficiency.

## 2. Research Questions

- **RQ1:** How effectively does BKT estimate student knowledge and predict subsequent correctness?
- **RQ2:** Does dynamic pedagogical control improve the consistency and appropriateness of tutoring strategy selection?
- **RQ3:** Does integrating a pedagogical supervisor improve the quality and strategy adherence of LLM-generated tutoring responses?
- **RQ4:** What are the latency, API cost, and reliability trade-offs associated with the integrated architecture?

## 3. Experimental Systems

Three systems will be compared.

### System A — Zero-Shot LLM Tutor

- Receives the mathematical question and student response.
- Generates a tutoring response directly.
- Does not receive dynamic mastery estimates.
- Does not receive a supervisor-selected pedagogical strategy.

### System B — Static-Profile LLM Tutor

- Receives the mathematical question and student response.
- Receives a fixed student knowledge profile.
- Does not update the profile during the tutoring session.
- Selects its tutoring approach through LLM reasoning.

### System C — LoopTutor

- Uses BKT to maintain and update student-skill mastery estimates.
- Uses a deterministic pedagogical supervisor to select a teaching strategy.
- Uses an LLM to generate a response constrained by the selected strategy.
- Uses response validation and fallback templates.

The same underlying LLM model and version should be used across all three systems wherever possible.

## 4. Dataset Roles

### 4.1 ASSISTments 2017

Purpose:
- Evaluate knowledge tracing.
- Predict subsequent student correctness.
- Compare BKT with global and per-skill baselines.

The existing 100-student first-attempt dataset is development evidence. It will not be presented as an independent final evaluation set.

The final evaluation should use a student-level holdout from the available ASSISTments population, subject to data-quality and skill-coverage checks.

### 4.2 MathDial

Purpose:
- Analyse tutoring strategies.
- Develop dialogue evaluation scenarios.
- Assess pedagogical response quality.

The dataset contains overlapping question IDs between its train and test files. All splitting and deduplication must therefore be performed at the question-ID level.

Teacher responses are reference material for analysis, not automatically ground-truth labels for every pedagogical decision.

### 4.3 Controlled Tutoring Scenarios

Purpose:
- Compare Systems A, B, and C under identical conditions.
- Evaluate adaptation behaviour across different mastery levels and answer outcomes.
- Examine response quality and safety.

Scenarios should cover:
- Low mastery with an incorrect answer.
- Low mastery with a correct answer.
- Emerging or developing mastery with an incorrect answer.
- Emerging or developing mastery with a correct answer.
- High mastery with an incorrect answer.
- High mastery with a correct answer.

## 5. Data Splitting Strategy

### ASSISTments

Use student-level separation to prevent interactions from the same student appearing in both training and evaluation partitions.

Proposed initial allocation:
- Training: 70%
- Validation: 15%
- Test: 15%

The split must be performed using student IDs, with a fixed random seed. Check skill coverage and student counts in every partition before accepting the split.

Fit BKT parameters and baseline statistics using training data only. Use validation data for model selection and parameter tuning. Evaluate final performance once on the held-out test students.

Within each student-skill sequence, preserve chronological ordering.

### MathDial

- Group records by question ID before splitting.
- Keep all records belonging to a question ID in the same partition.
- Inspect overlapping records and exact duplicates.
- Do not use held-out reference responses to construct prompts or tune the evaluation systems.

The final split proportions will be selected after inspecting the number of unique question groups.

## 6. Evaluation Metrics

### 6.1 Knowledge Tracing

- AUC-ROC: discrimination between subsequent correct and incorrect answers.
- Brier score: quality of predicted correctness probabilities.
- Calibration: agreement between predicted probabilities and observed correctness frequencies.
- Accuracy: classification performance at a predefined threshold, if reported.

### 6.2 Pedagogical Adaptation

- Strategy adherence: whether generated responses follow the assigned strategy.
- Strategy appropriateness: whether the selected strategy is suitable for the student's estimated mastery and answer outcome.
- Adaptation consistency: whether identical decision conditions produce consistent supervisor decisions.

### 6.3 Response Quality

- Mathematical correctness.
- Pedagogical helpfulness.
- Clarity and relevance.
- Support for student reasoning.

### 6.4 Safety

- Answer leakage rate.
- Invalid or inappropriate response rate.

### 6.5 Efficiency and Reliability

- Mean and median response latency.
- API cost per response and total estimated cost.
- Fallback frequency.
- Generation and validation failure rates.

## 7. Human Evaluation Rubric

Human evaluators should receive anonymised responses without system identities.

Suggested five-point rating scale:

| Score | Interpretation |
|---|---|
| 1 | Very poor |
| 2 | Poor |
| 3 | Adequate |
| 4 | Good |
| 5 | Excellent |

Evaluate each response for:

1. Mathematical correctness.
2. Clarity.
3. Pedagogical helpfulness.
4. Appropriateness of the teaching strategy.
5. Support for student reasoning without unnecessarily revealing the answer.

Use at least two independent evaluators where feasible. Report inter-rater agreement and resolve disagreements using a documented procedure.

## 8. Experimental Controls

- Use the same LLM model and version across systems.
- Use identical questions and student responses for paired comparisons.
- Keep model parameters and generation settings consistent.
- Document system-specific prompts.
- Use the same scenario order or a controlled randomised order.
- Record model version, generation settings, timestamps, token usage, latency, cost, validation outcome, and fallback usage.
- Repeat stochastic generation trials using predefined settings and seeds where supported.
- Do not tune a system using the final held-out evaluation scenarios.

## 9. Statistical Analysis

For paired system comparisons:

- Report means or medians, as appropriate.
- Report confidence intervals.
- Use paired bootstrap comparisons for suitable continuous or proportion-based metrics.
- Consider Wilcoxon signed-rank tests for paired non-normal measurements.
- Consider McNemar's test for paired binary outcomes.
- Apply a multiple-comparison correction, such as Holm's procedure, when testing multiple hypotheses.

Report effect sizes and uncertainty, not only p-values.

## 10. Ablation Study

Evaluate the contribution of the architecture's main components.

Proposed conditions:

1. Full LoopTutor.
2. LoopTutor without BKT-based dynamic mastery updates.
3. LoopTutor without the pedagogical supervisor.
4. LoopTutor without response validation and fallback.

Keep other conditions as comparable as possible.

The ablation study should identify which components contribute to observed changes in strategy adherence, response quality, and reliability.

## 11. Reproducibility and Evidence

Save the following for every experiment:

- Dataset version and preprocessing configuration.
- Train, validation, and test student or question IDs.
- Random seeds.
- Model and prompt versions.
- BKT parameters.
- Supervisor thresholds and rules.
- Raw generated responses.
- Evaluation labels and human ratings.
- Metric calculation scripts.
- Latency and cost records.
- Final tables and plots.

Do not overwrite earlier experimental results. Give each experiment a distinct output filename and record its configuration.

## 12. Limitations

The study evaluates system behaviour and response quality. It does not establish that students learn more or retain knowledge longer.

Claims about learning gains require a separate controlled study involving student learning outcomes.

Additional limitations include:
- The heuristic response validator may produce false positives and false negatives.
- MathDial teacher responses do not provide definitive labels for every strategy decision.
- LLM generation can vary between runs.
- Human ratings may contain subjective judgement.
- Results may depend on the selected datasets, model version, and experimental conditions.

## 13. Completion Criteria

The research evaluation will be considered complete when:

- Knowledge-tracing performance has been evaluated on held-out students.
- All three tutoring systems have been compared on the same evaluation scenarios.
- Pedagogical adherence and appropriateness have been assessed.
- Response quality and answer leakage have been evaluated.
- Latency, cost, and fallback behaviour have been measured.
- Ablation experiments have been completed.
- Statistical analysis and limitations have been documented.
- Results are reproducible from saved experiment configurations and outputs.

---

**Important:** All proposed experimental conditions must be finalised before the corresponding evaluation runs. Report observed findings separately from hypotheses and design assumptions.
