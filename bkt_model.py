from dataclasses import dataclass


@dataclass
class BKTParams:
    """The four BKT parameters. Defaults are ILLUSTRATIVE, not data-estimated."""
    p_init: float = 0.30   # P(L0): already knew the skill
    p_learn: float = 0.15  # P(T):  learns after an opportunity
    p_guess: float = 0.20  # P(G):  correct without knowing
    p_slip: float = 0.10   # P(S):  wrong despite knowing


class BKTTracker:
    """Tracks mastery separately for every (student, skill) pair."""

    def __init__(self, params: BKTParams = None):
        self.params = params if params is not None else BKTParams()
        # Dictionary: (student_id, skill) -> current mastery probability
        self.mastery = {}

    def get_mastery(self, student, skill):
        """Return current mastery; a new pair starts at P(L0)."""
        return self.mastery.get((student, skill), self.params.p_init)

    def update(self, student, skill, correct):
        """Process one answer. Returns (mastery_before, mastery_after)."""
        p = self.params
        before = self.get_mastery(student, skill)

        # Step 1: Bayes update using the observed answer
        if correct == 1:
            numerator = before * (1 - p.p_slip)
            denominator = numerator + (1 - before) * p.p_guess
        else:
            numerator = before * p.p_slip
            denominator = numerator + (1 - before) * (1 - p.p_guess)
        given_evidence = numerator / denominator

        # Step 2: chance of learning during this attempt
        after = given_evidence + (1 - given_evidence) * p.p_learn

        self.mastery[(student, skill)] = after
        return before, after