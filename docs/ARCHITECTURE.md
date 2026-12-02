# Architecture

How Homie is put together, and why. Homie is a native Android app. It runs only on the phone: no server, no account, no cost. Parts marked *planned* are designed here but not built; the release beside them says when they arrive (see [ROADMAP.md](ROADMAP.md)). Tool choices and licences are in [TECH_STACK.md](TECH_STACK.md). Tables are in [DATA_MODEL.md](DATA_MODEL.md). Evidence is in [reports/Homie phone-only.md](../reports/Homie%20phone-only.md); the decision is [0006](decisions/0006-phone-only-android-app.md).

Sizes, times and speeds marked *estimate* are not measured yet. The week-0 test (section 13) replaces them with real numbers.

## 1. The system in one picture

```mermaid
flowchart TB
    subgraph phone["The phone (Android 17 class, 6 GB RAM or more)"]
        app[":app<br/>Compose UI, navigation,<br/>WorkManager jobs, updater"]
        core[":core<br/>pure Kotlin: tree rules, phonetic key,<br/>matcher, slot parser, clock, budget"]
        data[":data<br/>Room 3 + bundled SQLite,<br/>photo store, backup"]
        voice[":voice<br/>SpeechEngine A and B, Speaker"]
        ai[":ai (optional)<br/>Tagger, model downloads"]
        db[("Room / SQLite file<br/>homie.db")]
        photos[("Photo files<br/>files/photos, files/thumbs")]
        stt["Android speech service<br/>(on-device recogniser)"]
        tts["Android TextToSpeech"]
        app --> core
        app --> data
        app --> voice
        app --> ai
        data --> core
        voice --> core
        ai --> core
        data --> db
        data --> photos
        voice --> stt
        voice --> tts
    end

    gh["GitHub Releases<br/>updates and model files only"]
    phone2["Second phone<br/>(from v1.2)"]

    app -. "opt-in: version.json, APK" .-> gh
    ai -. "on tap: model file" .-> gh
    app <-. "v1.2: mutual TLS on home Wi-Fi" .-> phone2
```

Dotted lines are the only paths off the phone. Each one is off by default or started by a person (section 8). In v1.0 there is one phone; the second one and the sync link arrive in v1.2.

## 2. Six rules the design follows

| Rule | What it means in practice |
|---|---|
| **One app on one phone** | One APK, one SQLite file, one folder of photos. No server, no broker, no account. v1 inventory lives on the mother's phone |
| **Nothing leaves the phone by default** | The only allowed network traffic is a user-enabled update or model download from the project's GitHub Releases, and the Hindi speech pack Android fetches during setup. Anything else is off by default, labelled, and sends the minimum (section 8) |
| **AI is a removable layer** | Every AI feature sits behind a small interface with a fake for tests. With no model file installed the app loses suggestions and nothing else. AI output is a suggestion; a person confirms it |
| **The button decides the intent** | "रख दिया / Rakh diya" means put away. "कहाँ है? / Kahan hai?" means ask. The parser only fills slots; it never guesses the intent, and there is no language model in the loop |
| **Words first, through a phonetic key** | Hindi, Hinglish and English are turned into one phonetic key and matched in app code. Search does not depend on a SQLite tokenizer, and does not need AI |
| **Fits in 2 GB, foreground only for models** | Everything Homie stores stays inside 2 GB (section 9). Models run only while the app is on screen, one job at a time, so Android 17's background memory limit never applies |

## 3. The modules

Gradle project at the repository root. Package `io.github.sharmaji1907.homie` (the owner's GitHub name is filled in at registration).

| Module | Contains | May import |
|---|---|---|
| `:core` | Tree rules (only places and containers hold things; no loops), phonetic key, matcher, Hinglish slot parser, hybrid logical clock, change-log model, smart-question rules, storage budget maths | Kotlin standard library only |
| `:data` | Room 3 database, DAOs, migrations, photo store (content-addressed files), backup export and import | `:core`, Room, androidx.sqlite |
| `:voice` | `SpeechEngine` interface, engine A, engine B, `Speaker`, fakes | `:core`, Android speech and TTS APIs, whisper.cpp through JNI |
| `:ai` | `Tagger` interface, tier 0 Palette colour, tier 1 and tier 2 adapters, model download manager, fakes | `:core`, LiteRT, llama.cpp through JNI, Palette |
| `:app` | Compose screens, navigation, WorkManager jobs, updater, wiring | All modules |
| `:sync` (*planned v1.2*) | Pairing, discovery, exchange, merge | `:core`, `:data` |

Import rules, checked by a Gradle test that reads each module's dependencies:

- **`:core` is pure Kotlin.** No `android.*` import, so its tests run on the laptop JVM in seconds.
- **`:ai` and `:voice` never touch the database.** They take plain values and return suggestions or hypotheses. Only `:app` passes a confirmed result to `:data`.
- **`:data` knows nothing about voice, AI or the screen.**
- Modules never import `:app`. Nothing but `:app` imports more than one of `:data`, `:voice` and `:ai`.

The old Python FastAPI v0.1 lives in `prototype/` as frozen reference. The tree rules, search tests and Hinglish stop words came from it.

## 4. The main flows

### Put away (v1.0)

The button is "रख दिया". The photo is optional and comes first by default (decision D10, asked of the mother in week 0).

```mermaid
sequenceDiagram
    participant U as Person
    participant UI as :app (Put away)
    participant V as :voice
    participant C as :core (parser, matcher)
    participant D as :data
    U->>UI: Tap "Rakh diya"
    UI->>U: System camera (optional photo)
    U->>UI: Tap and speak "charger ko almirah mein rakha"
    UI->>V: listen()
    V-->>UI: Hypotheses, each tagged with its script
    UI->>C: Parse every hypothesis into item and place slots
    C->>C: Phonetic key, match against aliases
    C-->>UI: Best item and place, or up to three candidates
    UI->>U: Confirm card: photo, item, full place (read aloud once)
    U->>UI: Tap "हाँ, ठीक है"
    UI->>D: Save node or move, history row, alias, change rows (one transaction)
    D-->>UI: Done
    UI->>U: 10-second undo
```

- Nothing is written before "हाँ". "नहीं" or a timeout writes nothing.
- A new place can be created inline from the card. A correction adds an alias, so the same words match next time.
- If voice fails at any step, the card offers "Phir se boliye" or "Likh kar batao" (typed entry). Typing uses the same parser and matcher.
- The photo is resized to 1024 px, stored as WebP quality 75, named by the SHA-256 of the stored bytes, and the camera original is deleted. If the database write fails, the new files are removed.

### Ask (v1.0)

1. The button is "कहाँ है?". The person speaks or types "charger kahan hai".
2. `:voice` returns hypotheses. The parser drops the closed-class words (about 60: kahan, kidhar, mein, ka/ki/ke, hai and their spellings) and keeps the item words.
3. The matcher runs on every hypothesis and scores each alias key. A match is accepted automatically only at a score of 0.85 or more with a margin of 0.10 over the runner-up. Otherwise up to three photo tiles are shown.
4. The answer shows the photo, the full place and the age ("3 din pehle"), with one-tap "मिल गया" (found) and "यहाँ नहीं है" (not here). These write `found` and `not_found` history rows and are never silent.

### Keep it true (v1.0, expiry and updates from v1.1)

- **Move.** Changing `parent_id` is checked in `:core` (target can hold things, no loop). The move, its history row with a text snapshot of the new location, and its change rows are written in one transaction. Moving a box needs no other writes, because locations are computed from the tree.
- **Still here.** A "confirmed" history row after a tap, so an old answer is not mistaken for a fresh one.
- **Trash.** Delete sets `deleted_at`. Trash keeps things for 30 days. History is never deleted.
- **Attention (*planned v1.1*).** One daily WorkManager job looks for expired or soon-to-expire items and stale answers, and posts one notification. The in-app "ध्यान दें" list is the source of truth; the notification only points to it. No exact alarms.

### Photo to suggestion (*planned v1.3, tier 1; tier 0 colour from v1.1*)

```mermaid
sequenceDiagram
    participant U as Person
    participant UI as :app
    participant T as :ai (Tagger)
    participant D as :data
    U->>UI: Photo taken in Put away
    UI->>T: Photo bytes (foreground, one at a time)
    T-->>UI: Suggested name and colour with scores
    UI->>U: Suggestion chips on the confirm card
    U->>UI: Accept, edit or ignore
    UI->>D: Save only what the person confirmed; source recorded as model or typed
```

Tier 0 needs no model file: AndroidX Palette picks a colour from a centre crop and maps it to about 12 named colours with Hindi names. Tier 1 compares the photo with label embeddings prepared on the laptop. If no model is installed, the card simply has no suggestions and the person names the item by voice or by typing.

### Sync (*planned v1.2*)

v1.0 already writes the data that sync needs: random UUIDs, a `device` row, a hybrid logical clock on every change, soft deletes, and an append-only `change` table (see [DATA_MODEL.md](DATA_MODEL.md)). v1.2 adds the link and the merge.

**Pairing.** One phone shows a QR code holding its public-key fingerprint and a one-time secret. The other scans it. Each phone pins the other's self-signed key. Pairing is done once, in person.

**Discovery.** Android NSD (mDNS) on the home Wi-Fi, while both apps are open. Google Nearby Connections is not used: it needs Play services and sends usage analytics unless the user opts out. Android 17 asks for `ACCESS_LOCAL_NETWORK` when targeting API 37; whether advertising needs it is a test (section 13).

**Exchange.** Mutual TLS 1.3 with the pinned keys; any other certificate is refused.

```mermaid
sequenceDiagram
    participant A as Phone A
    participant B as Phone B
    A->>B: mTLS 1.3 handshake, pinned keys
    A->>B: My highest seq per device_id
    B->>A: Your highest seq per device_id
    A->>B: Change rows B has not seen
    B->>A: Change rows A has not seen
    A->>A: Replay new rows in clock order, apply merge rules
    B->>B: Same
    A->>B: Missing photo hashes, then thumbnails
    B->>A: Missing photo hashes, then thumbnails
    A->>A: Record last-synced time and show it
```

Metadata goes first and photos after, because a photo is named by its hash and can never conflict.

**Merge rules.**

| Case | Rule |
|---|---|
| Two edits to the same field | Last writer wins, by hybrid logical clock (physical ms, counter, `device_id`) |
| Edits to different fields | Both survive (a rename on one phone and a move on the other) |
| Delete | A tombstone (`deleted_at`) that propagates; Trash for 30 days |
| A move that would create a loop | Skipped when replaying in clock order (after Kleppmann et al.) |
| A box deleted on one phone while something was put into it on the other | The box is kept, with a plain note |
| History | Immutable rows, never conflict |
| A phone clock more than about 24 hours off | The clock is clamped and the app says "check the date on Mummy's phone" |

**Meeting.** Nothing can wake a phone without Google's push servers, so one phone must be listening. v1.2 ships "Sync now" while both apps are open. *Planned v1.3:* an optional foreground service of type `connectedDevice`, added only after battery tests on the real phones.

A restored backup gets a new `device_id`, or the two logs would fork.

## 5. Search and the phonetic key

The key is made in app code (`:core`), not by a SQLite tokenizer. Reason: SQLite's default FTS5 tokenizer cuts Devanagari words at every vowel sign (measured on a laptop, see the report, section 3).

**Making a key.**

1. Unicode NFC, lower case.
2. Aspirates become unaspirated (kh to k, bh to b).
3. w to v, z to j.
4. Long vowels shortened.
5. Vowels after the first letter dropped.
6. A table maps Devanagari into the same key space.

"charger" gives `crgr`. "चार्जर" gives `crjr`.

**Comparing keys.** A weighted edit distance with cheap confusable pairs (j~g, s~sh, t~d, k~g, b~v). The two keys above are about 0.5 apart.

**What is stored.** Each node has aliases: its English, Devanagari and Roman spellings when known. Every correction adds an alias (`source` = `correction`). Each alias row stores its `key`.

**How it runs.**

- The matcher scans the `alias.key` column. For 1,000 to 3,000 rows this is probably fast enough (*estimate*; week-0 test 7 times 3,000 synthetic rows). If it is too slow, add FTS5 over the Latin key column only, with the default tokenizer. FTS5 comes with the bundled SQLite driver (1.28 MB arm64 library, measured).
- The matcher runs on every recogniser hypothesis, not only the first.
- Accept automatically only at score 0.85 or more with a margin of 0.10 over the runner-up. Otherwise show up to three photo tiles.
- The slot parser knows about 60 closed-class words and 8 to 10 sentence shapes ("X Y mein rakha", "X ko Y mein rakh diya", "X kahan hai", "where is X"). No LLM.
- Search never needs AI. Hindi search rests on text (names and aliases), not on images.

**Targets** (proposed, measured on the family's own 120 recorded sentences (60 from the mother, 60 from one other family member)): right item and place on the first card at least 8 in 10; right item in the top three at least 9 in 10.

## 6. Voice

One interface, two engines. A test on the real phones chooses the default (decision D4 and D5).

```kotlin
interface SpeechEngine {
    suspend fun listen(): List<Hypothesis>   // each Hypothesis has text and script (latn or deva)
}
```

| | Engine A: Android on-device recogniser | Engine B: whisper.cpp plus Hinglish Whisper |
|---|---|---|
| Size in the app | 0 MB; the Hindi pack lives in Google's app | about 55 MB model plus a few MB of native code |
| Output script | Devanagari (English words may be transliterated) | Latin Hinglish, decoded with the `en` token |
| Offline | Yes, after a one-time pack download over Wi-Fi | Yes, always |
| Depends on | Google's system app and an OEM setting | Nothing outside the APK |
| Status | v1.0 default if the week-0 test passes | v1.0 default otherwise; always the fallback |

**Rules for both.**

- Push-to-talk and foreground only. A big animated mic, a beep and live text, so she knows it is listening.
- Return a list of hypotheses, each tagged with its script. The matcher handles both scripts.
- Every failure ends in "Phir se boliye" or "Likh kar batao". Never a dead end.
- Never use the keyboard's voice button. Gboard dictation may process audio at Google.
- No wake word.

**Rules for engine A.**

- Call only `createOnDeviceSpeechRecognizer` (API 31), and only after `isOnDeviceRecognitionAvailable()` is true.
- Never call `createSpeechRecognizer`. Its documentation says it is "likely to stream audio to remote servers".
- `EXTRA_PREFER_OFFLINE` is only a hint and is not relied on.
- Download the Hindi pack during setup (`checkRecognitionSupport`, `triggerModelDownload`).
- Use hi-IN with en-IN language switching at high precision on Android 14 and later. Pass household names as `EXTRA_BIASING_STRINGS` (whether Google honours them is unverified).
- It becomes the default only if an airplane-mode test and per-app network accounting show nothing leaves the phone, and accuracy is good.

**Rules for engine B.**

- whisper.cpp v1.9.6 (MIT), release build only. A debug build is many times slower.
- Hinglish Whisper model decided in week 0 (D5): Oriserve Whisper-Hindi2Hinglish-Swift (Apache-2.0 weights, undisclosed training data, recorded as such), or Collabora whisper-base-hindi (CC-BY-4.0) plus transliteration. `abhishekgautamm/whisper-base-hinglish` is for private testing only and never ships (its audio source is non-commercial).
- Silero VAD (MIT, 2.2 MB) trims silence and rejects empty clips, because Whisper invents text from silence.
- Native libraries ship inside the APK. Only the model file is downloaded.

**Reading answers aloud (*planned v1.1*).** Android `TextToSpeech`, only with a Hindi voice whose `isNetworkConnectionRequired()` is false. Fallback: `indic-tiny-tts-hindi` (about 90 MB, MIT code, CC-BY-4.0 weights) as an optional download. The text is always on screen. Read aloud is optional.

**Out:** Piper, MMS-TTS, espeak-ng (GPL), Supertonic-3, Moonshine, stock Whisper tiny and base for Hindi, and Vosk except as a last-resort Hindi-only fallback.

The decision rule: pick the default per phone by item-and-place accuracy first and latency second, keep the other engine as the fallback, and record the choice here after week 0.

## 7. AI tiers and model downloads

Every tier is optional and every result is a suggestion the person confirms.

| Tier | What | Size | Licence | Release |
|---|---|---|---|---|
| 0 | No model file. Palette colour (about 12 named colours, Hindi names), rule-based smart questions, manual naming | KB | Apache-2.0 | v1.1 |
| 1 | SigLIP 2 base image encoder (LiteRT, FP16) against label embeddings made on the laptop. English labels with a Hindi alias table | 185 MB + about 3 MB | Apache-2.0 | v1.3, optional download |
| 2 | Qwen3.5-0.8B with vision (llama.cpp, GGUF Q4_K_M + 205 MB projector), non-thinking mode, CPU backend, one photo at a time | 738 MB | Apache-2.0 | v1.4 or later, maybe never |
| Bonus | Gemini Nano through AICore | OS-owned | ML Kit terms | Not planned (D3) |

**Smart questions** ("aaj kya pehnu?", *planned v1.3*) are rules over the wardrobe: last worn, occasion, clean or dirty, weather band (four buttons: garmi, sardi, baarish, theek), no repeat of yesterday's colour. The result is a ranked list of two or three garments with a templated reason. It works offline and cannot make things up. No online Gemini in v1.0 to v1.3 (D1).

**Rejected:** Gemma 4 E2B (2.59 GB, too big), Qwen3.5-2B vision (about 1.95 GB), MiniCPM-V 4.7 1B (1.5 to 1.7 GB), Gemma 3 and 3n (Gemma terms), Moondream 3 (other licence), ML Kit and Play services SDKs (D3), Ultralytics, anything GPL, AGPL or non-commercial.

**Model downloads** (*planned v1.3*; v1.0 has none, apart from the Hindi speech pack Android fetches itself).

- Started only when the person taps "download", on Wi-Fi, never during a request.
- From the project's GitHub Releases straight to the final file (no unpack, no second copy), with resume and a SHA-256 check against a published value.
- Native libraries are inside the APK and 16 KB aligned. Downloaded files are data only (Android 17 rule for target 37).
- Models run in the foreground only, one job at a time. Never tag a whole gallery in one go: heat is real.
- Deleting a model from Settings returns the space at once.

CC-BY-4.0 files are accepted only as separate downloads, with attribution on an in-app licences screen and in [TECH_STACK.md](TECH_STACK.md) (D2).

## 8. Network and privacy

Nothing leaves the phone by default. This is [CLAUDE.md](../CLAUDE.md) rule 1 as amended by decision D0.

| When | What goes out | Who sees it | What it reveals | State |
|---|---|---|---|---|
| Setup, Hindi speech pack | Android's own download of the voice pack | Google | The phone's IP address and that the pack was fetched. Homie sends nothing | Done once during setup, by Android, not by Homie code |
| App update check (*planned v1.1*) | A GET for `version.json` on the latest GitHub release, then the APK | GitHub | The phone's IP address and the app version | Off by default, labelled, Wi-Fi only, daily |
| Model download (*planned v1.3*) | A GET for one model file | GitHub | The phone's IP address and which file | Only when the person taps "download" |
| Pairing and sync (*planned v1.2*) | Change rows and photos | The other phone, on the home Wi-Fi | Inventory, but only to a pinned key | Only between paired phones; nothing leaves the home network |
| Sharing a backup zip | The zip | Whoever she picks (WhatsApp, e-mail) | Everything in the backup | Opt-in action labelled "this leaves your home" |
| Anything else | Nothing | | | There is no analytics, crash report, ad, remote font or third-party request |

Rules that follow:

- No Play services SDKs, no ML Kit, no Nearby Connections, no telemetry.
- Android cloud Auto Backup is turned off with `dataExtractionRules`. Device-to-device transfer stays on.
- The app never logs photo contents, transcripts, item names or place names at the default log level.
- Photos are app-private files. The camera is reached through `ACTION_IMAGE_CAPTURE`, so there is no CAMERA permission.
- Obtainium (GPL-3.0) may be recommended as a separate app and is never bundled.
- Any new online feature must be off by default, labelled in the interface, and send the minimum. Never photos, names or locations.

**What Homie does not protect against.** Someone who holds the unlocked phone can read everything. The data is not encrypted by the app; use the phone's screen lock and device encryption. A lost phone's inventory survives on the other phone (from v1.2) and in exported backups.

## 9. Storage and the 2 GB budget

Homie stores at most 2 GB on each phone. Figures are MB. App, update and database sizes are *estimates* until measured; model sizes are from the model pages. Detail and sources are in report section 9.

| Item | No optional AI | + Tier 1 | + Tiers 1 and 2 |
|---|---|---|---|
| App (APK, installed, arm64) | 60 | 60 | 60 |
| Room for one update download | 60 | 60 | 60 |
| Voice: Whisper q5_0 (55) + VAD (1) + optional TTS fallback (90) | 150 | 150 | 150 |
| Tier 1: SigLIP 2 + labels | 0 | 188 | 188 |
| Tier 2: Qwen3.5-0.8B + projector | 0 | 0 | 738 |
| Database (a few thousand rows, history, change log) | 25 | 25 | 25 |
| Photos and thumbnails (default cap) | 500 | 500 | 500 |
| **Homie total** | **795** | **983** | **1,721** |
| **Headroom under 2,048** | **1,253** | **1,065** | **327** |

- **Photos are capped in megabytes, default 500 MB, not by count.** At about 124 KB each (*estimate*) that is about 4,000 photos. At the cap, Homie stops new photos and says so.
- The Storage screen shows "Homie is using N MB of 2 GB". The maths lives in `:core`.
- Camera originals are never kept. A phone photo of several MB would break the budget in a few hundred items.
- The Hindi speech pack and any Android Hindi voice live in Google's apps. Their sizes are not counted; check them on the real phones.
- Backup export is streamed to the destination, never built as a second copy on the phone.
- Model files go straight to their final file, so no download needs twice the space.

## 10. Android 17 facts

| Fact | What Homie does |
|---|---|
| **Memory limits.** On a 6 GB class phone a visible app is capped at 4,096 MiB and a background app at 2,048 MiB. On 8 GB: 5,120 and 3,072 | Models run only in the foreground and stay well under about 1.5 GB resident (*estimate*). Whether memory-mapped model files count is a week-0 test |
| **Native libraries.** Apps targeting 37 must load downloaded `.so` files read-only | Ship every native library inside the APK. Download data only |
| **16 KB page size.** Native libraries must be 16 KB aligned | NDK r28 or later does this by default. CI runs `zipalign -c -P 16` on every release |
| **Alarms** | No exact alarms. WorkManager for the daily job |
| **Camera intent.** Android 18 restricts implicit URI grants | `ACTION_IMAGE_CAPTURE` with an explicit output URI and explicit grant flags from v1.0 |
| **Local-network permission.** `ACCESS_LOCAL_NETWORK` when targeting 37 | Target 36 for v1.0 to v1.1. Test with target 37 and add the permission in v1.2. Dialling out to an address from an NSD resolve is exempt; accepting an incoming connection is not |
| **Background audio is hardened** | Voice is push-to-talk and foreground only |

Build: minSdk 31 (needed for `createOnDeviceSpeechRecognizer`), targetSdk 36 for v1.0, `arm64-v8a` only. Versions are pinned in `gradle/libs.versions.toml` (read on 30 Nov 2026: Android Gradle Plugin 9.5.1, Compose 1.13.0, Room 3.0.3 with `BundledSQLiteDriver`). These are newer than most training data, so read the current release notes before writing build files.

## 11. Backup and restore

- **Export.** "Export backup" streams `homie-backup-YYYY-MM-DD.zip` (a database snapshot and the photos) to a place she picks through the system file picker. The snapshot comes from SQLite itself (`VACUUM INTO`, checked in week 0), so it is safe while the app runs.
- **Import.** "Import backup" restores the database and photos, then creates a new `device_id`. Without a new id the two phones' change logs would fork.
- **Reminder.** If she has not exported for 30 days, Homie says so.
- **Cloud.** Android Auto Backup is off. It is capped at 25 MB and would not carry photos.
- **New phone.** Export on the old phone, import on the new. Device-to-device transfer may also carry the data; week-0 test 21 checks it.
- **Mistakes copy.** A delete reaches both phones after v1.2. The 30-day Trash is the guard.

## 12. Updates and signing

- **Signed APKs on GitHub Releases.** GitHub Actions builds and tests every push. A tagged release builds the signed APK and publishes it with its SHA-256 and a `version.json`. The Android SDK is downloaded in CI and never committed.
- **The keystore** is created first, valid for 25 years or more. It lives as a protected secret plus two offline encrypted copies. Losing it ends updates: a different key is a different app.
- **Developer registration.** The package is registered in Google's free limited-distribution account (no fee, up to 50 devices) before the global verification rollout starts in January 2027. The owner does this (D7); it needs the signing key's SHA-256.
- **In-app updater (*planned v1.1*).** Off by default and labelled. A daily WorkManager job on Wi-Fi fetches `version.json`, checks the SHA-256, and installs through `PackageInstaller` with `UPDATE_PACKAGES_WITHOUT_USER_ACTION` after one "Install unknown apps" approval. Whether that is truly silent on these phones is a test. Before v1.1 the owner installs updates with `adb install -r`.
- **Other channels.** F-Droid and IzzyOnDroid are revisited at v1.0.

## 13. Testing

| What | How | Needs |
|---|---|---|
| `:core` | JVM tests on the laptop (`./gradlew :core:test`): tree rules, phonetic key, matcher, slot parser, clock, budget maths. Search quality uses a fixed list of household queries in English, Hindi and Hinglish, each with its expected answer in the top three. The frozen prototype's tests are the source of the first cases | JDK only |
| `:data` | Room tests with an in-memory database and the same bundled SQLite as the phone: schema, soft delete, history snapshots, change rows, content-addressed photos, backup round trip. Every schema change from v1.0 on needs a migration test (Room schema export) | JVM or emulator |
| Voice and AI | Fakes: `FakeSpeechEngine` returns scripted hypotheses and `FakeTagger` returns scripted suggestions. No test needs a microphone, a model or the internet | JVM |
| UI | Checks of the three main screens on the owner's test phone over USB, at normal and at the largest font and display size. No emulator (laptop disk) | Owner's phone |
| Privacy | A test fails the build if the app manifest asks for more permissions than the list in this document, or if a network client is used outside the updater and model downloader | JVM |
| Sync (*planned v1.2*) | Two in-memory databases exchange change rows. Property tests check that merging in any order gives the same result, and that no loop is ever created | JVM |
| Speech accuracy | The family's recorded sentences, scored when an engine or model changes. Recordings stay on the phones and are never committed | Phone |

`./gradlew check` runs unit tests, Android lint and Spotless with ktlint.

### The week-0 device test plan

A throw-away spike app and one session with the mother. Full table with 23 questions is in report section 13. The ones that decide this document:

| Question | Decides |
|---|---|
| Exact phones: Android and patch level, chip, memory, page size, Play services present | Every estimate here |
| Is the on-device recogniser available for hi-IN and en-IN, and does it work in airplane mode with zero network traffic from Homie? Which script does it return? | Engine A, D4 |
| Whisper engine B: release-build latency, peak memory, heat after 20 queries; Swift against Collabora plus transliteration on the same recordings | Engine B, D5 |
| Item-and-place accuracy: 60 sentences from each of two speakers, 40 in a quiet room and 20 in the kitchen | v1.0 default engine |
| A scan of 3,000 synthetic keys on the phone | Scan or FTS5 |
| Does platform SQLite accept `fts5` and `VACUUM INTO`? | Search and backup design |
| Does a local Hindi TTS voice exist and is it clear to her? | Read aloud |
| Do native libraries load without a 16 KB warning? Real APK size | Size budget |
| Silent self-update from a GitHub release | Updater design |
| Does the limited-distribution handshake work in India and on her phone? | D7 |
| Gemini and Find Hub with dummy items | D8, scope |
| Does device-to-device transfer carry the database and photos? | Backup design |
| NSD between the two phones on the home router; does advertising need `ACCESS_LOCAL_NETWORK`? | v1.2 plan |
| Foreground service overnight and battery (later) | v1.3 listener |
| The mother's session: her words for places, 20 put-away and 20 ask sentences, button size 56, 72 and 96 dp, photo first or voice first (D10) | The test set, labels, UX |

## 14. What Homie deliberately does not have

| Not here | Because |
|---|---|
| A server, a home computer, Docker, a Raspberry Pi | One app on one phone is the product |
| Accounts, sign-in, e-mail, password reset | A household is not an organisation |
| Telemetry, analytics, crash reporting | It would break the one promise the product makes |
| ML Kit, Play services SDKs, Nearby Connections | They are not permissive and they send data to Google (D3) |
| Online AI, including Gemini smart questions | Not in v1.0 to v1.3 (D1) |
| A language model that decides what she meant | The button decides the intent; a parser only fills slots |
| A vector database, or search by meaning in the core | Unneeded at a few thousand items; the phonetic key does the work |
| A SQLite tokenizer for Hindi | It breaks Devanagari words; the key is made in app code |
| Background AI or background voice | Android 17 limits background memory and hardens background audio |
| Exact alarms, Quick Settings tile, reliance on Assistant or App Actions | Fragile on makers' battery managers and being replaced |
| Cloud backup, Android Auto Backup | Capped at 25 MB, leaves the phone, misses photos |
| A wake word | Push-to-talk is clearer and cheaper |
| Keeping camera originals | Breaks the 2 GB budget |
| Sync before v1.2, grocery lots, bills and warranties | Later releases, only if wanted (see [ROADMAP.md](ROADMAP.md)) |
