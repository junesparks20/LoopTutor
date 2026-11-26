
"""
LoopTutor: Reproducible multi-turn simulated evaluation.

Systems:
A = Zero-shot LLM
B = LLM with a fixed mastery profile
C = Fitted BKT + pedagogical supervisor + constrained LLM + validator/fallback

IMPORTANT:
The learner transition increments are simulation assumptions.
They are not empirically measured learning effects.
"""

# ---------------------------------------------------------
# 1. CONFIGURATION AND DATABASE ISOLATION
# ---------------------------------------------------------

import os
import csv
import json
import random
from pathlib import Path
from datetime import datetime

RUN_ID = datetime.now().strftime("%Y%m%d_%H%M%S")

OUTPUT_DIR = Path("results/evaluation")
DATABASE_DIR = Path("results/research_runs")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / f"multiturn_simulation_{RUN_ID}.csv"
SUMMARY_FILE = OUTPUT_DIR / f"multiturn_simulation_{RUN_ID}_summary.json"

DATABASE_FILE = (DATABASE_DIR / f"multiturn_simulation_{RUN_ID}.db").resolve()

# Set this BEFORE importing database or tutoring modules.
os.environ["LOOPTUTOR_DB_PATH"] = str(DATABASE_FILE)


# ---------------------------------------------------------
# 2. IMPORT EXISTING LOOPTUTOR COMPONENTS
# ---------------------------------------------------------

from database.db import initialize_database, get_connection
from bkt_model import BKTTracker
from services.bkt_config import load_fitted_bkt_params
from services.zero_shot_tutor import ZeroShotTutor
from services.static_profile_tutor import StaticProfileTutor
from services.tutoring_engine import TutoringEngine


# ---------------------------------------------------------
# 3. EXPERIMENT CONFIGURATION
# ---------------------------------------------------------

SEED = 42
N_REPLICATES = 4
TURNS_PER_SESSION = 8

SKILL_ID = "linear_equations"
SKILL_NAME = "Linear equations"

# Initial simulated learner abilities.
# These are simulation starting conditions, not measured students.
LEARNER_PROFILES = {
    "struggling": 0.20,
    "developing": 0.50,
    "strong": 0.80,
}

SYSTEMS = ["A", "B", "C"]

QUESTIONS = [
    {
        "question": "Solve 2x + 4 = 10.",
        "expected": "x = 3",
        "numeric_answer": 3,
        "difficulty": 0.05,
    },
    {
        "question": "Solve 3x + 6 = 15.",
        "expected": "x = 3",
        "numeric_answer": 3,
        "difficulty": 0.08,
    },
    {
        "question": "Solve 4x - 5 = 11.",
        "expected": "x = 4",
        "numeric_answer": 4,
        "difficulty": 0.12,
    },
    {
        "question": "Solve 5x + 3 = 18.",
        "expected": "x = 3",
        "numeric_answer": 3,
        "difficulty": 0.08,
    },
    {
        "question": "Solve 2x - 7 = 9.",
        "expected": "x = 8",
        "numeric_answer": 8,
        "difficulty": 0.15,
    },
    {
        "question": "Solve 3x + 2 = 14.",
        "expected": "x = 4",
        "numeric_answer": 4,
        "difficulty": 0.10,
    },
    {
        "question": "Solve 6x - 4 = 20.",
        "expected": "x = 4",
        "numeric_answer": 4,
        "difficulty": 0.15,
    },
    {
        "question": "Solve 7x + 1 = 22.",
        "expected": "x = 3",
        "numeric_answer": 3,
        "difficulty": 0.18,
    },
]


# ---------------------------------------------------------
# 4. SIMULATED LEARNER MODEL
# ---------------------------------------------------------

def clamp(value, minimum=0.01, maximum=0.99):
    return max(minimum, min(maximum, value))


def generate_student_answer(ability, difficulty, rng, numeric_answer):
    """
    Generate a correct or incorrect answer.

    Correctness probability depends on simulated ability
    and question difficulty.
    """

    probability_correct = clamp(
        0.15 + 0.75 * ability - difficulty,
        0.05,
        0.95,
    )

    correct = rng.random() < probability_correct

    if correct:
        answer = f"x = {numeric_answer}"
    else:
        # A reproducible, plausible incorrect numerical answer.
        offset = rng.choice([-2, -1, 1, 2])
        answer = f"x = {numeric_answer + offset}"

    return answer, correct, probability_correct


# ---------------------------------------------------------
# 5. RESPONSE CLASSIFIER
# ---------------------------------------------------------

def classify_tutor_response(response):
    """
    Apply the same text-based classifier to all three systems.

    This is a heuristic simulation component, not a validated
    pedagogical-quality classifier.
    """

    if not isinstance(response, str) or not response.strip():
        return "no_response"

    text = response.lower()

    # Check independent practice first.
    if any(term in text for term in [
        "new problem",
        "practice independently",
        "try this problem",
        "solve this new",
    ]):
        return "independent_practice"

    # Guided questioning.
    if any(term in text for term in [
        "what operation",
        "how could you",
        "can you explain",
        "why do you think",
        "what would happen",
        "what could you",
    ]):
        return "guided_question"

    # Conceptual explanation.
    if any(term in text for term in [
        "step by step",
        "inverse operation",
        "the concept",
        "this means",
        "because",
        "first isolate",
        "to isolate",
    ]):
        return "explanation"

    # Hints and prompts.
    if any(term in text for term in [
        "hint",
        "try identifying",
        "consider",
        "look at",
        "try starting",
        "begin by",
    ]):
        return "hint"

    return "unclassified"


# ---------------------------------------------------------
# 6. ASSUMED LEARNER TRANSITION MODEL
# ---------------------------------------------------------

# These are illustrative fixed assumptions.
# They must NOT be interpreted as empirically established effects.

RESPONSE_TRANSITION = {
    "explanation": 0.015,
    "guided_question": 0.012,
    "hint": 0.008,
    "independent_practice": 0.006,
    "unclassified": 0.002,
    "no_response": 0.000,
}

CORRECT_ANSWER_INCREMENT = 0.003


def update_simulated_ability(ability, correct, response_category):
    """
    Update latent simulated ability after receiving tutor feedback.

    The transition values are assumptions used to create
    response-dependent multi-turn trajectories.
    """

    response_effect = RESPONSE_TRANSITION[response_category]

    correctness_effect = (
        CORRECT_ANSWER_INCREMENT if correct else 0.0
    )

    updated_ability = clamp(
        ability + response_effect + correctness_effect
    )

    return updated_ability, response_effect, correctness_effect


# ---------------------------------------------------------
# 7. INITIALIZE DATABASE AND FITTED BKT
# ---------------------------------------------------------

database_path = initialize_database()
params = load_fitted_bkt_params()

print("=" * 65)
print("LOOPTUTOR MULTI-TURN SIMULATION")
print("=" * 65)

print("Run ID:", RUN_ID)
print("Separate database:", database_path)
print("Output CSV:", OUTPUT_FILE)
print("Fitted BKT parameters:")
print("  p_init:", params.p_init)
print("  p_learn:", params.p_learn)
print("  p_guess:", params.p_guess)
print("  p_slip:", params.p_slip)

print("\nLearner sessions:", len(LEARNER_PROFILES) * N_REPLICATES)
print("Turns per session:", TURNS_PER_SESSION)
print("Systems:", SYSTEMS)


# ---------------------------------------------------------
# 8. RUN MATCHED MULTI-TURN SESSIONS
# ---------------------------------------------------------

results = []

session_number = 0

for profile_name, initial_ability in LEARNER_PROFILES.items():

    for replicate in range(1, N_REPLICATES + 1):

        session_number += 1

        session_id = f"{profile_name}_{replicate:02d}"

        print(f"\nSESSION {session_number}/12: {session_id}")

        # Same initial random seed for matched systems.
        # Each system receives its own independent RNG.
        session_seed = SEED + session_number

        for system in SYSTEMS:

            rng = random.Random(session_seed)

            # Each system starts from the same simulated ability.
            simulated_ability = initial_ability

            # Unique C student ID prevents database state overlap.
            student_id = (
                f"multiturn_{RUN_ID}_{session_id}_{system}"
            )

            tutor_a = ZeroShotTutor()
            tutor_b = StaticProfileTutor()

            static_profile = {
                SKILL_ID: float(initial_ability)
            }

            if system == "C":

                tracker = BKTTracker(params)

                # Seed the BKT state with the matched initial profile.
                # On the first interaction, no database value exists,
                # so this initial tracker state is used.
                tracker.mastery[
                    (student_id, SKILL_ID)
                ] = float(initial_ability)

                tutor_c = TutoringEngine(tracker=tracker)

            # Every system receives the same ordered question schedule.
            for turn in range(1, TURNS_PER_SESSION + 1):

                item = QUESTIONS[turn - 1]

                question = item["question"]
                expected = item["expected"]
                difficulty = item["difficulty"]

                ability_before = simulated_ability

                answer, correct, probability_correct = (
                    generate_student_answer(
                        ability=simulated_ability,
                        difficulty=difficulty,
                        rng=rng,
                        numeric_answer=item["numeric_answer"],
                    )
                )

                # -------------------------------------------------
                # SYSTEM A: ZERO-SHOT LLM
                # -------------------------------------------------

                if system == "A":

                    output = tutor_a.generate(
                        question=question,
                        student_answer=answer,
                    )

                    response = output["generated_response"]
                    latency = output["latency_seconds"]
                    generation_error = output["generation_error"]

                    strategy = None
                    mastery_before = None
                    mastery_after = None
                    validation_passed = None
                    fallback_used = None
                    response_source = (
                        "Gemini" if response else "None"
                    )

                # -------------------------------------------------
                # SYSTEM B: STATIC MASTERY PROFILE
                # -------------------------------------------------

                elif system == "B":

                    output = tutor_b.generate(
                        question=question,
                        student_answer=answer,
                        mastery_profile=static_profile,
                        current_skill=SKILL_ID,
                    )

                    response = output["generated_response"]
                    latency = output["latency_seconds"]
                    generation_error = output["generation_error"]

                    strategy = None
                    mastery_before = initial_ability
                    mastery_after = initial_ability
                    validation_passed = None
                    fallback_used = None
                    response_source = (
                        "Gemini" if response else "None"
                    )

                # -------------------------------------------------
                # SYSTEM C: CLOSED-LOOP ADAPTIVE TUTOR
                # -------------------------------------------------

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

                    response = output["response"]
                    latency = output["response_latency"]
                    generation_error = output["generation_error"]

                    strategy = output["strategy"]
                    mastery_before = output["mastery_before"]
                    mastery_after = output["mastery_after"]
                    validation_passed = output["validation"]["valid"]
                    fallback_used = output["fallback_used"]
                    response_source = output["response_source"]

                # -------------------------------------------------
                # COMMON SIMULATOR RESPONSE PROCESSING
                # -------------------------------------------------

                response_category = classify_tutor_response(response)

                (
                    simulated_ability_after,
                    response_effect,
                    correctness_effect,
                ) = update_simulated_ability(
                    ability=simulated_ability,
                    correct=correct,
                    response_category=response_category,
                )

                simulated_ability = simulated_ability_after

                results.append({
                    "run_id": RUN_ID,
                    "session_id": session_id,
                    "profile": profile_name,
                    "replicate": replicate,
                    "system": system,
                    "student_id": student_id if system == "C" else None,
                    "turn": turn,
                    "skill": SKILL_ID,
                    "question": question,
                    "difficulty": difficulty,
                    "student_answer": answer,
                    "expected_answer": expected,
                    "correct": int(correct),
                    "simulated_probability_correct": probability_correct,
                    "simulated_ability_before": ability_before,
                    "simulated_ability_after": simulated_ability_after,
                    "response_category": response_category,
                    "assumed_response_effect": response_effect,
                    "assumed_correctness_effect": correctness_effect,
                    "strategy": strategy,
                    "mastery_before": mastery_before,
                    "mastery_after": mastery_after,
                    "response": response,
                    "response_source": response_source,
                    "latency_seconds": latency,
                    "generation_error": generation_error,
                    "validation_passed": validation_passed,
                    "fallback_used": fallback_used,
                })

            print(
                f"  System {system}: completed "
                f"{TURNS_PER_SESSION} turns; "
                f"final simulated ability = {simulated_ability:.4f}"
            )


# ---------------------------------------------------------
# 9. SAVE EXPERIMENT RESULTS
# ---------------------------------------------------------

if not results:
    raise RuntimeError("No experiment results were generated.")

fieldnames = list(results[0].keys())

with OUTPUT_FILE.open(
    "w",
    newline="",
    encoding="utf-8-sig",
) as file:

    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)


# ---------------------------------------------------------
# 10. VERIFY RESULT COUNTS AND DATABASE
# ---------------------------------------------------------

expected_records = (
    len(LEARNER_PROFILES)
    * N_REPLICATES
    * TURNS_PER_SESSION
    * len(SYSTEMS)
)

system_counts = {
    system: sum(row["system"] == system for row in results)
    for system in SYSTEMS
}

session_counts = {}

for row in results:
    key = (row["session_id"], row["system"])
    session_counts[key] = session_counts.get(key, 0) + 1

generation_errors = sum(
    bool(row["generation_error"])
    for row in results
)

fallback_count = sum(
    row["fallback_used"] is True
    for row in results
)

with get_connection() as connection:

    database_interactions = connection.execute(
        "SELECT COUNT(*) FROM interactions"
    ).fetchone()[0]

    database_students = connection.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    database_mastery_records = connection.execute(
        "SELECT COUNT(*) FROM student_skill_mastery"
    ).fetchone()[0]


summary = {
    "run_id": RUN_ID,
    "seed": SEED,
    "profiles": LEARNER_PROFILES,
    "replicates_per_profile": N_REPLICATES,
    "turns_per_session": TURNS_PER_SESSION,
    "systems": SYSTEMS,
    "expected_records": expected_records,
    "actual_records": len(results),
    "system_counts": system_counts,
    "generation_errors": generation_errors,
    "system_c_fallback_count": fallback_count,
    "database_path": str(database_path),
    "database_interactions": database_interactions,
    "database_students": database_students,
    "database_mastery_records": database_mastery_records,
    "simulation_transition_assumptions": RESPONSE_TRANSITION,
    "correct_answer_increment_assumption": CORRECT_ANSWER_INCREMENT,
    "fitted_bkt_parameters": {
        "p_init": params.p_init,
        "p_learn": params.p_learn,
        "p_guess": params.p_guess,
        "p_slip": params.p_slip,
    },
}

with SUMMARY_FILE.open("w", encoding="utf-8") as file:
    json.dump(summary, file, indent=4)


# ---------------------------------------------------------
# 11. FINAL VERIFICATION
# ---------------------------------------------------------

print("\n" + "=" * 65)
print("MULTI-TURN SIMULATION VERIFICATION")
print("=" * 65)

print("Expected records:", expected_records)
print("Actual records:", len(results))

print("\nRecords per system:")
for system, count in system_counts.items():
    print(f"  {system}: {count}")

print("\nSession-system groups:", len(session_counts))
print("Expected session-system groups:", 12 * 3)

print(
    "All session-system groups have 8 turns:",
    all(count == TURNS_PER_SESSION for count in session_counts.values()),
)

print("\nGeneration errors:", generation_errors)
print("System C fallbacks:", fallback_count)

print("\nSeparate database:", database_path)
print("System C database interactions:", database_interactions)
print("Database students:", database_students)
print("Database mastery records:", database_mastery_records)

print("\nCSV exists:", OUTPUT_FILE.exists())
print("Summary JSON exists:", SUMMARY_FILE.exists())

# Core integrity checks.
assert len(results) == expected_records, "Incorrect result count."
assert all(count == 96 for count in system_counts.values()), (
    "Each system must have 96 records."
)
assert len(session_counts) == 36, "Expected 36 session-system groups."
assert all(
    count == TURNS_PER_SESSION
    for count in session_counts.values()
), "A session-system group has an incorrect number of turns."

# Only System C interactions are persisted by this architecture.
assert database_interactions == 96, (
    "Expected 96 System C interactions in the isolated database."
)

assert OUTPUT_FILE.exists()
assert SUMMARY_FILE.exists()

print("\nCSV saved:", OUTPUT_FILE.resolve())
print("Summary saved:", SUMMARY_FILE.resolve())
print("\nMULTI-TURN SIMULATION COMPLETED SUCCESSFULLY.")