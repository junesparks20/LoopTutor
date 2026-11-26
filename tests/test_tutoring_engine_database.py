import sqlite3
import uuid
from pathlib import Path

from services.tutoring_engine import TutoringEngine
from database import repository


DB_PATH = Path("database/looptutor.db")


def run_test():
    unique_id = uuid.uuid4().hex[:12]
    student_id = f"engine_test_{unique_id}"
    skill_id = f"engine_skill_{unique_id}"

    mock_response = (
        "Let's explain the equation step by step. "
        "First, subtract 3 from both sides."
    )

    engine = TutoringEngine(
        response_generator=lambda prompt: mock_response
    )

    try:
        # First interaction: incorrect answer
        first = engine.process_answer(
            student_id=student_id,
            skill_id=skill_id,
            question="Solve  x + 3 = 7",
            student_answer="5",
            correct=False,
            expected_answer="x = 4",
            skill_name="Linear Equations",
        )

        first_mastery = first["mastery_after"]

        # Verify mastery was saved in the database
        saved_mastery = repository.get_current_mastery(
            student_id, skill_id
        )

        assert saved_mastery is not None
        assert abs(saved_mastery - first_mastery) < 1e-9

        # Verify interaction history was saved
        history = repository.get_interaction_history(
            student_id, skill_id
        )

        assert len(history) == 1

        # Start a completely new engine instance
        new_engine = TutoringEngine(
            response_generator=lambda prompt: mock_response
        )

        second = new_engine.process_answer(
            student_id=student_id,
            skill_id=skill_id,
            question="Solve  x + 5 = 9",
            student_answer="5",
            correct=False,
            expected_answer="x = 4",
            skill_name="Linear Equations",
        )

        # New engine must restore the previous mastery
        assert abs(second["mastery_before"] - first_mastery) < 1e-9

        # Verify both interactions exist in SQLite
        history = repository.get_interaction_history(
            student_id, skill_id
        )

        assert len(history) == 2

        # Verify stored adaptation trace directly
        with sqlite3.connect(DB_PATH) as connection:
            rows = connection.execute(
                """
                SELECT strategy, validation_passed, fallback_used
                FROM interactions
                WHERE student_id = ? AND skill_id = ?
                ORDER BY interaction_id
                """,
                (student_id, skill_id),
            ).fetchall()

        assert len(rows) == 2
        assert all(row[0] == "explanation" for row in rows)
        assert all(row[1] == 1 for row in rows)
        assert all(row[2] == 0 for row in rows)

        print("SQLite mastery persistence: PASS")
        print("Interaction history persistence: PASS")
        print("Mastery restoration across engine instances: PASS")
        print("Adaptation trace persistence: PASS")

    finally:
        # Remove only this test's records
        with sqlite3.connect(DB_PATH) as connection:
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute(
                "DELETE FROM interactions WHERE student_id = ?",
                (student_id,),
            )
            connection.execute(
                "DELETE FROM student_skill_mastery WHERE student_id = ?",
                (student_id,),
            )
            connection.execute(
                "DELETE FROM students WHERE student_id = ?",
                (student_id,),
            )
            connection.execute(
                "DELETE FROM skills WHERE skill_id = ?",
                (skill_id,),
            )


if __name__ == "__main__":
    run_test()