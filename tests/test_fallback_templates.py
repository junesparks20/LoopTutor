
from services.fallback_templates import get_fallback_response


strategies = [
    "explanation",
    "hint",
    "guided_question",
    "independent_practice"
]

# Test all four fallback responses.
for strategy in strategies:
    response = get_fallback_response(strategy)

    assert isinstance(response, str)
    assert len(response.strip()) > 0

    print(f"{strategy}: PASS")


# Test rejection of an unknown strategy.
try:
    get_fallback_response("unknown_strategy")
    raise AssertionError("Unknown strategy was not rejected.")

except ValueError:
    print("Unknown strategy rejection: PASS")
