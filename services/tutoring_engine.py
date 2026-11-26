
import time

from bkt_model import BKTTracker, BKTParams
from services.bkt_config import load_fitted_bkt_params
from pedagogical_supervisor import PedagogicalSupervisor

from database import repository

from services.gemini_service import generate_response
from services.response_validator import validate_response
from services.fallback_templates import get_fallback_response


STRATEGY_INSTRUCTIONS = {
    "hint": (
        "Give a short, targeted hint that helps the student "
        "make progress. Do not reveal the final answer."
    ),

    "guided_question": (
        "Ask a focused question that guides the student to "
        "explain or check their reasoning. Do not reveal "
        "the final answer."
    ),

    "explanation": (
        "Explain the relevant concept and address the "
        "student's error. You may provide a worked "
        "explanation and final answer when appropriate."
    ),

    "independent_practice": (
        "Give the student a new, related practice question. "
        "Do not provide its answer or solution."
    )
}


class TutoringEngine:
    """Coordinates the complete LoopTutor tutoring pipeline."""

    def __init__(
        self,
        tracker=None,
        supervisor=None,
        response_generator=None
    ):
        if tracker is not None:
            self.tracker = tracker
        else:
            fitted_params = load_fitted_bkt_params()
            self.tracker = BKTTracker(fitted_params)

        self.supervisor = supervisor or PedagogicalSupervisor()

        # Dependency injection allows tests to use a mock generator.
        self.response_generator = (
            response_generator or generate_response
        )

    def process_answer(
        self,
        student_id,
        skill_id,
        question,
        student_answer,
        correct,
        expected_answer=None,
        skill_name=None,
        display_name=None
    ):
        """Process one student answer and persist its adaptation trace."""

        # 1. Validate input.
        for name, value in {
            "student_id": student_id,
            "skill_id": skill_id,
            "question": question,
            "student_answer": student_answer
        }.items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string.")

        if not (
            isinstance(correct, bool)
            or (type(correct) is int and correct in (0, 1))
        ):
            raise ValueError("correct must be True, False, 0, or 1.")

        answer_correct = bool(correct)
        correct_value = int(answer_correct)

        # 2. Register student and skill.
        repository.create_student(student_id, display_name)

        repository.create_skill(
            skill_id,
            skill_name or skill_id
        )

        # 3. Restore previously persisted mastery.
        saved_mastery = repository.get_current_mastery(
            student_id,
            skill_id
        )

        if saved_mastery is not None:
            self.tracker.mastery[
                (student_id, skill_id)
            ] = float(saved_mastery)

        # 4. Update BKT mastery.
        mastery_before, mastery_after = self.tracker.update(
            student_id,
            skill_id,
            correct_value
        )

        # 5. Ask the pedagogical supervisor for a strategy.
        decision = self.supervisor.select_strategy(
            mastery=mastery_after,
            last_answer_correct=answer_correct
        )

        strategy = decision["strategy"]

        # 6. Construct the constrained Gemini prompt.
        prompt = f"""
You are the response generator for LoopTutor,
an adaptive mathematics tutoring system.

The pedagogical supervisor has selected this strategy:
{strategy}

Reason for this decision:
{decision["reason"]}

Student mastery level:
{decision["mastery_level"]}

Student's latest answer:
{student_answer}


Original question:
{question}

Required tutoring behaviour:
{STRATEGY_INSTRUCTIONS[strategy]}

Additional requirements:
- Stay focused on the mathematical skill being practised.
- Use clear, age-appropriate language.
- Follow the selected strategy.
- Do not replace or override the supervisor's decision.
- Do not reveal the answer when the strategy prohibits it.
- Keep the response concise.
"""

        # 7. Generate and validate the response.
        start_time = time.perf_counter()
        generation_error = None

        try:
            generated_response = self.response_generator(prompt)

            validation = validate_response(
                response=generated_response,
                strategy=strategy,
                expected_answer=expected_answer
            )

        except Exception as error:
            generated_response = None
            validation = {
                "valid": False,
                "reason": (
                    f"Gemini API error: {type(error).__name__}"
                )
            }
            generation_error = str(error)

        response_latency = round(
            time.perf_counter() - start_time, 3
        )

        # 8. Use a fallback if generation or validation fails.
        fallback_used = not validation["valid"]

        if fallback_used:
            final_response = get_fallback_response(strategy)

            fallback_validation = validate_response(
                response=final_response,
                strategy=strategy,
                expected_answer=expected_answer
            )

            if not fallback_validation["valid"]:
                raise RuntimeError(
                    "Fallback response failed validation: "
                    + fallback_validation["reason"]
                )

            response_source = "Fallback"

        else:
            final_response = generated_response
            response_source = "Gemini"

        # 9. Save the adaptation trace to SQLite.
        interaction_id = repository.save_tutoring_interaction(
            student_id=student_id,
            skill_id=skill_id,
            question=question,
            student_answer=student_answer,
            correct=correct_value,
            mastery_before=mastery_before,
            mastery_after=mastery_after,
            mastery_level=decision["mastery_level"],
            strategy=strategy,
            strategy_reason=decision["reason"],
            llm_response=final_response,
            validation_passed=int(validation["valid"]),
            fallback_used=int(fallback_used),
            response_latency=response_latency
        )

        # 10. Return the result to the application.
        return {
            "student_id": student_id,
            "skill_id": skill_id,
            "mastery_before": mastery_before,
            "mastery_after": mastery_after,
            "supervisor_decision": decision,
            "strategy": strategy,
            "response": final_response,
            "response_source": response_source,
            "validation": validation,
            "fallback_used": fallback_used,
            "response_latency": response_latency,
            "generation_error": generation_error,
            "interaction_id": interaction_id
        }
