# Homie phone-only: shared spec for the docs rewrite (30 Nov 2026)

Every doc writer follows this sheet. Where it is silent, follow `reports/Homie phone-only.md`. If the two disagree, this sheet wins. Do not invent versions, numbers or URLs: copy them from the report or the notes in `research_notes/Homie phone-only/`, keeping their labels (measured, vendor-claimed, estimate).

## The product in one paragraph

Homie is a free, open-source (MIT) Android app that remembers where a household keeps its things: clothes, groceries, accessories, papers, gadgets. It runs entirely on the phone. There is no server, no account and no cost. The main user is a non-technical mother who speaks Hindi and Hinglish. She taps one of two giant buttons, "रख दिया / Rakh diya" (put away) or "कहाँ है? / Kahan hai?" (ask), and speaks. Homie shows one confirm card with the photo, the item and the place, reads it aloud, and saves only after she taps "हाँ". Answers always show the photo, the full place and how long ago the thing was put there. Everything works offline. AI is optional and only suggests.

## Who and what hardware

- **Phones:** two. The owner's and the mother's. Both Android 17 class, 6 GB RAM or more, mid-range processors. A third phone with 4 GB is out of scope.
- **Storage:** at most 2 GB on each phone for everything. Budget: about 795 MB without optional AI, 983 MB with tier 1, 1,721 MB with tiers 1 and 2 (report section 9; app, update and database sizes are estimates). Photos are capped in megabytes (default 500 MB), not by count. Show "Homie is using N MB of 2 GB".
- **Laptop:** used only to build. It has JDK 21, Node 20, no Android SDK yet. After the build, code lives on GitHub and releases are built by GitHub Actions.
- **v1 inventory lives on the mother's phone.** The owner's phone is for testing and the one-time setup.

## Owner's decisions (accepted 30 Nov 2026, "for now")

| ID | Decision |
|---|---|
| D0 | CLAUDE.md rule 1 becomes: nothing leaves the phone by default. Allowed: user-enabled update checks and downloads from the project's GitHub Releases (app updates, model files), and the Hindi speech pack Android downloads during setup. Any other online feature is off by default, labelled in the UI, and sends the minimum. |
| D1 | No online Gemini smart questions in v1.0 to v1.3. "Aaj kya pehnu?" is rule-based. |
| D2 | CC-BY-4.0 is accepted for separately downloaded model and data files only, with attribution on an in-app licences screen and in `docs/TECH_STACK.md`. CC-BY-SA, non-commercial, OpenRAIL and custom licences stay out. |
| D3 | No ML Kit and no Google Play services SDKs. Fallback: a separate, labelled, off-by-default build only if SigLIP 2 fails on real photos. Platform APIs (`SpeechRecognizer`, `TextToSpeech`, Palette) are not ML Kit and are fine. |
| D4 | Default speech engine decided by the week-0 test: engine A (Android on-device recogniser) if an airplane-mode test and per-app network accounting show nothing leaves the phone and accuracy is good; else engine B. |
| D5 | Hinglish Whisper model decided by the week-0 test: Oriserve Whisper-Hindi2Hinglish-Swift (Apache-2.0 weights, undisclosed training data, recorded as such) or Collabora whisper-base-hindi (CC-BY-4.0) plus transliteration. abhishekgautamm/whisper-base-hinglish is for private testing only and never ships (SLURP audio is CC BY-NC). |
| D6 | v1.0 is single-phone with a sync-ready data model. Sync arrives in v1.2. |
| D7 | Register the package now in Google's free limited-distribution developer account (no fee, up to 50 devices; global verification rollout starts January 2027). The owner does this; it needs the signing key's SHA-256, so the final keystore is created first. |
| D8 | The owner tries Gemini's "remember where you put" (Find Hub, "Remembered" tab) with dummy items before v1.0 scope is frozen. |
| D9 | The mother's phone holds the v1 inventory; the owner does setup in person. |
| D10 | Photo first or voice first for put-away is asked of the mother in week 0. Default design: photo optional, then voice. |

## Platform and build

- Native Kotlin, Jetpack Compose, Android only, `arm64-v8a` only. minSdk 31 (Android 12, needed for `createOnDeviceSpeechRecognizer`); targetSdk 36 for v1.0; test target 37 from v1.2.
- Versions read on 30 Nov 2026 (report section 2): Android Gradle Plugin 9.5.1 (Gradle 9.6.0, JDK 17+, Build-Tools 36.0.0), Compose 1.13.0, Room 3.0.3 (`androidx.room3`, KSP only, coroutines only) with `BundledSQLiteDriver` (androidx.sqlite 2.7.1; arm64 library 1,281,456 bytes, measured, includes FTS5, 16 KB aligned). Pin everything in `gradle/libs.versions.toml`. Claude must read current release notes before writing build files, because these versions are newer than most training data.
- **Repository layout.** Gradle project at the repository root. Modules:
  - `:app`: Android application, Compose UI, navigation, WorkManager jobs, the updater. Package `io.github.sharmaji1907.homie` (owner's GitHub name to be filled in at registration; written as `io.github.sharmaji1907.homie` until then).
  - `:core`: pure Kotlin, no Android imports. Tree rules, phonetic key, matcher, Hinglish slot parser, HLC clock, change-log model, smart-question rules, storage budget maths. Fast JVM tests.
  - `:data`: Room 3 database, DAOs, migrations, photo store (content-addressed files), backup export and import.
  - `:voice`: `SpeechEngine` interface; engine A (Android on-device `SpeechRecognizer`), engine B (whisper.cpp via JNI, Silero VAD); `Speaker` (TextToSpeech). Fakes for tests.
  - `:ai`: optional tiers. `Tagger` interface; tier 0 Palette colour; tier 1 SigLIP 2 on LiteRT; tier 2 Qwen3.5-0.8B on llama.cpp. Model download manager (GitHub Releases, resume, SHA-256 check). Fakes for tests.
  - Later: `:sync` (v1.2).
- **The old Python FastAPI v0.1** is moved to `prototype/` (`prototype/app`, `prototype/tests`, its `pyproject.toml` and `requirements*.txt`). It is frozen reference: the tree rules, search tests and Hinglish stop words came from it. Run with `cd prototype && PYTHONPATH= ../.venv/bin/pytest -q`. Do not extend it.
- **Commands** (the Gradle project is created in week 0, so these do not work yet):
  - Build debug APK: `./gradlew :app:assembleDebug`
  - All checks: `./gradlew check` (unit tests, Android lint, Spotless with ktlint)
  - Unit tests: `./gradlew test`; one test: `./gradlew :core:test --tests "*PhoneticKeyTest*"`
  - Format: `./gradlew spotlessApply`
  - Install on a phone: `adb install -r app/build/outputs/apk/debug/app-debug.apk`
- **CI:** GitHub Actions builds and tests every push; a tagged release builds the signed APK, publishes it with its SHA-256 and a `version.json` to GitHub Releases. The Android SDK is downloaded in CI, never committed. The keystore lives only as a protected secret plus two offline encrypted copies; losing it ends updates.

## Data model (sync-ready from v1.0)

- **IDs** are random UUIDs stored as text, for nodes, history rows and changes. No integer ids.
- **`device` table:** this install's `device_id` (UUID) and a display name ("Mummy's phone"). A restored backup gets a new `device_id`.
- **`node`:** one tree for rooms, shelves, boxes and belongings (decision 0002 still holds). Columns: `id`, `kind` (`place`, `container`, `item`), `name` (display name), `parent_id`, `notes`, `category`, `tags`, `qty`, `expiry` (date, nullable), `photo_hash` (nullable), `colour` (nullable, from Palette), `created_at`, `updated_at`, `deleted_at` (soft delete; Trash for 30 days), `hlc` (clock of the last change). Rules as before: only places and containers hold things; no loops; a node holding live children cannot be deleted or become an item; location is computed from the tree, never stored.
- **`alias`:** every spelling of a node's name. Columns: `id`, `node_id`, `text`, `script` (`latn` or `deva`), `key` (phonetic key, indexed), `source` (`typed`, `voice`, `correction`, `model`), `created_at`, `deleted_at`. Each node has at least its English, Devanagari and Roman forms when known; a correction adds an alias.
- **`history`:** immutable rows. Columns: `id`, `node_id`, `event` (`created`, `moved`, `confirmed` (still here), `not_found` (yahan nahi hai), `found` (mil gaya)), `parent_id`, `location` (text snapshot, kept on purpose), `evidence` (`typed`, `voice`, `photo`), `device_id`, `at` (UTC), `hlc`. History is never deleted when a node is soft-deleted.
- **`change`:** append-only, one row per field edit, written from v1.0 so that v1.2 can sync existing data. Columns: `device_id`, `seq` (per device, increasing), `hlc`, `entity` (`node`, `alias`, `history`), `entity_id`, `field`, `value` (JSON), primary key (`device_id`, `seq`). v1.2 adds `peer` and `sync_state` tables.
- **Merge rules (v1.2):** per-field last-writer-wins by HLC; deletes are tombstones; a move that would create a loop is skipped (replay in clock order, Kleppmann et al.); a box deleted on one phone while something was put in it on the other is kept with a plain note; history never conflicts; clamp clocks more than about 24 hours off and say "check the date on Mummy's phone".
- **Times:** stored as UTC epoch milliseconds; HLC is (physical ms, logical counter, device_id).
- **Photos:** taken with the system camera (`ACTION_IMAGE_CAPTURE`, explicit URI grant flags, no CAMERA permission). Resized to 1024 px long side, WebP lossy quality 75 (about 124 KB each, estimate), plus a 256 px thumbnail. Named by the SHA-256 of the stored bytes: `files/photos/<hash>.webp`, `files/thumbs/<hash>.webp`, app-private. Camera originals are never kept.
- **Not in v1:** expiry lots for groceries, a `wear` table (v1.3), attachments.

## Search and understanding speech

- **Phonetic key in app code** (`:core`), not a SQLite tokenizer. NFC, lower case, aspirates unaspirated, w→v, z→j, long vowels shortened, vowels after the first letter dropped; a table maps Devanagari into the same key space ("charger" → `crgr`, "चार्जर" → `crjr`). Weighted edit distance with cheap confusable pairs (j~g, s~sh, t~d, k~g, b~v).
- Accept a match automatically only at score ≥ 0.85 with a margin ≥ 0.10 over the runner-up; otherwise show up to three photo tiles.
- Run the matcher on every recogniser hypothesis.
- Scan the `alias.key` column; if 3,000 synthetic rows are too slow on the phone, add FTS5 over the Latin key column only.
- **The button decides the intent.** A rule parser only fills slots: about 60 closed-class words (kahan, kahaan, kidhar, mein, ka/ki/ke, rakha, rakh diya, hai, and their spellings) and 8 to 10 sentence shapes ("X Y mein rakha", "X ko Y mein rakh diya", "X kahan hai", "where is X"). No LLM.
- Targets (proposed, measured on the family's own 100 recorded sentences): right item and place on the first card at least 8 in 10; right item in the top three at least 9 in 10.

## Voice

- One `SpeechEngine` interface returning a list of hypotheses, each tagged with its script.
- **Engine A:** only `createOnDeviceSpeechRecognizer` after `isOnDeviceRecognitionAvailable()`. Never `createSpeechRecognizer` (its docs say it is "likely to stream audio to remote servers") and never the keyboard's voice button. Download the Hindi pack during setup. hi-IN with en-IN switching at high precision on Android 14+; household names as biasing strings (unverified that Google honours them).
- **Engine B:** whisper.cpp v1.9.6 (MIT), release build, Hinglish Whisper model (D5) about 55 MB q5_0, decoded with the `en` token for Latin output; Silero VAD (MIT, 2.2 MB) rejects empty clips.
- Push-to-talk, foreground only. Big animated mic, a beep, live text. Every failure ends in "Phir se boliye" or "Likh kar batao".
- **Read aloud:** Android `TextToSpeech` only with a Hindi voice whose `isNetworkConnectionRequired()` is false. Fallback `indic-tiny-tts-hindi` (about 90 MB, MIT code, CC-BY-4.0 weights) as an optional download. Text is always on screen.
- Out: Piper, MMS-TTS, espeak-ng (GPL), Supertonic-3, Moonshine, stock Whisper tiny/base for Hindi, Vosk except as a last-resort Hindi-only fallback.

## AI tiers (all optional, all suggestions the person confirms)

| Tier | What | Size | Licence | When |
|---|---|---|---|---|
| 0 | No model files: clothes colour with AndroidX Palette (about 12 named colours, Hindi names), rule-based smart questions, manual naming | KB | Apache-2.0 | v1.1 |
| 1 | SigLIP 2 base image encoder (LiteRT, FP16) against label embeddings precomputed on the laptop; English labels with a Hindi alias table | 185 MB + about 3 MB | Apache-2.0 | v1.3, optional download |
| 2 | Qwen3.5-0.8B with vision (llama.cpp, GGUF Q4_K_M + 205 MB projector), non-thinking mode, CPU backend, one photo at a time, foreground only | 738 MB | Apache-2.0 | v1.4+, maybe never |
| Bonus | Gemini Nano via AICore only if the phone qualifies | OS-owned | ML Kit terms | Not planned (D3) |

Rejected: Gemma 4 E2B (2.59 GB, too big), Qwen3.5-2B vision (about 1.95 GB), MiniCPM-V 4.7 1B (1.5 to 1.7 GB), Gemma 3/3n (Gemma terms), Moondream 3 (other), ML Kit (D3), Ultralytics, anything GPL/AGPL/NC.

Model files are downloaded on request from GitHub Releases straight to their final file with resume and a SHA-256 check, never during a request and never without the person tapping "download". Native libraries ship inside the APK, 16 KB aligned; downloaded files are data only (Android 17 rule for target 37). Android 17 memory limits on 6 GB phones: 4,096 MiB visible, 2,048 MiB background; run models only in the foreground.

## UX

- Seven screens; she normally sees three: Home, Put away, Ask. Plus Place picker, Item detail, "ध्यान दें" (attention) list, Settings (owner only, behind a long-press or PIN-free hidden entry).
- Home: two halves, "रख दिया / Rakh diya" and "कहाँ है? / Kahan hai?", a thin "ध्यान दें" strip when something needs attention.
- One confirm card, read aloud once, with big "हाँ, ठीक है" and "नहीं" buttons; up to three photo tiles when unsure; 10-second undo. Nothing is saved before Yes.
- Answers: photo, full place, age ("3 din pehle"), and one-tap "मिल गया" (found) and "यहाँ नहीं है" (not here).
- 72 dp main buttons (estimate), text in sp, tested at the largest font. One language at a time, Hindi by default; Hinglish and English selectable. Avoid gendered first-person verbs. All strings in `res/values*/strings.xml`.
- Expiry (v1.1): one daily WorkManager job, one notification, and the in-app "ध्यान दें" list as the source of truth. No exact alarms, no Quick Settings tile, no reliance on Assistant, Gemini or App Actions.

## Updates, distribution, backup

- Signed APKs on GitHub Releases. In-app updater (v1.1): off by default, labelled; a daily WorkManager job on Wi-Fi fetches `version.json` from the latest release, verifies the SHA-256, installs through `PackageInstaller` (`UPDATE_PACKAGES_WITHOUT_USER_ACTION` after the first "Install unknown apps" approval; whether it is silent on these phones is a test). It reveals only the phone's IP address and app version to GitHub.
- Obtainium (GPL-3.0) may be recommended as a separate app, never bundled. F-Droid and IzzyOnDroid revisited at v1.0.
- Backup: "Export backup" streams `homie-backup-YYYY-MM-DD.zip` (database snapshot + photos) to a place she picks through the system file picker; "Import backup" restores and creates a new `device_id`. Android cloud Auto Backup is turned off with `dataExtractionRules`; device-to-device transfer stays on. Remind her to export if she has not for 30 days. Sharing the zip through WhatsApp or e-mail is an opt-in action labelled "this leaves your home".

## Releases

| Release | Build | What the mother can do afterwards | Rough time (estimate, one developer with Claude Code) |
|---|---|---|---|
| Week 0: test spike (not a release) | SDK on laptop, Gradle skeleton, keystore, free developer account (owner), throw-away test app, the week-one test plan (report section 13), Find Hub check (D8) | Nothing yet; she reads labels and says 20 sentences | 1 week |
| v1.0 Put away and ask | Home with two buttons; voice put-away and ask (engine chosen in week 0) with typed fallback; system-camera photo; confirm card with tiles; place picker and new place inline; item detail with history; "mil gaya", "yahan nahi hai", "still here"; move; Trash; export and import backup; storage screen; sync-ready data model and change log | Say where she put something, with a photo; ask where it is; correct a wrong guess; see place and age; type if voice fails | 4 to 6 weeks |
| v1.1 Keeps itself true | Expiry dates, "ध्यान दें" list, one daily notification; undo; Palette colour tag; opt-in updater; read aloud if a local Hindi voice exists; stale marking | Be told what expires soon; hear answers; get fixes without the owner visiting | 2 to 3 weeks |
| v1.2 Two phones | QR pairing, mutual TLS 1.3 with pinned keys, NSD discovery, "Sync now" while both apps are open, last-synced label, conflict notes, target API 37 with `ACCESS_LOCAL_NETWORK` | See what the owner added and the reverse; lose a phone without losing the list | 4 to 5 weeks |
| v1.3 Quiet sync and smart help | Optional foreground-service listener after battery tests; rule-based "aaj kya pehnu"; wear tracking; tier 1 name suggestions as optional download | Sync without opening both apps; ask what to wear; get name and colour suggestions | 3 to 4 weeks |
| v1.4 and later (only if wanted) | Tier 2 model; barcode scan (zxing-cpp 3.2.0, Apache-2.0); widget; Devanagari OCR; grocery lots; bills and warranties; F-Droid | Extras | Not estimated |

## Decisions records

- New: `docs/decisions/0006-phone-only-android-app.md` (written by the lead; it replaces 0005 and amends 0001).
- 0001: status becomes "Accepted; amended by 0006 (network rule for a phone)". 0005: "Replaced by 0006". 0002, 0003, 0004 still hold; 0003's FTS5 details are superseded by the phonetic key (note it in their Status line as "Accepted; search details updated by 0006"), 0004's "background worker in one process" becomes "foreground only, one model job at a time" (same note).

## Style for every doc

Plain, short sentences. Tables where they help. The owner reads fast and is not a native English writer. Mark planned parts with the release that brings them. Link to `reports/Homie phone-only.md` for evidence instead of repeating long arguments. No emoji except where an existing doc already uses them (README).
