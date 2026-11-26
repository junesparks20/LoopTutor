
from database.db import get_connection


def create_student(student_id, display_name=None):
    """Register a student if they do not already exist."""

    with get_connection() as connection:
        connection.execute(
            """
            INSERT OR IGNORE INTO students
            (student_id, display_name)
            VALUES (?, ?)
            """,
            (student_id, display_name)
        )


def create_skill(skill_id, skill_name):
    """Register a skill if it does not already exist."""

    with get_connection() as connection:
        connection.execute(
            """
            INSERT OR IGNORE INTO skills
            (skill_id, skill_name)
            VALUES (?, ?)
            """,
            (skill_id, skill_name)
        )


def get_current_mastery(student_id, skill_id):
    """Retrieve saved mastery, or None if not yet recorded."""

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT mastery
            FROM student_skill_mastery
            WHERE student_id = ? AND skill_id = ?
            """,
            (student_id, skill_id)
        ).fetchone()

    return None if row is None else row["mastery"]


def save_tutoring_interaction(
    student_id,
    skill_id,
    question,
    student_answer,
    correct,
    mastery_before,
    mastery_after,
    mastery_level,
    strategy,
    strategy_reason,
    llm_response=None,
    validation_passed=None,
    fallback_used=0,
    response_latency=None
):
    """
    Save updated mastery and the corresponding interaction
    together in one database transaction.
    """

    with get_connection() as connection:

        # Update the latest mastery for this student and skill.
        connection.execute(
            """
            INSERT INTO student_skill_mastery
            (student_id, skill_id, mastery)
            VALUES (?, ?, ?)
            ON CONFLICT(student_id, skill_id)
            DO UPDATE SET
                mastery = excluded.mastery,
                updated_at = CURRENT_TIMESTAMP
            """,
            (student_id, skill_id, mastery_after)
        )

        # Save the complete interaction and adaptation trace.
        cursor = connection.execute(
            """
            INSERT INTO interactions (
                student_id,
                skill_id,
                question,
                student_answer,
                correct,
                mastery_before,
                mastery_after,
                mastery_level,
                strategy,
                strategy_reason,
                llm_response,
                validation_passed,
                fallback_used,
                response_latency
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                student_id,
                skill_id,
                question,
                student_answer,
                correct,
                mastery_before,
                mastery_after,
                mastery_level,
                strategy,
                strategy_reason,
                llm_response,
                validation_passed,
                fallback_used,
                response_latency
            )
        )

        return cursor.lastrowid


def get_interaction_history(student_id, skill_id=None):
    """Retrieve a student's interactions, optionally for one skill."""

    with get_connection() as connection:

        if skill_id is None:
            rows = connection.execute(
                """
                SELECT *
                FROM interactions
                WHERE student_id = ?
                ORDER BY interaction_id
                """,
                (student_id,)
            ).fetchall()

        else:
            rows = connection.execute(
                """
                SELECT *
                FROM interactions
                WHERE student_id = ? AND skill_id = ?
                ORDER BY interaction_id
                """,
                (student_id, skill_id)
            ).fetchall()

    return [dict(row) for row in rows]
