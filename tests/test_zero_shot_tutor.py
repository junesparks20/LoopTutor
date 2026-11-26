
import unittest
from unittest.mock import patch

from services.zero_shot_tutor import ZeroShotTutor


class TestZeroShotTutor(unittest.TestCase):

    def setUp(self):
        self.tutor = ZeroShotTutor()

    @patch("services.zero_shot_tutor.generate_response")
    def test_successful_generation(self, mock_generate):
        mock_generate.return_value = "Let's work through this step by step."

        result = self.tutor.generate(
            question="Solve 2x + 4 = 10.",
            student_answer="x = 2",
        )

        self.assertEqual(result["system"], "A")
        self.assertEqual(result["system_name"], "zero_shot")
        self.assertEqual(
            result["generated_response"],
            "Let's work through this step by step."
        )
        self.assertIsNone(result["generation_error"])
        self.assertGreaterEqual(result["latency_seconds"], 0)

        # Verify that the prompt contains the question and answer.
        prompt = mock_generate.call_args[0][0]
        self.assertIn("Solve 2x + 4 = 10.", prompt)
        self.assertIn("x = 2", prompt)

    @patch("services.zero_shot_tutor.generate_response")
    def test_api_failure_is_recorded(self, mock_generate):
        mock_generate.side_effect = RuntimeError("API unavailable")

        result = self.tutor.generate(
            question="What is 3 + 5?",
            student_answer="8",
        )

        self.assertIsNone(result["generated_response"])
        self.assertEqual(result["generation_error"], "API unavailable")
        self.assertGreaterEqual(result["latency_seconds"], 0)

    @patch("services.zero_shot_tutor.generate_response")
    def test_empty_response_is_recorded(self, mock_generate):
        mock_generate.return_value = "   "

        result = self.tutor.generate(
            question="What is 3 + 5?",
            student_answer="8",
        )

        self.assertIsNone(result["generated_response"])
        self.assertIsNotNone(result["generation_error"])

    def test_empty_question_is_rejected(self):
        with self.assertRaises(ValueError):
            self.tutor.generate(
                question=" ",
                student_answer="8",
            )

    def test_empty_student_answer_is_rejected(self):
        with self.assertRaises(ValueError):
            self.tutor.generate(
                question="What is 3 + 5?",
                student_answer=" ",
            )


if __name__ == "__main__":
    unittest.main()
