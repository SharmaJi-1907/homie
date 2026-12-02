# Tech stack

Every tool, library, model and data source Homie uses or plans to use, with its licence and the reason it was chosen. Homie is now a phone-only Android app ([decision 0006](decisions/0006-phone-only-android-app.md)). The evidence and links behind each choice are in the [phone-only report](../reports/Homie%20phone-only.md) and its notes in `research_notes/Homie phone-only/`. Checked on 30 November 2026.

The old Python server is frozen in `prototype/`. Its packages are listed in the last section, "Prototype (frozen)".

## Rules for this file

- **Every addition is listed here, with its licence, in the same change that adds it.** This applies to Kotlin and Android libraries, native libraries, models and data.
- **Allowed in the app:** MIT, BSD, Apache-2.0, ISC, zlib, public domain and CC0. **Not allowed:** GPL, AGPL, non-commercial, research-only, revenue-capped or "custom" licences ([decision 0001](decisions/0001-local-only-and-permissive-licences.md)).
- **One exception (D2): CC-BY-4.0 is accepted for separately downloaded model and data files only.** Each one needs attribution on the in-app licences screen and a row in this file. CC-BY-SA, non-commercial, OpenRAIL and custom licences stay out.
- **No ML Kit and no Google Play services SDKs (D3).** Platform APIs such as `SpeechRecognizer`, `TextToSpeech` and AndroidX Palette are not ML Kit and are fine. A separate, labelled, off-by-default build is allowed only if SigLIP 2 fails on real photos.
- **Check each layer separately.** A permissive library can ship non-permissive weights, bundle a GPL native library, or train on non-commercial data. The code, the weights, the training data and the bundled binaries each need checking. Where training data cannot be audited, write that down next to the model.
- **Models are downloaded by the person, not bundled (D0).** They come from the project's GitHub Releases, straight to their final file, with resume and a SHA-256 check, and only after she or the owner taps "download". Native libraries ship inside the APK, 16 KB aligned. Downloaded files are data only.
- **Nothing leaves the phone by default (D0).** Allowed: user-enabled update checks and downloads from the project's GitHub Releases, and the Hindi speech pack that Android downloads during setup. Any other online feature is off by default, labelled, and sends the minimum.
- **Versions** are read from official pages on 30 November 2026. They are newer than most training data, so read the current release notes before writing build files. Where this file says "pin at week 0", the version is chosen when the Gradle skeleton is made and then fixed in `gradle/libs.versions.toml`.
- **Status** means: **In use** (in the repository today), **Planned** (chosen, arrives in the release shown), **Candidate** (decided by a measurement before that release), or **Rejected**.

## Planned for v1.0

### Language, build and database

| Tool | Version | Licence | What it does in Homie |
|---|---|---|---|
| Kotlin | 2.4.21 | Apache-2.0 | The language. Native Android only, `arm64-v8a` only. 2.5.0 (out 2026-12-02) waits for a KSP release that supports it |
| KSP | 2.3.14 | Apache-2.0 | Annotation processing for Room 3. No kapt |
| Jetpack Compose (BOM 2026.11.01) | 1.13.0, Material 3 1.5.0 | Apache-2.0 | The interface. Compose 1.13 needs compileSdk 37.1 |
| Android Gradle Plugin (AGP) | 9.5.3 | Apache-2.0 | Builds the app. Needs Gradle 9.6.0 or newer and JDK 17 or newer (the laptop has 21). Built-in Kotlin: do not apply `org.jetbrains.kotlin.android` |
| Gradle | 9.9.3 | Apache-2.0 | Build tool. Wrapper committed, pinned with its SHA-256 |
| Room 3 (`androidx.room3`) | 3.0.3 | Apache-2.0 | Tables, DAOs, schema export, auto-migrations. KSP only, coroutines only. Pinned in week 0, applied in v1.0 |
| `BundledSQLiteDriver` (androidx.sqlite) | 2.7.1 | Apache-2.0 | Same SQLite on the phone and in laptop tests. The arm64 library is 1,281,456 bytes (measured), includes FTS5, 16 KB aligned |
| SQLite | Bundled with the driver | Public domain | The one database file |
| kotlinx-coroutines | 1.11.0 | Apache-2.0 | Suspend functions and `Flow`. The only library `:core` uses |
| AndroidX core-ktx, activity-compose, lifecycle | 1.19.1, 1.13.0, 2.11.1 | Apache-2.0 | Android basics for `:app` |
| WorkManager | 2.12.0 | Apache-2.0 | Daily expiry check (v1.1) and update check (v1.1). No exact alarms |
| AndroidX Palette | 1.1.0 | Apache-2.0 | Clothes colour from a centre crop (v1.1) |
| Spotless with ktlint | Spotless 8.12.0, ktlint 1.8.0 | Apache-2.0, MIT | Format and style check inside `./gradlew check`. Build-time only |
| JUnit | 4.13.2 | EPL-1.0 | Unit tests. Test-only, never in the APK, so its licence does not reach the app. JUnit 4 because Android unit tests need it |
| Android SDK: platforms 36 and 37.1, Build-Tools 37.0.0, platform-tools 37.0.3 | Downloaded, never committed | Android SDK licence | compileSdk 37.1, targetSdk 36, minSdk 31. The SDK licence forbids redistributing it, so CI downloads it |
| GitHub Actions | Hosted | Not shipped | Builds and tests every push; a tag builds the signed APK. Standard runners are free for public repositories |

Targets: minSdk 31 (Android 12, needed for `createOnDeviceSpeechRecognizer`), compileSdk 37.1 (Compose 1.13 needs it), targetSdk 36 for v1.0, test target 37 from v1.2. Modules are `:app`, `:core`, `:data`, `:voice`, `:ai` and later `:sync` ([ARCHITECTURE.md](ARCHITECTURE.md)).

Why the bundled SQLite driver: Android's own SQLite has FTS3 and FTS4 but not FTS5, and Room 3's `@Fts5` needs the bundled driver. FTS5 is not required (search uses a phonetic key in `:core`); the 1.3 MB is paid for matching laptop and phone behaviour and for Room 3 migrations.

### Search

| Tool | Licence | Status | Notes |
|---|---|---|---|
| Phonetic key and weighted edit distance, written in `:core` | MIT (Homie's own) | Planned v1.0 | NFC, lower case, aspirates unaspirated, w to v, z to j, long vowels shortened, vowels after the first letter dropped. A table maps Devanagari into the same key space. Accept a match only at score 0.85 or more with a margin of 0.10 over the runner-up |
| SQLite FTS5 over the Latin key column only | Public domain | Candidate | Only if a scan of 3,000 synthetic rows is too slow on the phones (week 0 test) |
| Rule-based slot parser | MIT (Homie's own) | Planned v1.0 | About 60 closed-class words and 8 to 10 sentence shapes. The button decides the intent. No language model |

### Photos

| Tool | Licence | Status | Notes |
|---|---|---|---|
| System camera (`ACTION_IMAGE_CAPTURE`) | Part of Android | Planned v1.0 | Explicit URI grant flags; no CAMERA permission |
| Android `Bitmap` and WebP encoder | Part of Android | Planned v1.0 | Resize to 1024 px long side, WebP lossy quality 75, plus a 256 px thumbnail. Files named by SHA-256 of the stored bytes |

## Voice

All voice code sits behind one `SpeechEngine` interface that returns a list of hypotheses, each tagged with its script. The week-0 test on the two phones picks the default (D4).

| Option | Licence | Size | Status | Notes |
|---|---|---|---|---|
| Engine A: Android on-device recogniser (`createOnDeviceSpeechRecognizer`, after `isOnDeviceRecognitionAvailable()`) | Part of Android | 0 MB in the app; the Hindi pack lives in Google's app (size not found) | Planned v1.0, default if the week-0 test passes | Never plain `createSpeechRecognizer` (its docs say it is "likely to stream audio to remote servers") and never the keyboard's voice button. hi-IN with en-IN switching on Android 14 and later. Household names as biasing strings (unverified that Google honours them). Output is Devanagari |
| Engine B: whisper.cpp v1.9.6, release build, through JNI | MIT | A few MB of native code | Candidate (default if engine A fails) | Offline always. Output is Latin when decoded with the `en` token. Estimate 0.7 to 2 s per short command |
| Silero VAD | MIT | 2.2 MB | Planned with engine B | Rejects empty clips, so Whisper cannot invent words from silence |
| Oriserve Whisper-Hindi2Hinglish-Swift (whisper-base, q5_0 GGML, community conversion) | Apache-2.0 weights; training data undisclosed (proprietary, labelled by an unnamed model) | About 55 MB | Candidate (D5) | Weights pass the rule; data cannot be audited, and that is recorded here. Separate download |
| Collabora whisper-base-hindi plus Hindi-to-Latin transliteration | CC-BY-4.0 (accepted by D2) | Not measured | Candidate (D5) | Cleanest data chain (about 3,000 h, all listed with licences). Devanagari only, so Homie transliterates. Attribution on the licences screen |
| Android `TextToSpeech` | Part of Android | 0 MB | Planned v1.1 | Only with a Hindi voice whose `isNetworkConnectionRequired()` is false. Text is always on screen |
| `indic-tiny-tts-hindi` | MIT code, CC-BY-4.0 weights | About 90 MB | Candidate, optional download | Fallback voice. New, one author, no phone timing |
| Vosk (Hindi model) | Not confirmed | Not measured | Candidate, last resort | Hindi only and stale. Used only if both engines fail |

Voice is push-to-talk and foreground only. No wake word.

## AI tiers

All tiers are optional, run only in the foreground, and only suggest. Every result is confirmed by the person before it is saved.

| Tier | Option | Licence | Size | Status | Notes |
|---|---|---|---|---|---|
| 0 | AndroidX Palette (about 12 named colours, Hindi names), rule-based smart questions, manual naming | Apache-2.0 | KB | Planned v1.1 | No model files. Build first |
| 1 | SigLIP 2 base image encoder on LiteRT, FP16, against label embeddings precomputed on the laptop | Apache-2.0 (model and LiteRT v2.4.1) | 185 MB plus about 3 MB | Planned v1.3, optional download | About 60 ms on a Pixel 8a GPU and 313 ms on CPU (vendor card, converter-measured). English labels with a Hindi alias table. Finds only labels on our list. Quality on kurtas, sarees and steel containers is unmeasured. The 1.1 GB text tower never ships |
| 2 | Qwen3.5-0.8B with vision on llama.cpp, GGUF Q4_K_M plus a 205 MB projector, non-thinking mode, CPU backend | Apache-2.0 (model); MIT (llama.cpp) | 738 MB | Candidate v1.4 or later, maybe never | One photo at a time. Expect 10 to 15 s per photo (estimate). Hindi is weak, so output is a draft. Heat is real, so never tag a whole gallery at once |
| Bonus | Gemini Nano through AICore | ML Kit terms | OS-owned | Rejected (D3) | Not planned |

Smart questions ("Aaj kya pehnu?") use rules over the wardrobe table, with four weather buttons (garmi, sardi, baarish, theek). No online Gemini in v1.0 to v1.3 (D1).

## Sync (v1.2)

Single-phone v1.0 already writes the `change` log, so sync is added without changing the data model (D6).

| Option | Licence | Status | Notes |
|---|---|---|---|
| Hand-written change-log sync in `:sync` | MIT (Homie's own) | Planned v1.2 | Per-field last-writer-wins by hybrid logical clock, tombstones for deletes, loop-making moves skipped, history never conflicts. Photos sync by hash after metadata |
| Mutual TLS 1.3 with self-signed keys pinned by fingerprint | Part of Android | Planned v1.2 | Paired once by a QR code on one phone |
| Android NSD (mDNS) on the home Wi-Fi | Part of Android | Planned v1.2 | Needs the `ACCESS_LOCAL_NETWORK` permission when targeting API 37 on the listening side |
| A QR code library (draw and scan the pairing code) | Must be permissive | Candidate | Chosen in v1.2 and added here with its licence. zxing-cpp is already the barcode choice for v1.4 |
| Foreground service (`connectedDevice`) listener | Part of Android | Candidate v1.3 | Only after battery tests on both phones |
| Nearby Connections | Needs Play services; sends usage analytics unless opted out | Rejected | See the table below |
| Ditto, ObjectBox Sync, Couchbase Lite P2P, PowerSync | Commercial, source-available, or need a server | Rejected | |
| cr-sqlite | No tagged release since January 2024 | Rejected | |
| Automerge-Java | 0.0.x; no licence file at its root | Rejected | |
| Yjs | Document-shaped | Rejected | |

## Updates, distribution and backup

| Option | Licence | Status | Notes |
|---|---|---|---|
| Signed APKs on GitHub Releases, with `version.json` and a SHA-256 | Not applicable | Planned v1.0 | Release assets can be up to 2 GiB each, so the same place hosts model files. Keystore is a protected CI secret plus two offline encrypted copies; losing it ends updates |
| In-app updater with `PackageInstaller` and `UPDATE_PACKAGES_WITHOUT_USER_ACTION` | Part of Android | Planned v1.1, off by default, labelled | Daily WorkManager job on Wi-Fi. Reveals only the phone's IP address and app version to GitHub. Whether it is silent on these phones is a week-0 test |
| Google limited-distribution developer account | Free; up to 50 devices | Planned (D7), owner registers before v1.0 | Needs the SHA-256 of the final signing key, so the keystore is made first. Global verification rollout begins January 2027 |
| Obtainium | GPL-3.0 | Candidate as a separate app the owner may recommend; never bundled | |
| IzzyOnDroid, F-Droid | Not applicable | Candidate, revisited at v1.0 | F-Droid would reject proprietary libraries, which D3 already avoids |
| Export and import backup (`homie-backup-YYYY-MM-DD.zip`) through the system file picker | Not applicable | Planned v1.0 | Streamed to the chosen place, never a second copy on the phone. Import creates a new `device_id`. Android cloud Auto Backup is off through `dataExtractionRules`; device-to-device transfer stays on |

## Barcodes, OCR and data sources (v1.4 and later)

| Tool | Licence | Status | Notes |
|---|---|---|---|
| zxing-cpp 3.2.0 | Apache-2.0 | Candidate v1.4 | Barcode scan. 833 KB arm64 (measured) |
| Devanagari OCR for packet labels | Not decided | Candidate, deferred | The earlier report names RapidOCR and Tesseract (both Apache-2.0), but their phone fit is untested. ML Kit OCR is out (D3) |
| Open Food Facts | ODbL (database), CC BY-SA (images) | Candidate, optional, off by default | Share-alike, so never bundled. Online lookups send only the barcode. Added only with a labelled setting |
| A household barcode table | Homie's own | Candidate v1.4 | Every barcode the household has named |

## Storage budget

Everything fits in 2 GB on each phone. All sizes are in MB. App, update and database sizes are estimates until measured; model sizes come from the cited model pages. Details are in report section 9.

| Item | No optional AI | With tier 1 | With tiers 1 and 2 |
|---|---|---|---|
| App (arm64 APK, installed) | 60 | 60 | 60 |
| Space for one update download | 60 | 60 | 60 |
| Voice (Hinglish Whisper q5_0 55, VAD 1, optional TTS fallback 90) | 150 | 150 | 150 |
| Tier 1 (SigLIP 2 FP16 plus label embeddings) | 0 | 188 | 188 |
| Tier 2 (Qwen3.5-0.8B Q4_K_M 533 plus projector 205) | 0 | 0 | 738 |
| Database | 25 | 25 | 25 |
| Photos and thumbnails (capped in megabytes, default 500) | 500 | 500 | 500 |
| **Total** | **795** | **983** | **1,721** |
| **Headroom of 2,048** | **1,253** | **1,065** | **327** |

Google's Hindi speech pack and any Android Hindi voice live in Google's apps and are not counted. Check their size on the phones and take it from the headroom. The app shows "Homie is using N MB of 2 GB".

## Not allowed, and what replaces it

| Rejected | Problem | Used instead |
|---|---|---|
| Gemma 4 E2B | Apache-2.0 and the best quality, but 2.59 GB. It would fit only if the cap were about 4 GB | Tier 1 SigLIP 2, tier 2 Qwen3.5-0.8B |
| Qwen3.5-2B with vision; MiniCPM-V 4.7 1B | About 1.95 GB; 1.5 to 1.7 GB with projector. Too big for the 2 GB budget | Qwen3.5-0.8B |
| Gemma 3 and 3n; Moondream 3 | Gemma terms; `license:other` | Qwen3.5, SigLIP 2 |
| ML Kit (Image Labeling, Devanagari OCR, GenAI), Gemini Nano through AICore | Proprietary binary under Google's terms; sends metrics to Google; blocks F-Droid (D3) | Palette, SigLIP 2, rules |
| Google Play services SDKs | Not allowed by D3; Homie must run without them | Platform APIs only |
| Nearby Connections | Needs Play services; sends usage analytics unless opted out | QR pairing, mutual TLS, NSD |
| Piper and its Hindi voices; MMS-TTS; Supertonic-3; anything that needs espeak-ng | GPL-3.0 engine or GPL espeak-ng; non-commercial voice data | Android `TextToSpeech`; `indic-tiny-tts-hindi` as optional download |
| `abhishekgautamm/whisper-base-hinglish` (SLURP-trained) | Training data includes SLURP, whose audio is CC BY-NC 4.0 | Private testing only; never ships. Use Swift or Collabora |
| Stock Whisper tiny and base for Hindi | Above 100% word error rate | A Hinglish fine-tune |
| Moonshine | No Hindi speech-to-text | Engines A and B |
| LLM-style recognisers and AI4Bharat Conformer | 0.6B or more parameters; 523 MB to 1.9 GB | Engines A and B |
| Web Speech API, `createSpeechRecognizer`, the keyboard's voice button | Send audio to a server | Engine A through `createOnDeviceSpeechRecognizer` only |
| openWakeWord models | CC BY-NC-SA | Push to talk |
| Obtainium bundled inside Homie | GPL-3.0 | Own updater; Obtainium only as a separate app the owner may suggest |
| Open-Meteo by default | Would send the house's coordinates and IP address, which the operator may keep for 90 days; free use is non-commercial only | Four weather buttons |
| Online Gemini smart questions | Sends data off the phone (D1) | Rule-based "Aaj kya pehnu?" |
| Ultralytics YOLO (any version, including exported weights) | AGPL-3.0, and the company claims models trained with its code | Not needed in v1; RF-DETR or D-FINE if a detector is ever added |
| YOLO-World; DEIMv2; YOLO-NAS weights; `rfdetr[plus]` | GPL-3.0; non-commercial; platform licence | Not needed |
| MobileCLIP, MetaCLIP, Jina CLIP, NLLB-CLIP; Meta MMS speech models | Research-only or non-commercial | SigLIP 2; Hinglish Whisper |
| ImageNet-trained classifiers | Unresolved dataset terms | SigLIP 2 |
| Self-hosted servers, Docker, Ollama, Caddy, Celery, Redis | There is no server any more | Everything runs in the app |
| cr-sqlite, Ditto, ObjectBox Sync, Couchbase Lite P2P, PowerSync, Automerge-Java, Yjs | See Sync above | Hand-written change-log sync |
| Any cloud API, analytics, crash reporting, remote fonts, CDNs | Break rule 1 | Nothing |

## Measurements

Every choice marked Candidate, and every estimate above, is provisional until measured on the owner's phone and the mother's phone. [ROADMAP.md](ROADMAP.md) says which measurement gates which release. The full test list is in the report, section 13. Record results here in week 0 and as each release is built.

| What | Setup | Phone | Result | Date |
|---|---|---|---|---|
| Phone facts: Android and patch level, chip, `MemTotal`, page size, Play services present | Spike "Quick tests" button, or `getprop`, `getconf PAGE_SIZE`, `/proc/meminfo` | Both | Not measured yet | |
| Memory limiter tier | `am memory-limiter status` | Both | Not measured yet | |
| Engine A available for hi-IN and en-IN; pack size; airplane-mode run with zero network traffic from Homie | `isOnDeviceRecognitionAvailable`, `checkRecognitionSupport`, per-app network stats | Both | Not measured yet | |
| Engine A output script, and effect of language switching and biasing strings | 60 sentences per speaker | Mother's | Not measured yet | |
| Engine B latency (median, worst), peak RAM, heat after 20 queries, battery per 100 queries | Release build, 2 to 6 s clips | Both | Not measured yet | |
| Swift, Collabora plus transliteration, and the private-only model on identical recordings | Score "item and place found" | Both | Not measured yet | |
| Right item and place on the first card, and right item in the top three | Family's own 120 recorded sentences: 60 per speaker, two speakers, each set about 15 English, 15 Hindi, 30 mixed | Mother's | Not measured yet | |
| Scan of 3,000 synthetic rows with the phonetic key | Timer in the spike | Both | Not measured yet | |
| Platform SQLite accepts `fts5`; `VACUUM INTO` works (and the same on the bundled driver) | Spike "Quick tests" button | Both | Not measured yet | |
| Local Hindi TTS voice present; clear to her (three-point scale) | `getVoices`, `isNetworkConnectionRequired` | Mother's | Not measured yet | |
| Silent self-update skips the prompt | Spike app updates from a GitHub release | Both | Not measured yet | |
| Real APK size; no 16 KB warning | `apkanalyzer`, `zipalign -c -P 16`, `readelf -lW` | Laptop build | Skeleton release APK (arm64, minified, unsigned) 1.34 MB. `libsqliteJni.so` (1,281,456 bytes) and the Compose `libandroidx.graphics.path.so`: zip-aligned and ELF LOAD alignment 0x4000 (16 KB) | 2026-12-02. Still to do on a phone: no 16 KB warning at install; size again once Room and voice arrive |
| SigLIP 2 on 50 real photos against plain Palette | In-house photo set | Both | Not measured yet | |
| Qwen3.5-0.8B seconds per photo, peak memory, heat | Benchmark screen, then a real build | Both | Not measured yet | |
| NSD discovery on the home router | Two-phone spike | Both | Not measured yet | |
| Foreground service overnight, battery per day | `dumpsys batterystats` over days | Both | Not measured yet | |

## Prototype (frozen)

The Python and FastAPI version (v0.1) now lives in `prototype/`: `prototype/app`, `prototype/tests`, its `pyproject.toml` and `requirements*.txt`. It is frozen reference. The tree rules, search tests and Hinglish stop words came from it. Do not extend it, and do not ship it. Run its tests with `cd prototype && PYTHONPATH= ../.venv/bin/pytest -q`. Nothing here goes into the Android app.

### Runtime

Versions are those installed and tested on 30 November 2026. `requirements.txt` sets minimum versions only.

| Package | Version | Licence | What it did in the prototype |
|---|---|---|---|
| Python | 3.11+ | PSF-2.0 | The language |
| [FastAPI](https://fastapi.tiangolo.com/) | 0.165.0 | MIT | HTTP API and routing |
| Starlette | 1.10.0 | BSD-3-Clause | FastAPI's base; also served the static files and photos |
| [Pydantic](https://docs.pydantic.dev/) | 2.14.4 | MIT | Request and response validation |
| [SQLModel](https://sqlmodel.tiangolo.com/) | 0.0.50 | MIT | Table models over SQLAlchemy |
| SQLAlchemy | 2.1.9 | MIT | Database access |
| [Uvicorn](https://www.uvicorn.org/) (`[standard]`) | 0.55.0 | BSD-3-Clause | The server process |
| python-multipart | 0.0.34 | Apache-2.0 | Read form uploads, including photos |
| SQLite | Bundled with Python | Public domain | The one database file, in WAL mode |

Transitive packages pulled in by the above (anyio, h11, click, httptools, uvloop, watchfiles, websockets, python-dotenv, PyYAML, typing-extensions) are MIT, BSD-3-Clause, Apache-2.0 or PSF-2.0.

### Development only

| Package | Version | Licence | Use |
|---|---|---|---|
| pytest | 9.2.0 | MIT | Tests |
| httpx | 0.29.0 | BSD-3-Clause | FastAPI's test client |
| ruff | 0.17.6 | MIT | Lint and format |

### Web app

No framework, no build step, no npm and nothing loaded from another site. HTML, CSS and JavaScript were written by hand in `prototype/app/static/`, with system fonts and a hand-written service worker.

The earlier plan for a home server (Ollama, Docker Compose, Caddy, faster-whisper, RapidOCR and others) is not carried over. Its evidence is kept in [the earlier report](../reports/Homie%20free%20tools%20and%20Claude%20skills.md).
