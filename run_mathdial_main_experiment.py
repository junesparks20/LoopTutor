
import csv
import json
import random
from pathlib import Path
from datetime import datetime

from database.db import initialize_database
from bkt_model import BKTTracker
from services.bkt_config import load_fitted_bkt_params
from services.zero_shot_tutor import ZeroShotTutor
from services.static_profile_tutor import StaticProfileTutor
from services.tutoring_engine import TutoringEngine


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

RUN_ID = datetime.now().strftime("%Y%m%d_%H%M%S")

DATA_DIR = Path("data/mathdial")
OUTPUT_DIR = Path("results/evaluation")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "mathdial_abc_main_results.csv"

SEED = 42
SKILL_ID = "mathdial_word_problem"
SKILL_NAME = "MathDial word problems"

# --------------------------------------------------
# LOAD LEAKAGE-FREE TEST EXAMPLES
# --------------------------------------------------

with open(DATA_DIR / "train.jsonl", encoding="utf-8") as f:
    train = [json.loads(line) for line in f if line.strip()]

with open(DATA_DIR / "test.jsonl", encoding="utf-8") as f:
    test = [json.loads(line) for line in f if line.strip()]

train_qids = {str(row["qid"]) for row in train}

examples = [
    row for row in test
    if str(row["qid"]) not in train_qids
    and isinstance(row.get("question"), str)
    and isinstance(row.get("student_incorrect_solution"), str)
    and isinstance(row.get("ground_truth"), str)
    and row["question"].strip()
    and row["student_incorrect_solution"].strip()
    and row["ground_truth"].strip()
]

assert len(examples) == 241, (
    f"Expected 241 eligible examples, found {len(examples)}"
)

print("Eligible MathDial examples:", len(examples))


# --------------------------------------------------
# INITIALIZE SYSTEMS
# --------------------------------------------------

initialize_database()

params = load_fitted_bkt_params()
initial_mastery = float(params.p_init)

tutor_a = ZeroShotTutor()
tutor_b = StaticProfileTutor()

# Independent BKT tracker. Each example also receives
# a unique student ID to prevent cross-example state.
tutor_c = TutoringEngine(
    tracker=BKTTracker(params)
)

# Static profile remains unchanged for System B.
static_profile = {
    SKILL_ID: initial_mastery
}

rng = random.Random(SEED)
results = []


# --------------------------------------------------
# RUN MATCHED EXPERIMENT
# --------------------------------------------------

for index, example in enumerate(examples, start=1):

    qid = str(example["qid"])
    question = example["question"].strip()
    student_answer = example["student_incorrect_solution"].strip()
    expected_answer = example["ground_truth"].strip()

    # MathDial supplies an incorrect student solution.
    # This label is used by BKT and the external evaluator,
    # not supplied to Systems A and B.
    correct = False

    # Every qid gets an independent System C history.
    student_id = f"mathdial_{RUN_ID}_{qid}"

    outputs = {}

    systems = ["A", "B", "C"]
    rng.shuffle(systems)

    for system in systems:

        try:

            if system == "A":

                output = tutor_a.generate(
                    question=question,
                    student_answer=student_answer
                )

                outputs["A"] = {
                    "response": output["generated_response"],
                    "latency": output["latency_seconds"],
                    "error": output["generation_error"],
                    "strategy": None,
                    "mastery_before": None,
                    "mastery_after": None,
                    "validation_passed": None,
                    "fallback_used": None,
                    "response_source": "Gemini"
                }

            elif system == "B":

                output = tutor_b.generate(
                    question=question,
                    student_answer=student_answer,
                    mastery_profile=static_profile,
                    current_skill=SKILL_ID
                )

                outputs["B"] = {
                    "response": output["generated_response"],
                    "latency": output["latency_seconds"],
                    "error": output["generation_error"],
                    "strategy": None,
                    "mastery_before": initial_mastery,
                    "mastery_after": initial_mastery,
                    "validation_passed": None,
                    "fallback_used": None,
                    "response_source": "Gemini"
                }

            else:

                output = tutor_c.process_answer(
                    student_id=student_id,
                    skill_id=SKILL_ID,
                    question=question,
                    student_answer=student_answer,
                    correct=correct,
                    expected_answer=expected_answer,
                    skill_name=SKILL_NAME
                )

                outputs["C"] = {
                    "response": output["response"],
                    "latency": output["response_latency"],
                    "error": output["generation_error"],
                    "strategy": output["strategy"],
                    "mastery_before": output["mastery_before"],
                    "mastery_after": output["mastery_after"],
                    "validation_passed": output["validation"]["valid"],
                    "fallback_used": output["fallback_used"],
                    "response_source": output["response_source"]
                }

        except Exception as exc:

            outputs[system] = {
                "response": None,
                "latency": None,
                "error": f"{type(exc).__name__}: {exc}",
                "strategy": None,
                "mastery_before": None,
                "mastery_after": None,
                "validation_passed": None,
                "fallback_used": None,
                "response_source": None
            }

    # Save one record per system for the same qid.
    for system in ["A", "B", "C"]:

        output = outputs[system]

        results.append({
            "run_id": RUN_ID,
            "qid": qid,
            "scenario": example.get("scenario"),
            "system": system,

            "question": question,
            "student_answer": student_answer,
            "student_profile": example.get("student_profile"),
            "teacher_described_confusion": example.get(
                "teacher_described_confusion"
            ),
            "expected_answer": expected_answer,
            "correct": int(correct),

            "initial_mastery": initial_mastery,
            "mastery_before": output["mastery_before"],
            "mastery_after": output["mastery_after"],

            "strategy": output["strategy"],
            "response": output["response"],
            "latency_seconds": output["latency"],
            "generation_error": output["error"],
            "validation_passed": output["validation_passed"],
            "fallback_used": output["fallback_used"],
            "response_source": output["response_source"]
        })

    if index % 10 == 0:
        print(f"Completed {index}/{len(examples)} examples")


# --------------------------------------------------
# SAVE RESULTS
# --------------------------------------------------

fieldnames = list(results[0].keys())

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)


# --------------------------------------------------
# FINAL SUMMARY
# --------------------------------------------------

print("\n========== MAIN EXPERIMENT SUMMARY ==========")
print("Run ID:", RUN_ID)
print("Eligible examples:", len(examples))
print("Expected responses:", len(examples) * 3)
print("Actual records:", len(results))

for system in ["A", "B", "C"]:

    subset = [r for r in results if r["system"] == system]

    errors = sum(bool(r["generation_error"]) for r in subset)

    fallbacks = sum(
        r["fallback_used"] is True
        for r in subset
    )

    print(
        f"System {system}: "
        f"{len(subset)} records, "
        f"{errors} errors, "
        f"{fallbacks} fallbacks"
    )

print("\nSaved:", OUTPUT_FILE.resolve())
print("File exists:", OUTPUT_FILE.exists())
print("MAIN EXPERIMENT COMPLETE")
