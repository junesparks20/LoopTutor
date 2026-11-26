
import re


def normalise_answer(answer):
    """Normalise an answer for basic leakage detection."""
    return re.sub(r"[^a-z0-9]", "", str(answer).lower())


def validate_response(response, strategy, expected_answer=None):
    """
    Validate a Gemini tutoring response.

    Checks:
    1. Response is non-empty.
    2. Strategy is recognised.
    3. Answer leakage for strategies that withhold answers.
    4. Basic strategy adherence using text indicators.
    """

    if not isinstance(response, str) or not response.strip():
        return {
            "valid": False,
            "reason": "Empty or invalid response"
        }

    response_lower = response.lower()

    strategy_indicators = {
        "explanation": [
            "because", "explain", "subtract", "divide",
            "solve", "equation", "substitute", "step"
        ],
        "hint": [
            "hint", "try", "consider", "think",
            "what happens", "start by"
        ],
        "guided_question": [
            "?", "what", "how", "why", "which"
        ],
        "independent_practice": [
            "solve", "try", "practice", "another",
            "new problem"
        ]
    }

    if strategy not in strategy_indicators:
        return {
            "valid": False,
            "reason": "Unknown strategy"
        }

    # Check answer leakage before strategy adherence.
    withholding_strategies = [
        "hint",
        "guided_question",
        "independent_practice"
    ]

    if (
        strategy in withholding_strategies
        and expected_answer is not None
    ):
        answer = normalise_answer(expected_answer)
        response_normalised = normalise_answer(response)

        if answer and answer in response_normalised:
            return {
                "valid": False,
                "reason": "Possible answer leakage"
            }

    # Basic keyword-based strategy adherence.
    indicators = strategy_indicators[strategy]

    if not any(word in response_lower for word in indicators):
        return {
            "valid": False,
            "reason": "Possible strategy non-adherence"
        }

    return {
        "valid": True,
        "reason": "Response passed basic validation"
    }
