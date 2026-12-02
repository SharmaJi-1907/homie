---
paths:
  - "ai/**"
  - "voice/**"
---

# AI and voice rules

Homie's promise is that everything works on the phone and the app still works without AI. These rules protect that promise. Engines and tiers are in `docs/ARCHITECTURE.md`.

## On the phone

- Speech engine A uses only `SpeechRecognizer.createOnDeviceSpeechRecognizer`, after `isOnDeviceRecognitionAvailable()` is true. Never `createSpeechRecognizer` (it may stream audio to servers) and never the keyboard's voice button.
- Read aloud uses Android `TextToSpeech` only with a voice whose `isNetworkConnectionRequired()` is false.
- No cloud SDKs, API keys, telemetry, Play services or ML Kit. Never send photos, audio, item names or place names off the phone.
- Models run in the foreground only, one model job at a time. Put a timeout on every call.

## Downloads

- A model file downloads only after a person taps "download", never during a request and never in the background.
- The source is this project's GitHub Releases. Write to the final file with resume, and check its SHA-256 before use. A failed check deletes the file.
- Downloaded files are data. Code and native libraries ship in the APK.
- Show the file size and the licence before the download starts.

## Optional

- Every AI feature has a manual path that works with no model. Build the manual path first.
- When a model is missing, fails or times out, return a clear "not available" result. Never crash and never block the screen.

## Suggestions, not facts

- Model output is a suggestion. Show it and save it only after the person confirms or edits it.
- Record where a value came from (`typed`, `voice`, `correction`, `model`) so a wrong guess can be found and fixed.
- Parse model output into a typed result. If it does not validate, fall back to the manual path.

## Testable

- Put each engine behind an interface (`SpeechEngine`, `Speaker`, `Tagger`) with a real implementation and a fake in the same module.
- Tests use the fakes. No test may need a microphone, a model file, a phone or the internet.

## Licences

- Weights must be Apache-2.0, MIT, BSD or similar, and allow redistribution and commercial use. Check the weights' licence, which is often different from the code's.
- CC-BY-4.0 is allowed only for separately downloaded files, with attribution on the in-app licences screen and in `docs/TECH_STACK.md`.
- Not allowed: CC-BY-SA, non-commercial or research-only, OpenRAIL, custom licences, GPL, AGPL, Ultralytics YOLO. Do not ship a model trained on non-commercial data (for example SLURP audio).
- Record every model, its exact version, size, licence and training-data note in `docs/TECH_STACK.md`.
