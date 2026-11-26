
import csv
import json
from pathlib import Path
from datetime import datetime
import random

from database.db import initialize_database
from bkt_model import BKTTracker
from services.bkt_config import load_fitted_bkt_params
from services.zero_shot_tutor import ZeroShotTutor
from services.static_profile_tutor import StaticProfileTutor
from services.tutoring_engine import TutoringEngine


# --------------------------------------------------
# 1. EXPERIMENT CONFIGURATION
# --------------------------------------------------

RUN_ID = datetime.now().strftime("%Y%m%d_%H%M%S")

OUTPUT_DIR = Path("results/evaluation")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "abc_matched_pilot.csv"

SKILL_ID = "linear_equations"
SKILL_NAME = "Linear equations"

# Three independent student histories.
SCENARIOS = {
    "mixed_performance": [
        {
            "question": "Solve 2x + 4 = 10.",
            "answer": "x = 3",
            "expected": "x = 3",
            "correct": True,
        },
        {
            "question": "Solve 3x + 6 = 15.",
            "answer": "x = 4",
            "expected": "x = 3",
            "correct": False,
        },
    ],
    "struggling_student": [
        {
            "question": "Solve 2x + 4 = 10.",
            "answer": "x = 2",
            "expected": "x = 3",
            "correct": False,
        },
        {
            "question": "Solve 3x + 6 = 15.",
            "answer": "x = 3",
            "expected": "x = 3",
            "correct": True,
        },
    ],
    "strong_student": [
        {
            "question": "Solve 2x + 4 = 10.",
            "answer": "x = 3",
            "expected": "x = 3",
            "correct": True,
        },
        {
            "question": "Solve 3x + 6 = 15.",
            "answer": "x = 3",
            "expected": "x = 3",
            "correct": True,
        },
    ],
}


# --------------------------------------------------
# 2. INITIALIZE SYSTEMS
# --------------------------------------------------

database_path = initialize_database()

params = load_fitted_bkt_params()
initial_mastery = float(params.p_init)

print("Research database:", database_path)
print("Initial fitted BKT mastery:", initial_mastery)

tutor_a = ZeroShotTutor()
tutor_b = StaticProfileTutor()
tutor_c = TutoringEngine(
    tracker=BKTTracker(params)
)

# System B receives the same initial mastery
# as System C, but its profile remains unchanged.
static_profile = {
    SKILL_ID: initial_mastery
}


# --------------------------------------------------
# 3. EXPERIMENT EXECUTION
# --------------------------------------------------

results = []
rng = random.Random(42)

for scenario_id, interactions in SCENARIOS.items():

    # Unique IDs prevent old database histories
    # from affecting a new experiment run.
    student_id = f"pilot_{RUN_ID}_{scenario_id}"

    print(f"\nRunning scenario: {scenario_id}")

    for turn, item in enumerate(interactions, start=1):

        question = item["question"]
        answer = item["answer"]
        expected = item["expected"]
        correct = item["correct"]

        # Randomize system call order within each matched case.
        systems = ["A", "B", "C"]
        rng.shuffle(systems)

        turn_results = {}

        for system in systems:

            if system == "A":
                output = tutor_a.generate(
                    question=question,
                    student_answer=answer,
                )

                record = {
                    "response": output["generated_response"],
                    "latency": output["latency_seconds"],
                    "error": output["generation_error"],
                    "strategy": None,
                    "mastery_before": None,
                    "mastery_after": None,
                    "validation_passed": None,
                    "fallback_used": None,
                    "response_source": "Gemini",
                }

            elif system == "B":
                output = tutor_b.generate(
                    question=question,
                    student_answer=answer,
                    mastery_profile=static_profile,
                    current_skill=SKILL_ID,
                )

                record = {
                    "response": output["generated_response"],
                    "latency": output["latency_seconds"],
                    "error": output["generation_error"],
                    "strategy": None,
                    "mastery_before": initial_mastery,
                    "mastery_after": initial_mastery,
                    "validation_passed": None,
                    "fallback_used": None,
                    "response_source": "Gemini",
                }

            else:
                output = tutor_c.process_answer(
                    student_id=student_id,
                    skill_id=SKILL_ID,
                    question=question,
                    student_answer=answer,
                    correct=correct,
                    expected_answer=expected,
                    skill_name=SKILL_NAME,
                )

                record = {
                    "response": output["response"],
                    "latency": output["response_latency"],
                    "error": output["generation_error"],
                    "strategy": output["strategy"],
                    "mastery_before": output["mastery_before"],
                    "mastery_after": output["mastery_after"],
                    "validation_passed": output["validation"]["valid"],
                    "fallback_used": output["fallback_used"],
                    "response_source": output["response_source"],
                }

            turn_results[system] = record

        # Store all three systems' results for this same interaction.
        for system in ["A", "B", "C"]:

            record = turn_results[system]

            results.append({
                "run_id": RUN_ID,
                "scenario_id": scenario_id,
                "turn": turn,
                "system": system,
                "student_id": (
                    student_id if system == "C" else None
                ),
                "skill": SKILL_ID,
                "question": question,
                "student_answer": answer,

                # Evaluation labels are stored for analysis.
                # They are not passed to A or B.
                "expected_answer": expected,
                "correct": int(correct),

                "initial_mastery": initial_mastery,
                "mastery_before": record["mastery_before"],
                "mastery_after": record["mastery_after"],
                "strategy": record["strategy"],
                "response": record["response"],
                "latency_seconds": record["latency"],
                "generation_error": record["error"],
                "validation_passed": record["validation_passed"],
                "fallback_used": record["fallback_used"],
                "response_source": record["response_source"],
            })

        print(f"  Turn {turn}: all three systems completed")


# --------------------------------------------------
# 4. SAVE EXPERIMENT RESULTS
# --------------------------------------------------

fieldnames = list(results[0].keys())

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)


# --------------------------------------------------
# 5. BASIC VERIFICATION
# --------------------------------------------------

print("\n========== PILOT SUMMARY ==========")
print("Run ID:", RUN_ID)
print("Scenarios:", len(SCENARIOS))
print("Interactions:", sum(len(v) for v in SCENARIOS.values()))
print("Systems:", 3)
print("Expected records:", len(SCENARIOS) * 2 * 3)
print("Actual records:", len(results))
print("System counts:")

for system in ["A", "B", "C"]:
    print(
        system,
        sum(row["system"] == system for row in results)
    )

print("\nCSV saved:", OUTPUT_FILE.resolve())
print("File exists:", OUTPUT_FILE.exists())

errors = sum(
    bool(row["generation_error"])
    for row in results
)

print("Generation errors:", errors)
print("PILOT EXECUTION COMPLETE")
