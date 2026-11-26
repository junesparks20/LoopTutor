
from uuid import uuid4

from database.repository import (
    create_student,
    create_skill,
    get_current_mastery,
    save_tutoring_interaction,
    get_interaction_history
)


def test_database_repository():

    # Generate unique IDs so previous test runs cannot affect this test
    test_id = uuid4().hex
    student_id = f"database_test_student_{test_id}"
    skill_id = f"database_test_skill_{test_id}"

    # Register student and skill
    create_student(student_id, "Database Test Student")
    create_skill(skill_id, "Database Test Skill")

    # Save a sample interaction
    interaction_id = save_tutoring_interaction(
        student_id=student_id,
        skill_id=skill_id,
        question="Solve 2x + 3 = 11",
        student_answer="x = 5",
        correct=0,
        mastery_before=0.30,
        mastery_after=0.1932,
        mastery_level="low",
        strategy="explanation",
        strategy_reason="Low mastery and incorrect answer.",
        llm_response="Let's work through the equation step by step.",
        validation_passed=1,
        fallback_used=0,
        response_latency=2.5
    )

    # Verify mastery
    mastery = get_current_mastery(student_id, skill_id)

    # Verify interaction history
    history = get_interaction_history(student_id, skill_id)

    assert mastery is not None
    assert abs(mastery - 0.1932) < 0.000001

    assert len(history) == 1
    assert history[0]["interaction_id"] == interaction_id
    assert history[0]["strategy"] == "explanation"
    assert history[0]["correct"] == 0

    print("Student registration: PASS")
    print("Skill registration: PASS")
    print("Mastery persistence: PASS")
    print("Interaction history: PASS")
    print("Adaptation trace persistence: PASS")


if __name__ == "__main__":
    test_database_repository()
