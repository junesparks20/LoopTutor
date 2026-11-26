
from unittest.mock import patch

from services.tutoring_engine import TutoringEngine


def run_engine_test(mock_response=None, simulate_api_error=False):

    def fake_generator(prompt):
        if simulate_api_error:
            raise RuntimeError("Simulated API failure")

        return mock_response

    with patch("services.tutoring_engine.repository.create_student"), \
         patch("services.tutoring_engine.repository.create_skill"), \
         patch(
             "services.tutoring_engine.repository.get_current_mastery",
             return_value=None
         ), \
         patch(
             "services.tutoring_engine.repository.save_tutoring_interaction",
             return_value=123
         ):

        engine = TutoringEngine(
            response_generator=fake_generator
        )

        return engine.process_answer(
            student_id="engine_test_student",
            skill_id="linear_equations",
            question="Solve 2x + 3 = 11.",
            student_answer="x = 5",
            correct=0,
            expected_answer="x = 4"
        )


# TEST 1: Successful Gemini response.
result_1 = run_engine_test(
    mock_response=(
        "Let's work through the equation step by step. "
        "First, subtract 3 from both sides."
    )
)

assert result_1["response_source"] == "Gemini"
assert result_1["fallback_used"] is False
assert result_1["strategy"] == "explanation"

print("Successful Gemini pipeline: PASS")


# TEST 2: Invalid Gemini response triggers fallback.
result_2 = run_engine_test(
    mock_response="The answer is incorrect."
)

assert result_2["response_source"] == "Fallback"
assert result_2["fallback_used"] is True

print("Invalid response fallback: PASS")


# TEST 3: API failure triggers fallback.
result_3 = run_engine_test(
    simulate_api_error=True
)

assert result_3["response_source"] == "Fallback"
assert result_3["fallback_used"] is True

print("API failure fallback: PASS")


# TEST 4: Invalid correctness input is rejected.
engine = TutoringEngine(
    response_generator=lambda prompt: "Test response."
)

try:
    engine.process_answer(
        student_id="test_student",
        skill_id="linear_equations",
        question="Solve 2x + 3 = 11.",
        student_answer="x = 5",
        correct=2
    )

    raise AssertionError("Invalid correctness value was accepted.")

except ValueError:
    print("Invalid correctness rejection: PASS")


print("\nALL TUTORING ENGINE TESTS COMPLETED.")
