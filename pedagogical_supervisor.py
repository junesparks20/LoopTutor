
import math


class PedagogicalSupervisor:
    """
    Rule-based pedagogical supervisor for LoopTutor.

    Inputs:
        - Student mastery probability from BKT
        - Whether the latest answer was correct

    Output:
        - Selected teaching strategy
        - Explanation for the decision
    """

    def __init__(
        self,
        low_threshold=0.30,
        emerging_threshold=0.50,
        high_threshold=0.75
    ):
        # Validate threshold values
        thresholds = [
            low_threshold,
            emerging_threshold,
            high_threshold
        ]

        if not all(
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
            for value in thresholds
        ):
            raise ValueError("Thresholds must be finite numbers.")

        if not (
            0 <= low_threshold
            < emerging_threshold
            < high_threshold
            <= 1
        ):
            raise ValueError(
                "Thresholds must be ordered between 0 and 1."
            )

        # Store configurable thresholds
        self.low_threshold = low_threshold
        self.emerging_threshold = emerging_threshold
        self.high_threshold = high_threshold

    def get_mastery_level(self, mastery):
        """Identify the student's mastery category."""

        if (
            not isinstance(mastery, (int, float))
            or isinstance(mastery, bool)
            or not math.isfinite(mastery)
            or not 0 <= mastery <= 1
        ):
            raise ValueError(
                "Mastery must be a finite number between 0 and 1."
            )

        if mastery < self.low_threshold:
            return "low"

        elif mastery < self.emerging_threshold:
            return "emerging"

        elif mastery < self.high_threshold:
            return "developing"

        else:
            return "high"

    def select_strategy(self, mastery, last_answer_correct):
        """Select a teaching strategy using deterministic rules."""

        if not isinstance(last_answer_correct, bool):
            raise ValueError(
                "last_answer_correct must be True or False."
            )

        mastery_level = self.get_mastery_level(mastery)

        if mastery_level == "low":

            if not last_answer_correct:
                strategy = "explanation"
                reason = (
                    "Low mastery and an incorrect answer indicate "
                    "a need for conceptual support."
                )
            else:
                strategy = "guided_question"
                reason = (
                    "Low mastery despite a correct answer suggests "
                    "that understanding should be checked."
                )

        elif mastery_level in ("emerging", "developing"):

            if not last_answer_correct:
                strategy = "hint"
                reason = (
                    "Emerging or developing mastery with an incorrect "
                    "answer calls for a scaffolded hint."
                )
            else:
                strategy = "guided_question"
                reason = (
                    "A correct answer at this mastery level can be "
                    "followed by guided questioning to strengthen understanding."
                )

        else:  # High mastery

            if not last_answer_correct:
                strategy = "hint"
                reason = (
                    "High estimated mastery with an incorrect answer "
                    "calls for targeted support."
                )
            else:
                strategy = "independent_practice"
                reason = (
                    "High mastery and a correct answer support "
                    "moving to independent practice."
                )

        return {
            "mastery": float(mastery),
            "mastery_level": mastery_level,
            "last_answer_correct": last_answer_correct,
            "strategy": strategy,
            "reason": reason
        }
