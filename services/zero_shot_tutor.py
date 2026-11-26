
"""
System A: Zero-shot LLM tutoring baseline.

This baseline sends only the question and student's answer
to the existing Gemini response generator.

It does not use BKT, a mastery profile, a pedagogical
supervisor, response validation, fallback templates, or SQLite.
"""

import time
from typing import Any, Dict, Optional

from services.gemini_service import generate_response


class ZeroShotTutor:
    """A direct LLM tutoring baseline with no explicit adaptation."""

    def generate(
        self,
        question: str,
        student_answer: str,
    ) -> Dict[str, Any]:
        """
        Generate a tutoring response from the question and
        student's answer alone.

        Returns a result dictionary containing the response,
        latency, and any generation error.
        """

        if not isinstance(question, str) or not question.strip():
            raise ValueError("question must be a non-empty string")

        if not isinstance(student_answer, str) or not student_answer.strip():
            raise ValueError("student_answer must be a non-empty string")

        prompt = f"""
You are a helpful mathematics tutor.

A student is working on the following question:

Question: {question}

The student's answer: {student_answer}

Respond directly to the student. Help them understand the
question and make progress. Do not simply assume their answer
is correct or incorrect. Do not invent information that is
not supported by the question.

Write a clear, student-friendly tutoring response.
"""

        start_time = time.perf_counter()

        try:
            response = generate_response(prompt)
            latency = time.perf_counter() - start_time

            if not isinstance(response, str) or not response.strip():
                return {
                    "system": "A",
                    "system_name": "zero_shot",
                    "generated_response": None,
                    "latency_seconds": latency,
                    "generation_error": "The LLM returned an empty or invalid response.",
                }

            return {
                "system": "A",
                "system_name": "zero_shot",
                "generated_response": response.strip(),
                "latency_seconds": latency,
                "generation_error": None,
            }

        except Exception as exc:
            latency = time.perf_counter() - start_time

            return {
                "system": "A",
                "system_name": "zero_shot",
                "generated_response": None,
                "latency_seconds": latency,
                "generation_error": str(exc),
            }
