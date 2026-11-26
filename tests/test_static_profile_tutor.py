
import unittest
from unittest.mock import patch

from services.static_profile_tutor import StaticProfileTutor


class TestStaticProfileTutor(unittest.TestCase):

    def setUp(self):
        self.tutor = StaticProfileTutor()

        self.profile = {
            "linear_equations": 0.35,
            "fractions": 0.80,
            "algebra": 0.55,
        }

    @patch("services.static_profile_tutor.generate_response")
    def test_successful_generation(self, mock_generate):
        mock_generate.return_value = "Let's examine your first step."

        result = self.tutor.generate(
            question="Solve 2x + 4 = 10.",
            student_answer="x = 2",
            mastery_profile=self.profile,
            current_skill="linear_equations",
        )

        self.assertEqual(result["system"], "B")
        self.assertEqual(result["system_name"], "static_profile")
        self.assertEqual(
            result["generated_response"],
            "Let's examine your first step."
        )
        self.assertIsNone(result["generation_error"])
        self.assertEqual(result["mastery_profile"]["linear_equations"], 0.35)
        self.assertGreaterEqual(result["latency_seconds"], 0)

        prompt = mock_generate.call_args[0][0]
        self.assertIn("linear_equations", prompt)
        self.assertIn("0.350", prompt)
        self.assertIn("Solve 2x + 4 = 10.", prompt)
        self.assertIn("x = 2", prompt)

    @patch("services.static_profile_tutor.generate_response")
    def test_api_failure_is_recorded(self, mock_generate):
        mock_generate.side_effect = RuntimeError("API unavailable")

        result = self.tutor.generate(
            question="What is 3 + 5?",
            student_answer="8",
            mastery_profile=self.profile,
            current_skill="linear_equations",
        )

        self.assertIsNone(result["generated_response"])
        self.assertEqual(result["generation_error"], "API unavailable")
        self.assertGreaterEqual(result["latency_seconds"], 0)

    @patch("services.static_profile_tutor.generate_response")
    def test_empty_response_is_recorded(self, mock_generate):
        mock_generate.return_value = " "

        result = self.tutor.generate(
            question="What is 3 + 5?",
            student_answer="8",
            mastery_profile=self.profile,
            current_skill="linear_equations",
        )

        self.assertIsNone(result["generated_response"])
        self.assertIsNotNone(result["generation_error"])

    def test_empty_question_is_rejected(self):
        with self.assertRaises(ValueError):
            self.tutor.generate(
                question=" ",
                student_answer="8",
                mastery_profile=self.profile,
                current_skill="linear_equations",
            )

    def test_empty_student_answer_is_rejected(self):
        with self.assertRaises(ValueError):
            self.tutor.generate(
                question="What is 3 + 5?",
                student_answer=" ",
                mastery_profile=self.profile,
                current_skill="linear_equations",
            )

    def test_invalid_mastery_value_is_rejected(self):
        invalid_profile = {
            "linear_equations": 1.5
        }

        with self.assertRaises(ValueError):
            self.tutor.generate(
                question="Solve 2x + 4 = 10.",
                student_answer="x = 2",
                mastery_profile=invalid_profile,
                current_skill="linear_equations",
            )

    def test_current_skill_must_exist_in_profile(self):
        with self.assertRaises(ValueError):
            self.tutor.generate(
                question="Solve 2x + 4 = 10.",
                student_answer="x = 2",
                mastery_profile=self.profile,
                current_skill="geometry",
            )


if __name__ == "__main__":
    unittest.main()
