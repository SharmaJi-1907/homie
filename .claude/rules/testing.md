---
paths:
  - "**/src/test/**"
  - "**/src/androidTest/**"
  - "**/*.kt"
---

# Testing rules

- Put rules and logic in `:core` and test them with plain JVM tests. They run in seconds with no phone. `:data` tests that need Android go in `src/androidTest`, and are the exception.
- No test may need the network, a microphone, a model file or a real camera. Use the fakes in `:voice` and `:ai`.
- Use a temporary or in-memory database in tests. Never use a real household's data or backup.
- Write tests with a fixed clock and fixed IDs so results repeat.
- Name tests after the behaviour: `moving a box moves what is inside`, not `test2`.
- Assert on what the person would notice (the card shown, the place returned, the file on disk), not on internal calls.
- Every change comes with a test. For a bug, first write the test that fails because of it.
- Every schema change comes with a migration test.
- Matching and speech parsing are tested with sentence tables: input in Devanagari, Latin and mixed script, and the expected item and place.
- Before saying work is done, run `./gradlew check` (unit tests, Android lint, Spotless) and report the real output. If something fails, say so and show it. For a screen change, also load it at phone width and at the largest font.
- The frozen Python prototype has its own tests: `cd prototype && PYTHONPATH= ../.venv/bin/pytest -q`. Do not add to them.
