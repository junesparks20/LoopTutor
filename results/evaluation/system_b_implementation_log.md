# System B — Static-profile LLM Baseline

## Implementation status
Initial implementation and verification completed.

## Files created
- `services/static_profile_tutor.py`
- `tests/test_static_profile_tutor.py`

## Unit testing
Command:
`python -m unittest tests.test_static_profile_tutor -v`

Result:
- 7 tests passed.
- 0 failures.
- 0 errors.

Tests covered:
1. Successful response generation.
2. API failure handling.
3. Empty response handling.
4. Empty question rejection.
5. Empty student answer rejection.
6. Invalid mastery-value rejection.
7. Current skill must exist in mastery profile.

## Live Gemini test

Test question: Solve 2x + 4 = 10.

Student answer: x = 2.

Static mastery profile:
- linear_equations: 0.35
- fractions: 0.80
- algebra: 0.55

Generated response:

"What do you think our first step should be to get the term with x (which is 2x) by itself on the left side?"

Latency: 7.765 seconds.

Generation error: None.

Result: Successful live Gemini API call using the supplied static mastery profile.

## Important limitations
- The profile was supplied manually for this functionality test.
- Its use across a complete evaluation sequence has not yet been verified.
- This is one live functionality test, not a tutoring-quality evaluation.
- The response is not part of the research evaluation dataset.
- No dynamic BKT updates, deterministic supervisor, response validator, or fallback templates are used.

## Status
System B implementation and initial verification completed. Full comparative evaluation pending.