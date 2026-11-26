
import os

from types import SimpleNamespace
from unittest.mock import patch

from services.gemini_service import (
    generate_response,
    MODEL_ID
)


class FakeInteractions:

    def create(self, model, input):
        assert model == MODEL_ID
        assert input == "Explain a linear equation."

        return SimpleNamespace(
            output_text=(
                "A linear equation has a variable "
                "with power one."
            )
        )


class FakeGeminiClient:

    def __init__(self, **kwargs):
        self.interactions = FakeInteractions()


# Test 1: Successful simulated Gemini response.
with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
    with patch(
        "services.gemini_service.genai.Client",
        FakeGeminiClient
    ):
        response = generate_response(
            "Explain a linear equation."
        )

        assert isinstance(response, str)
        assert len(response) > 0

        print("Mock Gemini response: PASS")


# Test 2: Empty prompt rejection.
try:
    generate_response("")
    raise AssertionError("Empty prompt was not rejected.")

except ValueError:
    print("Empty prompt rejection: PASS")


print("Gemini service tests completed.")
