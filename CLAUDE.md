# Homie

A household memory for Android. It remembers where a family keeps its things: clothes, groceries, accessories, papers, gadgets. The main user is a non-technical mother who speaks Hindi and Hinglish: she taps "रख दिया" (put away) or "कहाँ है?" (ask) and speaks. It runs entirely on the phone, with no server, account or cost. Open source, MIT-licensed. Why it is built this way: [decision 0006](docs/decisions/0006-phone-only-android-app.md).

**Status:** week 0. The Gradle skeleton exists (`:app :core :data :voice :ai`) and `./gradlew check` passes; the package is `io.github.sharmaji1907.homie` (GitHub: SharmaJi-1907). See week 0 in [ROADMAP.md](docs/ROADMAP.md). The old Python server is frozen in `prototype/`.

## Rules that override everything else

1. **Nothing leaves the phone by default.** No cloud APIs, API keys, telemetry, analytics, ads, remote fonts, Google Play services SDKs or ML Kit. Allowed network use is limited to:
   - update checks and downloads from the project's GitHub Releases, which the person turns on
   - model files, which the person taps to download
   - the Hindi speech pack Android downloads during setup

   Any other online feature is off by default, labelled in the app, and sends the minimum.
2. **AI is optional.** Every feature has a manual path (tap or type) that works with no model and no speech engine. Build that path first. Model output is a suggestion she confirms, never a fact written straight to the database.
3. **Permissive licences only.** Code and weights in the APK: MIT, BSD, Apache-2.0, ISC or similar. CC-BY-4.0 is allowed only for separately downloaded model or data files, with attribution. No GPL, AGPL, non-commercial, OpenRAIL or custom licences. Not allowed: Ultralytics, Gemma-terms models, ML Kit, and `abhishekgautamm/whisper-base-hinglish` in any release.
4. **The household's data is private.** Never commit or paste backups, exports, photos, `data/` or anything copied from a family phone. Use made-up test data.
5. **Docs first.** Before building a feature, read its section in `docs/PRD.md` and `docs/ARCHITECTURE.md`. Update the affected doc in the same change.
6. **Fit in 2 GB.** Everything Homie stores on a phone, models and photos included, stays inside the budget in `docs/ARCHITECTURE.md`.

When a request conflicts with one of these, stop and say so instead of working around it.

## Commands

These work from the repository root. Gradle finds the SDK through `local.properties` (git-ignored) or `ANDROID_HOME`.

| Task | Command |
|---|---|
| Build a debug APK | `./gradlew :app:assembleDebug` |
| All checks (tests, lint, format) | `./gradlew check` |
| Unit tests | `./gradlew test` |
| One test | `./gradlew :core:test --tests "*PhoneticKeyTest*"` |
| Format | `./gradlew spotlessApply` |
| Install on a connected phone | `adb install -r app/build/outputs/apk/debug/app-debug.apk` |
| Frozen Python prototype | `cd prototype && PYTHONPATH= ../.venv/bin/pytest -q` |

`PYTHONPATH=` is needed on this laptop because a ROS install leaks into Python.

## Definition of done

A change is done when all of these are true. Report the real output, and if something fails, say so.

- `./gradlew check` passes, including a new test for the change.
- For a screen change: tried on the owner's test phone over USB, at normal and at the largest font size. There is no emulator on the laptop, to save disk.
- Storage and APK size are still inside the budget.
- The matching doc is updated.

## Where to look

| Need | Read |
|---|---|
| What to build and why | `docs/PRD.md` |
| How the parts fit, voice, AI, sync, the storage budget | `docs/ARCHITECTURE.md` |
| Tools, models and their licences | `docs/TECH_STACK.md` |
| Tables and their rules | `docs/DATA_MODEL.md` |
| Interfaces between modules, backup format, sync protocol | `docs/API.md` |
| What ships when | `docs/ROADMAP.md` |
| Where a new file goes | `docs/PROJECT_STRUCTURE.md` |
| Evidence behind the choices | `reports/Homie phone-only.md` |

Rules for specific folders load on their own from `.claude/rules/`: android, ui, ai and voice, testing, and privacy and licensing.

## Easy to get wrong

- **Versions are newer than your training data.** AGP 9.5, Room 3 (`androidx.room3`, KSP only, coroutines only), Compose 1.13. Read current release notes before writing build files, and pin every version in `gradle/libs.versions.toml`.
- **IDs are UUID strings, not integers.** Every write also appends a `change` row with the `device_id`, a sequence number and a hybrid logical clock, so v1.2 can sync existing data.
- **Deletes are soft.** Set `deleted_at`, keep the item in Trash for 30 days, and never delete history.
- **Times are UTC epoch milliseconds.**
- **Locations are computed from the tree, not stored.** History rows keep a text snapshot of the location on purpose.
- **Only places and containers hold things,** and a node can never be moved inside itself.
- **Speech:** call only `createOnDeviceSpeechRecognizer`, after `isOnDeviceRecognitionAvailable()`. Never call `createSpeechRecognizer` (it may stream audio to Google), and never use the keyboard's voice button.
- **Search uses the phonetic key in `:core`,** not a SQLite tokenizer. SQLite splits Devanagari words at vowel signs.
- **The button decides put-away or ask.** The parser only fills the item and place slots. Nothing is saved before she taps "हाँ".
- **Photos:** take them with the system camera (`ACTION_IMAGE_CAPTURE`, explicit URI grants, no CAMERA permission). Store WebP at 1024 px, quality 75, plus a 256 px thumbnail, named by SHA-256. Never keep the camera original.
- **Native libraries ship inside the APK,** 16 KB aligned. Downloaded files are data only.
- **Models run in the foreground only, one at a time.** Android 17 caps a 6 GB phone at 4,096 MiB visible and 2,048 MiB background.
- **Use WorkManager, never exact alarms.**
- **Strings live in `res/values*/strings.xml`.** Hindi is the default, with Hinglish and English selectable. Avoid gendered first-person verbs.
- **The signing keystore is never committed.** Losing it ends updates for good, so keep two offline copies.
- **`prototype/` is frozen reference.** Do not extend it.
- **The laptop is short of disk.** Build here, test on the owner's phone over USB; no emulator. Keep the laptop footprint in the budget in `docs/DEVELOPMENT.md` (section 2) and check `df -h ~` before any large download.

## Working style

- One roadmap item at a time, in small changes.
- Prefer the Android platform and AndroidX over a new dependency. Check every new dependency's licence and add it to `docs/TECH_STACK.md`.
- Keep logic in the pure-Kotlin `:core` module so it is tested on the laptop without a phone.
