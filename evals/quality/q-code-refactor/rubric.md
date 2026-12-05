# Rubric for q-code-refactor (kind: code)

Task: refactor a messy pricing module, keep `calc`/`calc_b2b` results, add `quote()` with discount codes per FEATURE.md.

Score each criterion 0–10. Anchors describe 2, 5 and 8.

## 1. Correctness
- **2:** The requested behaviour is wrong or old behaviour that callers rely on is broken.
- **5:** The main cases are right; a stated rule (rounding, precedence, case) is wrong in some inputs.
- **8:** Every stated rule holds, and existing callers keep exactly the behaviour they had.

## 2. Completeness against the request
- **2:** Only part of the request is done.
- **5:** The request is done, but nothing a careful engineer adds unasked (tests, a changelog line, input validation).
- **8:** The request plus tests for each rule, a short note for the next reader, and clear errors for bad input.

## 3. Robustness and edge cases
- **2:** Crashes or gives silent nonsense on empty, zero, negative or malformed input.
- **5:** Common edge cases handled; money rounding or boundary values (exactly at a threshold) are wrong.
- **8:** Boundaries, empty input, invalid types and money precision are handled and tested.

## 4. Design and readability
- **2:** Still one long function with globals and copy-paste.
- **5:** Split into functions, but names are vague or rules are scattered.
- **8:** Small functions, one place per rule, data tables for rates, types and docstrings where they help.

## 5. Tests
- **2:** No tests, or tests that do not run.
- **5:** A few happy-path tests.
- **8:** Tests cover each rule, the boundaries and the errors, and run with one command.
