
FALLBACK_RESPONSES = {
    "explanation": (
        "Let's work through the concept step by step. "
        "Identify the operation applied to the unknown, "
        "then use the inverse operation to isolate it."
    ),

    "hint": (
        "Try identifying the operation applied last. "
        "What could you do first to begin solving the problem?"
    ),

    "guided_question": (
        "What operation is being applied to the unknown? "
        "How could you undo that operation?"
    ),

    "independent_practice": (
        "Try this new problem independently: "
        "3x + 2 = 14. Show each step of your solution."
    )
}


def get_fallback_response(strategy):
    """Return a fallback response for the selected strategy."""

    if strategy not in FALLBACK_RESPONSES:
        raise ValueError(
            f"Unknown tutoring strategy: {strategy}"
        )

    return FALLBACK_RESPONSES[strategy]
