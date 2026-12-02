---
paths:
  - "**/*.kt"
  - "**/*.kts"
  - "gradle/**"
---

# Android rules

Homie is a native Kotlin and Compose app for Android, `arm64-v8a` only, minSdk 31, targetSdk 36. Read `docs/ARCHITECTURE.md` and `docs/DATA_MODEL.md` first. Versions here are newer than most training data, so read the current release notes before writing build files.

## Modules

- `:core` is pure Kotlin. No `android.*` imports, no Room, no Compose. Tree rules, phonetic key, matcher, slot parser, HLC clock, change-log model and storage maths live here, so they test fast on the JVM.
- `:data` depends on `:core`. `:voice` and `:ai` depend on `:core` and define interfaces with fakes. `:app` depends on all of them. Nothing depends on `:app`.
- A new file goes in the module that owns the rule. Check `docs/PROJECT_STRUCTURE.md`.

## Room 3

- Use `androidx.room3` with KSP only and coroutines only (suspend functions and `Flow`). No kapt, no RxJava, no LiveData.
- Use `BundledSQLiteDriver` so every phone has the same SQLite with FTS5.
- Every schema change needs a migration and a migration test. Export the schema files and commit them.
- Foreign keys on. Queries that touch the tree go through one DAO, and the tree rules stay in `:core`.

## Data rules

- IDs are random UUIDs stored as text. No integer IDs.
- Times are UTC epoch milliseconds. Never store local time or formatted strings. Format only in the UI.
- Every write to `node`, `alias` or `history` also appends rows to the `change` log and advances the hybrid logical clock (HLC), in the same transaction. A write path that skips the change log is a bug.
- Delete is soft: set `deleted_at`. Trash keeps things for 30 days. History rows are never deleted, and keep a text snapshot of the location on purpose.
- A node holding live children cannot be deleted or become an item, and a node can never be moved inside itself.
- Locations are computed from the tree, never stored.

## Build and dependencies

- Pin every version in `gradle/libs.versions.toml`. No dynamic versions (`+`, `latest`), no `mavenLocal`.
- Prefer the Android platform and the standard library over a new dependency. A new dependency or model needs its licence in `docs/TECH_STACK.md` in the same change.
- Native libraries (SQLite, whisper.cpp, llama.cpp, LiteRT) ship inside the APK, 16 KB aligned. Downloaded files are data only, never code.
- No Google Play services, no Firebase, no ML Kit. Platform APIs such as `SpeechRecognizer`, `TextToSpeech` and AndroidX Palette are fine.
- No exact alarms and no `SCHEDULE_EXACT_ALARM`. Background work is WorkManager only, one daily job at most.
- Models run in the foreground only, one model job at a time. Android 17 limits background memory to 2,048 MiB.
- Photos come from the system camera (`ACTION_IMAGE_CAPTURE` with an explicit URI grant). Do not request the CAMERA permission.
- Android cloud Auto Backup stays off (`dataExtractionRules`).
- Do not log item names, place names, transcripts or photo contents at the default log level.
