
from services.response_validator import validate_response


# Test 1: Valid explanation
test_1 = validate_response(
    response="Subtract 3 from both sides. Then divide by 2.",
    strategy="explanation",
    expected_answer="x = 4"
)
assert test_1["valid"] is True
print("Valid explanation: PASS")


# Test 2: Answer leakage
test_2 = validate_response(
    response="The correct answer is x = 4. Well done!",
    strategy="hint",
    expected_answer="x = 4"
)
assert test_2["valid"] is False
assert test_2["reason"] == "Possible answer leakage"
print("Answer leakage detection: PASS")


# Test 3: Strategy non-adherence
test_3 = validate_response(
    response="The answer is incorrect.",
    strategy="hint",
    expected_answer="x = 4"
)
assert test_3["valid"] is False
assert test_3["reason"] == "Possible strategy non-adherence"
print("Strategy non-adherence detection: PASS")


# Test 4: Empty response
test_4 = validate_response(
    response="",
    strategy="explanation"
)
assert test_4["valid"] is False
print("Empty response detection: PASS")


# Test 5: Unknown strategy
test_5 = validate_response(
    response="Try this question.",
    strategy="unknown_strategy"
)
assert test_5["valid"] is False
assert test_5["reason"] == "Unknown strategy"
print("Unknown strategy rejection: PASS")
