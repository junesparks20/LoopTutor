# LoopTutor — Experimental System Comparison Protocol

## 1. Objective

Compare three tutoring systems to investigate whether integrating dynamic knowledge tracing with deterministic pedagogical control improves the adaptation of LLM-generated tutoring responses.

## 2. Experimental Systems

### System A — Zero-shot LLM Tutor
- Input: question and student answer.
- The LLM generates a tutoring response directly.
- No BKT, student mastery profile, pedagogical supervisor, response validator, or fallback templates.
- Purpose: establish a general-purpose LLM tutoring baseline.

### System B — Static-profile LLM Tutor
- Input: question, student answer, and a fixed student mastery profile.
- The LLM independently chooses its teaching approach.
- The mastery profile is held constant throughout the scored evaluation sequence.
- No dynamic BKT updates, deterministic supervisor, response validator, or fallback templates.
- The initial profile is the BKT mastery snapshot available at the beginning of the scored sequence.
- Purpose: measure the contribution of student information without dynamic adaptation.

### System C — Full LoopTutor
- Input: question, student answer, and the internal state required by the tutoring pipeline.
- BKT updates the student's mastery estimate.
- The pedagogical supervisor selects a teaching strategy.
- The LLM generates a response constrained by the selected strategy.
- The response validator checks the candidate response.
- A fallback template is used when required.
- The system records the adaptation trace.
- Purpose: evaluate the complete knowledge-tracing-to-pedagogical-control pipeline.

## 3. Shared Experimental Conditions

- Use the same LLM model for all three systems: `gemini-3.5-flash-lite`.
- Use matched questions and student-answer scenarios.
- Use the same generation settings wherever supported by the API.
- Do not provide the hidden reference answer or correctness label to the LLM prompt.
- Correctness may be used internally by System C for BKT updates and validation.
- Run each system independently.
- Do not allow Systems A or B to update System C's BKT state or database.
- Record generation errors and latency.
- Do not tune parameters using the held-out test set.

## 4. Evaluation Sequence and Static Profile

For each scored evaluation sequence, determine the initial BKT mastery snapshot using eligible interaction history before the scored sequence.

System B receives this snapshot and keeps it fixed throughout the scored sequence.

System C begins from the same snapshot and updates its mastery estimates as scored interactions occur.

The warm-up history must not be included as scored response-generation examples. The selected history window and its interaction count must be recorded for reproducibility.

## 5. Information Separation

The LLM must not receive:
- The hidden correct answer.
- The correctness label used for internal BKT updates.
- Internal evaluation labels or human ratings.

System C's internal validator may use a reference answer to check for answer leakage. The reference answer must not be passed to the response generator.

## 6. Result Storage

Store experimental results separately from the application's SQLite database.

Proposed files:

- `system_a_zero_shot.csv`
- `system_b_static_profile.csv`
- `system_c_loop_tutor.csv`
- `combined_results.csv`
- `evaluation_summary.json`

Each response record should include, where applicable:

- `scenario_id`
- `system`
- `student_id` (anonymised)
- `skill`
- `question`
- `student_answer`
- `mastery_before`
- `mastery_after`
- `selected_strategy`
- `generated_response`
- `validation_passed`
- `fallback_used`
- `latency_seconds`
- `generation_error`

Fields that do not apply to a system must be null rather than assigned artificial values.

## 7. Interpretation

The primary comparison evaluates differences in pedagogical strategy selection, response quality, answer leakage, and adaptation consistency.

The comparison between Systems A and B examines the use of static student information.

The comparison between Systems B and C examines the complete dynamic adaptation approach, including BKT updates and deterministic pedagogical control.

A later ablation study will be required to isolate the individual contributions of BKT, the supervisor, and constrained generation.

## 8. Current Limitations

- The static-profile baseline has not yet been implemented.
- The zero-shot baseline has not yet been implemented.
- The fitted BKT configuration has not yet been verified as the configuration used by the application.
- The existing response validator uses heuristic checks and does not establish mathematical correctness or pedagogical quality.
- The existing fallback templates are simple fixed templates.
- No student learning-gain claim can be made from response-generation evaluation alone.

**Protocol status:** Design proposed; implementation and verification pending.