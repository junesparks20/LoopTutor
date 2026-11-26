
"""
System B: Static-profile LLM tutoring baseline.

The LLM receives a fixed student mastery profile and independently
decides how to help the student.

The profile is not updated by this service.
No BKT tracker, deterministic pedagogical supervisor,
response validator, fallback templates, or SQLite are used.
"""

import time
from typing import Any, Dict

from services.gemini_service import generate_response


class StaticProfileTutor:
    """An LLM tutor that uses a fixed student mastery profile."""

    def generate(
        self,
        question: str,
        student_answer: str,
        mastery_profile: Dict[str, float],
        current_skill: str,
    ) -> Dict[str, Any]:
        """
        Generate a response using the question, student answer,
        and a fixed mastery profile.

        mastery_profile maps skill names to mastery estimates
        between 0.0 and 1.0.
        """

        if not isinstance(question, str) or not question.strip():
            raise ValueError("question must be a non-empty string")

        if not isinstance(student_answer, str) or not student_answer.strip():
            raise ValueError("student_answer must be a non-empty string")

        if not isinstance(current_skill, str) or not current_skill.strip():
            raise ValueError("current_skill must be a non-empty string")

        if not isinstance(mastery_profile, dict) or not mastery_profile:
            raise ValueError("mastery_profile must be a non-empty dictionary")

        for skill, mastery in mastery_profile.items():
            if not isinstance(skill, str) or not skill.strip():
                raise ValueError("Every mastery profile skill must have a name")

            if (
                isinstance(mastery, bool)
                or not isinstance(mastery, (int, float))
                or not 0.0 <= mastery <= 1.0
            ):
                raise ValueError(
                    f"Mastery for '{skill}' must be a number between 0 and 1"
                )

        # Create a snapshot so later changes to the caller's dictionary
        # do not alter the profile recorded by this generation call.
        profile_snapshot = {
            skill: float(mastery)
            for skill, mastery in mastery_profile.items()
        }

        profile_text = "\n".join(
            f"- {skill}: {mastery:.3f}"
            for skill, mastery in profile_snapshot.items()
        )

        current_mastery = profile_snapshot.get(current_skill)

        if current_mastery is None:
            raise ValueError(
                "The current_skill must be present in mastery_profile"
            )

        prompt = f"""
You are a helpful mathematics tutor.

You have been given a fixed snapshot of a student's estimated
mastery across skills. Use this information to tailor your help.
You must independently decide what teaching approach is appropriate.
Do not follow a predetermined strategy supplied by another system.

Student mastery profile (fixed snapshot):
{profile_text}

Current skill: {current_skill}
Estimated mastery of current skill: {current_mastery:.3f}

Question: {question}

Student's answer: {student_answer}

Respond directly to the student with clear, student-friendly guidance.
Do not simply assume the answer is correct or incorrect.
Do not reveal or invent a correct answer that is not supported
by the information provided.
"""

        start_time = time.perf_counter()

        try:
            response = generate_response(prompt)
            latency = time.perf_counter() - start_time

            if not isinstance(response, str) or not response.strip():
                return {
                    "system": "B",
                    "system_name": "static_profile",
                    "generated_response": None,
                    "mastery_profile": profile_snapshot,
                    "latency_seconds": latency,
                    "generation_error": (
                        "The LLM returned an empty or invalid response."
                    ),
                }

            return {
                "system": "B",
                "system_name": "static_profile",
                "generated_response": response.strip(),
                "mastery_profile": profile_snapshot,
                "latency_seconds": latency,
                "generation_error": None,
            }

        except Exception as exc:
            latency = time.perf_counter() - start_time

            return {
                "system": "B",
                "system_name": "static_profile",
                "generated_response": None,
                "mastery_profile": profile_snapshot,
                "latency_seconds": latency,
                "generation_error": str(exc),
            }
