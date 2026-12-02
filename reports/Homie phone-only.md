# Homie on two phones: a native Android app, voice first, AI last

**Build Homie as one small native Android app (Kotlin, Jetpack Compose, arm64 only) that keeps everything in a local SQLite database and treats every AI feature as an optional download.** The database is Room 3 with the bundled SQLite driver. Search does not rely on SQLite's tokenizer. App code turns Devanagari, Hinglish and English into one phonetic key, and a plain scan of those keys is probably fast enough for a few thousand items. Voice sits behind one interface with two engines: Android's own on-device recogniser (0 MB in the app) and whisper.cpp with a small Hinglish Whisper model (about 55 MB). A test on the two real phones picks the default. AI has three tiers: no model files at all (colour from the photo, rule-based smart questions), a 188 MB image-naming model, and an optional 738 MB small vision-language model that I would build last, if ever. ML Kit stays out. Both phones keep a full copy of the data and will later swap changes directly over home Wi-Fi, using a hand-written change log. The first release runs on one phone, but its data model is already built for that sync. Releases are signed APKs on GitHub, built by GitHub Actions, with an opt-in updater. Register the package name now in Google's free limited-distribution account (up to 50 devices), because developer verification starts globally in January 2027. The screen is two giant buttons ("Rakh diya" and "Kahan hai?") and one confirm card, so the button decides the intent and the parser only fills slots. Storage stays inside 2 GB: about 0.8 GB with no optional AI and about 1.7 GB with every optional model. The notes cannot settle most of the real risks (Hinglish accuracy, memory, heat, the Hindi voice pack). They need one test week on the two phones, and the plan is in section 12.

How to read the labels. **Measured** means someone ran it, and the source says who. **Vendor-claimed** means the maker published it. **Estimate** means reasoning, not a measurement. **Checked for this report** means I re-read the page on 30 November 2026 to settle a contradiction. This is research, not legal advice.

---

## 1. The recommendation on one page

**Every row has a manual path that works with no model running.** That keeps project rule 2 ("AI is optional") true.

| Area | Recommendation | Main risk |
|---|---|---|
| Platform | Native Kotlin and Compose, Android only, arm64-v8a only, `:app` / `:core` (pure Kotlin) / `:data` / `:ai` modules | Kotlin tools are newer than most training data (AGP 9.5, Room 3), so pin versions |
| Database | Room 3.0.3 with `BundledSQLiteDriver` (androidx.sqlite 2.7.1), about 1.3 MB for arm64 (measured) | None serious |
| Search | Normalise in app code to one phonetic key across three scripts; scan keys; FTS5 optional | Key rules need tuning on the mother's real words |
| Voice | One interface, two engines: Android on-device recogniser, and whisper.cpp plus a Hinglish model; push-to-talk; typing always available | No Hinglish accuracy measurement exists for any engine on a mid-range phone |
| Read aloud | Android `TextToSpeech` if a local Hindi voice exists; text always on screen | Offline Hindi voice may not exist |
| AI | Tier 0 none; tier 1 SigLIP 2 (188 MB); tier 2 Qwen3.5-0.8B vision (738 MB, last) | Quality on Indian household photos is unmeasured |
| Smart questions | Rules over the wardrobe table, templated Hindi text | Cannot answer free-form questions |
| Sync | Peer-to-peer, change log, per-field last-writer-wins; not in v1, but the data model is ready | The two phones must "meet"; Android 17 local-network rules; phone makers kill background services |
| Backup | The other phone, plus an "Export backup" zip streamed to a place she picks | Photos are not in Android's 25 MB cloud backup |
| Updates | GitHub Releases, opt-in in-app updater, signing key kept in two offline copies | Losing the key ends updates for good |
| Distribution | Register now in the free limited-distribution account | Rule for India not yet published |
| UX | Two home buttons, confirm card, tiles instead of typing, Hindi labels, 72 dp buttons | Labels are my proposals; the mother must test them |

---

## 2. Platform, build and data

**Go native.** Everything Homie needs (speech, camera, notifications, SQLite, JNI to whisper.cpp or llama.cpp) is first-class on Android. Flutter and React Native add a second runtime and a bridge, and a PWA cannot schedule local notifications ([platform note](../research_notes/Homie%20phone-only/app_platform_build_updates.md), section 3.1). Keep business logic (tree rules, search keys, history) in a pure-Kotlin module so it runs in fast JVM tests on the laptop.

**Versions read from official pages on 30 Nov 2026:** Android Gradle Plugin 9.5.1 (needs Gradle 9.6.0, JDK 17 or newer, Build-Tools 36.0.0) [[AGP](https://developer.android.com/build/releases/gradle-plugin)]; Compose 1.13.0 [[Compose](https://developer.android.com/jetpack/androidx/releases/compose)]; Room 3.0.3 [[Room 3](https://developer.android.com/jetpack/androidx/releases/room3)]. Room 3 uses a new package (`androidx.room3`), KSP only, and coroutines only. Tell Claude Code to read the current release notes before writing code.

**Why the bundled SQLite driver.** Android's own SQLite is built with FTS3 and FTS4 but not FTS5 (AOSP `Android.bp`; the Android 17 branch was not checked separately) [[AOSP build flags](https://android.googlesource.com/platform/external/sqlite/+/refs/heads/main/dist/Android.bp)]. Room 3's `@Fts5` needs the bundled driver [[Fts5](https://developer.android.com/reference/androidx/room3/Fts5)]. I do not claim FTS5 is needed (section 3). The bundled driver is still worth 1.3 MB: laptop tests then use the same SQLite as the phone, and Room 3 gives schema export and auto-migrations, which the project rules require from v0.2. Measured: the arm64 library is 1,281,456 bytes, contains FTS5, and is 16 KB aligned.

**Target API.** Target 36 for v1. From the sync release, test with target 37, which brings the local-network permission (section 7).

**Build.** Build on the laptop with command-line tools. Then move to GitHub Actions: standard runners are free for public repositories [[billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)]. The Android SDK licence forbids redistributing the SDK, so CI downloads it and nothing is committed [[SDK download](https://developer.android.com/studio#command-line-tools-only)]. Budget 10 to 20 minutes per release build (estimate). Store the keystore as a base64 secret in a protected environment; secrets are not passed to forked pull requests [[secrets](https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions)].

**Android 17 facts that matter.**
- **Memory limits.** On a "6 GB class" phone a visible app is capped at 4096 MiB and a background app at 2048 MiB. On 8 GB: 5120 and 3072 [[memory limiter](https://source.android.com/docs/core/perf/memory-limiter)]. Run any model only in the foreground and keep it well under about 1.5 GB resident (estimate). Whether memory-mapped model files count against the hard limit is not stated; test it.
- **Native code.** Apps targeting 37 must load downloaded `.so` files read-only. Ship all native libraries inside the APK and download only data [[API 37 changes](https://developer.android.com/about/versions/17/behavior-changes-17)].
- **Page size.** Every native library must be 16 KB aligned. NDK r28 and later do this by default [[page sizes](https://developer.android.com/guide/practices/page-sizes)].
- **Alarms.** Do not ask for exact alarms. Use WorkManager [[alarms](https://developer.android.com/develop/background-work/services/alarms/schedule)].
- **Camera intent.** Pass explicit URI grant flags now, because Android 18 restricts implicit grants [[all-apps changes](https://developer.android.com/about/versions/17/behavior-changes-all)].

**Data model: decide this before v1, because it is the one thing that is expensive to retrofit.** Use random UUIDs for nodes and history rows, a per-install `device_id`, a hybrid logical clock on every change, soft deletes with a 30-day Trash, and photos named by the SHA-256 of their bytes ([sync note](../research_notes/Homie%20phone-only/sync_two_phones.md), section 3.3). The old integer ids and "delete a node deletes its history" rule do not survive sync. This replaces part of `docs/DATA_MODEL.md`.

---

## 3. Search in Hindi, Hinglish and English

**Normalise in app code and do not trust any SQLite tokenizer with Devanagari.** I measured FTS5 `unicode61` on SQLite 3.45.1 (laptop, not phone): it cuts Hindi words at every vowel sign. "चाबी कहाँ पासपोर्ट" became tokens `कह, च, ट, प, ब, र, सप`, and a query for "चाबी" also returned "चूबे", a different word. Adding the vowel signs as `tokenchars` keeps words whole, but then "कहां" no longer matches "कहाँ" and nukta spellings differ, so normalisation is needed anyway. `trigram` fails on queries under three characters ([platform note](../research_notes/Homie%20phone-only/app_platform_build_updates.md), section 3.4).

**The design (from the UX note, section 4; a design, not a tested method):**
1. Each item and place stores its English name, Devanagari name and Roman spellings, plus aliases added whenever she corrects a name.
2. Every string goes to one **phonetic key**: NFC, lower case, aspirates unaspirated, "w" to "v", "z" to "j", long vowels shortened, vowels after the first letter dropped. A table maps Devanagari into the same key space. "charger" gives `crgr`, "चार्जर" gives `crjr`, and a weighted edit distance with cheap confusable pairs (j~g, s~sh, t~d, k~g, b~v) puts them 0.5 apart.
3. Accept a match automatically only at a score of 0.85 or higher with a 0.10 margin over the runner-up. Otherwise show up to three photo tiles.
4. Run the matcher on **every** recogniser hypothesis, not only the first string.
5. Compare by scanning the key column. For 1,000 to 3,000 rows this is probably fast enough (estimate; test with 3,000 synthetic rows). If it is not, add FTS5 over the **Latin key column** with the default tokenizer. That is safe because the measured Devanagari problem disappears once the indexed text is Latin (my inference).

**A rule parser, not an LLM.** Because the button decides "put away" or "ask", the parser only fills slots: about 60 closed-class words (kahan, mein, ka/ki/ke, rakha, hai, and their spellings) and 8 to 10 sentence shapes. No permissively licensed Hinglish intent parser or dataset was found ([UX note](../research_notes/Homie%20phone-only/ux_and_features_on_phone.md), section 4.1). The HiACC corpus is CC BY-NC and cannot be used. So the test set is the family's own sentences. Proposed target: on 100 recorded sentences, the right item and place on the first card at least 8 times in 10, and the right item in the top three at least 9 in 10.

---

## 4. Voice

**Put voice behind one interface and let a test on the two phones choose the default.** I found no trustworthy published measurement of Hindi or Hinglish recognition on a mid-range phone for any option. The only real-phone speed figure is for a 2019 Galaxy S10 ([speech note](../research_notes/Homie%20phone-only/speech_on_phone.md), section 1).

| | Engine A: Android on-device recogniser | Engine B: whisper.cpp plus Hinglish Whisper |
|---|---|---|
| Size in app | 0 MB; the Hindi pack lives in Google's app (size not found) | about 55 MB (q5_0 GGML, community conversion) plus a few MB of native code |
| Output script | Devanagari; English words transliterated (one developer's test) | Latin Hinglish when decoded with the `en` token |
| Offline | Yes after a one-time pack download over Wi-Fi (API contract) | Yes, always |
| Depends on | Google's system app and an OEM setting | Nothing outside the APK |
| Speed | Real-time streaming; no measurement | Estimate 0.7 to 2 s per short command with a reduced audio context |
| Risk | May be missing on some phones; one real test made "dizzy" into "डीसी" | Training-data licences (section 11d); no accuracy figure for her voice |

**Engine A rules.** Call only `createOnDeviceSpeechRecognizer` (API 31), and only after `isOnDeviceRecognitionAvailable()`. Never call plain `createSpeechRecognizer`: its documentation says it is "likely to stream audio to remote servers" [[SpeechRecognizer](https://developer.android.com/reference/android/speech/SpeechRecognizer)]. `EXTRA_PREFER_OFFLINE` is only a hint. Download the Hindi pack during setup (`checkRecognitionSupport`, `triggerModelDownload`, API 33 and 34). Use hi-IN with en-IN language switching at high precision on Android 14 and later, and pass household names as `EXTRA_BIASING_STRINGS` (whether Google's service honours it is unverified) [[RecognizerIntent](https://developer.android.com/reference/android/speech/RecognizerIntent)]. A real test with a Hindi-speaking mother is the only evidence for this setup [[write-up](https://hackernoon.com/testing-androids-on-device-speech-recognition-with-hindi-english-code-switching)]. It is one speaker, no counts.

**Engine B rules.** whisper.cpp v1.9.6 (MIT) [[releases](https://github.com/ggml-org/whisper.cpp/releases)]. Use a release build only. The S10 figure of 105.6 s for a 30 s clip (third-party measured) is very likely a debug build, since the official example says to pick "release" [[example README](https://raw.githubusercontent.com/ggml-org/whisper.cpp/HEAD/examples/whisper.android/README.md)]. Use Silero VAD (MIT, 2.2 MB ONNX) to trim silence and reject empty clips, because Whisper invents text from silence [[Silero](https://github.com/snakers4/silero-vad)]. No wake word.

**Dropped:** stock Whisper tiny and base for Hindi (above 100% word error rate, per the Whisper paper), Moonshine (no Hindi speech-to-text), Vosk (Hindi only, stale; kept as a last-resort Hindi-only fallback), and every LLM-style recogniser or AI4Bharat Conformer (0.6B+ parameters, 523 MB to 1.9 GB).

**Voice rules for the mother.** Voice capture is push-to-talk and foreground only, because Android 17 hardens background audio. Show a big animated mic, a beep and live text, since users in a Telugu voice-app study did not know whether the app was listening [[HCI-NLP 2025](https://aclanthology.org/2025.hcinlp-1.6.pdf)]. Never use the keyboard's voice button: Gboard's newer dictation processes audio at Google [[Gboard](https://support.google.com/gboard/answer/17468539?hl=en)].

**Reading answers aloud.** Use Android `TextToSpeech` first. At run time check that a Hindi voice exists and that `Voice.isNetworkConnectionRequired()` is false [[Voice](https://developer.android.com/reference/android/speech/tts/Voice)]. Whether Google's Hindi voice works offline was not confirmed from a primary source. The fallback is `indic-tiny-tts-hindi` (about 90 MB, MIT code, CC-BY-4.0 weights; new, one author, no phone timing) [[model](https://huggingface.co/sulabhkatiyar/indic-tiny-tts-hindi)]. Piper, MMS-TTS, Supertonic-3 and anything that needs espeak-ng (GPL-3.0) are out. Read-aloud is optional and the text is always shown.

---

## 5. AI tiers

**Do not make a generative model the default.** Nothing permissive that understands photos and fits near 1 GB has been shown to name household items reliably in Hindi on a mid-range phone ([AI note](../research_notes/Homie%20phone-only/ondevice_ai_vision_llm.md), section 1). Every AI result is a suggestion the mother confirms, never a fact written straight to the database.

| Tier | What it does | Size | Licence | Status |
|---|---|---|---|---|
| 0: no model files | Colour of clothes with AndroidX Palette on a centre crop, mapped to about 12 named colours; rule-based smart questions; manual naming | KB | Apache-2.0 | Build first |
| 1: image naming | SigLIP 2 base image encoder (LiteRT, FP16) compared with label embeddings that I precompute on the laptop. The 1.1 GB text tower never ships | 185 MB + about 3 MB | Apache-2.0 | Optional download |
| 2: caption and chat | Qwen3.5-0.8B with vision (llama.cpp, GGUF Q4_K_M plus a 205 MB image projector). Photo to name and caption | 738 MB | Apache-2.0 | Last; maybe never |
| Bonus | Gemini Nano through AICore, only if `checkStatus()` says the phone qualifies | OS-owned | ML Kit terms | Detect only |

**Tier 1 details.** SigLIP 2 ran at about 60 ms on a Pixel 8a GPU and 313 ms on CPU (vendor card, converter-measured) [[card](https://huggingface.co/litert-community/SigLIP2-base-patch16-224)]. It finds only labels on my list. Hindi text-to-image recall was only about 28% in Immich's test, which is why labels are English with a Hindi alias table. Quality on kurtas, sarees and steel containers is unmeasured.

**Tier 2 details.** Expect 10 to 15 s per photo on a mid-range CPU (estimate). The 0.8B model's Hindi is weak (MMMLU 44.3 against 63.1 for the 2B model, vendor card), so treat Hindi output as a draft [[Qwen3.5-0.8B](https://huggingface.co/Qwen/Qwen3.5-0.8B)]. Force non-thinking mode, since small Qwen models can loop. Run one photo at a time, in the foreground. Heat is real: an 8B model pushed one flagship phone to a severe thermal state in 1 to 2 minutes (self-reported), so never tag a whole gallery in one go [[pocket-llama](https://github.com/RomanQuintero/pocket-llama)]. Use the CPU backend; Google's own card says the GPU build ran out of memory on a Pixel 8a [[Qwen3.5-2B card](https://huggingface.co/litert-community/Qwen3.5-2B)].

**Rejected for size or licence.**
- Gemma 4 E2B is Apache-2.0 and the best quality, but its file is 2.59 GB ([LiteRT-LM Gemma 4](https://developers.google.com/edge/litert-lm/models/gemma-4)). It would fit only if the cap were about 4 GB.
- Qwen3.5-2B with vision is about 1.95 GB.
- MiniCPM-V 4.7 1B is 1.5 to 1.7 GB with its projector.
- Gemma 3 and 3n carry the Gemma terms.
- Moondream 3 is `license:other`.
- ImageNet-trained classifiers have unresolved dataset terms.

**Smart questions ("aaj kaunsa rang pehnu?").** Use rules over the wardrobe table: last worn, occasion, clean or dirty, weather band, no repeat of yesterday's colour. Output a ranked list of two or three garments with a templated Hindi or Hinglish reason. It works offline, cannot hallucinate, and passes the "no AI needed" rule. For weather, use four buttons (garmi, sardi, baarish, theek). Open-Meteo would send the house's coordinates and IP address, which the operator may keep for 90 days, and its free use is non-commercial only [[terms](https://open-meteo.com/en/terms)]. Online Gemini is an owner decision (section 12, D1).

**Libraries.** Run tier 1 on LiteRT (Apache-2.0, v2.4.1) and tier 2 on llama.cpp (MIT). Barcodes, when wanted, use zxing-cpp 3.2.0 (Apache-2.0; 833 KB arm64, measured). Devanagari OCR for packet labels has no permissive phone option researched in these notes; the earlier computer-based report names RapidOCR and Tesseract, but their phone fit is untested. Defer OCR.

---

## 6. UX for the mother

**The screen decides the intent; the grammar only fills slots.** Home has two halves: "रख दिया / Rakh diya" and "कहाँ है? / Kahan hai?", plus a thin "ध्यान दें" strip when something needs attention. Seven screens exist and she normally sees three: Home, Put away, Ask. The wireframes and a 30-row Hindi, Hinglish and English label table are in the [UX note](../research_notes/Homie%20phone-only/ux_and_features_on_phone.md), section 3. The labels are my proposals and must be read to her.

**Rules taken from the evidence:**
- **Words, icon and voice together.** Text-only interfaces were unusable for first-time low-literacy users; graphical cues with voice help (Medhi et al., ToCHI 2011, medium strength, feature-phone era) [[paper](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/ToCHI2711_Medhi.pdf)].
- **Never save before she taps Yes.** One confirm card normally; two or three photo tiles when confidence is low; a 10-second undo. A raw transcript can be confidently wrong.
- **Always show photo, place and age.** A memory aid that was right 72% of the time was called not accurate enough, so "यहाँ नहीं है" is always one tap away.
- **Typing is a fallback, not the main path.** Every voice failure ends in "Phir se boliye" or "Likh kar batao", never a dead end.
- **Big targets.** 72 dp main buttons (my estimate; 48 dp is only Android's minimum), text in sp, and test at the largest font.
- **Show one language at a time,** Hindi by default. Avoid first-person verbs so the text does not pick a gender.

**Photos.** Use the system camera through `ACTION_IMAGE_CAPTURE`, which needs no CAMERA permission and uses the camera she knows. Resize on capture to 1024 px long side and store WebP lossy at quality 75. I measured 0.158 bytes per pixel on 8 Kodak test images (WebP) against 0.200 (JPEG), which gives about 124 KB per photo at 1024 px (estimate by extrapolation; real cupboard photos may be smaller). Keep photos in app-private storage and a 256 px thumbnail for lists.

**Expiry.** One daily WorkManager job and an in-app "ध्यान दें" list as the source of truth. Ask for notification permission the first time she sets an expiry date. Phone makers' battery managers can kill background work, so never rely on the notification alone.

**Do not depend on** Google Assistant, Gemini or App Actions to open Homie (Assistant is being replaced by Gemini; AppFunctions was private preview as of May 2026). Skip Quick Settings tiles; Google advises against tiles that only launch an app.

**The phone itself is now a competitor.** Since the September 2026 Android Drop, Gemini can "remember where you put" an item and save it, with an optional photo, in Find Hub's "Remembered" tab on Android 16 and later [[Google](https://blog.google/products-and-platforms/platforms/android/android-drop-september-2026/)]. Hindi support and cloud storage are unconfirmed. It is a flat list with no nesting, history, expiry or clothes ([similar-apps note](../research_notes/Homie%20phone-only/similar_phone_apps.md), section 5). No open-source Android app combines nested places, photos, history, expiry, Hindi voice and clothes. The closest are weeks-old single-developer projects: Hob and Onde Guardei? (both MIT) are the best design references; FoodRecords (Apache-2.0) for expiry. Dispensa (GPL-3.0 in its repository), Formica (AGPL-3.0) and FreshMate are ideas only.

---

## 7. Two phones: sync and backup

**Build peer-to-peer: each phone holds a full copy and they exchange changes.** A "server phone" fails whenever that phone is off, and the other would need a full copy anyway, which is peer-to-peer plus extra work. Each phone is then also the other's backup ([sync note](../research_notes/Homie%20phone-only/sync_two_phones.md)).

**Hand-write it.** No library fits. Ditto, ObjectBox Sync, Couchbase Lite P2P and the PowerSync service are commercial, source-available or need a server. cr-sqlite has had no tagged release since January 2024. Automerge-Java is 0.0.x with no licence file at its root. Yjs is document-shaped. The design:
- Append-only `change` rows per field edit, keyed by `(device_id, seq)`, each with a hybrid logical clock.
- Per-field last-writer-wins, so a rename on one phone and a move on the other both survive.
- Deletes are tombstones. A move that would create a loop is skipped, using the replay-in-clock-order idea from Kleppmann et al.
- A box deleted on one phone while something is put into it on the other is kept, with a plain note.
- History rows are immutable and never conflict.
- Photos are named by hash, so they never conflict, and sync after the metadata.
- Clamp phone clocks that are more than about 24 hours off (estimate) and show "check the date on Mum's phone".

**The link.** Mutual TLS 1.3 with self-signed keys pinned by fingerprint, paired once by a QR code on one phone. Discovery uses Android NSD (mDNS) on the home Wi-Fi. Skip Google Nearby Connections: it needs Play services and sends usage analytics to Google unless the user opts out [[Nearby](https://developers.google.com/nearby/connections/overview)].

**The hard part is meeting, not merging.** Nothing can wake a phone without Google's push servers, so one phone must be listening. Ship "Sync now while both apps are open" first. Add an optional foreground service (type `connectedDevice`) later, after measuring battery on the real phones. Both listener options need the Android 17 `ACCESS_LOCAL_NETWORK` permission when targeting API 37. Addresses from NSD resolve calls are exempt on the dialling side, but accepting an incoming connection is not ([permission](https://developer.android.com/privacy-and-security/local-network-permission)). Whether advertising itself needs it is not stated; test.

**Backup.** "Export backup" writes `homie-backup-YYYY-MM-DD.zip` (a database snapshot plus photos) through the system file picker. **Stream it straight to the chosen place; do not build a second copy on the phone**, because the full-AI case leaves only about 330 MB spare (section 9). Turn off Android cloud Auto Backup with `dataExtractionRules` but keep device-to-device transfer. Auto Backup is capped at 25 MB, uploads to Google Drive, and would not carry photos anyway [[Auto Backup](https://developer.android.com/identity/data/autobackup)]. **After any restore, create a new `device_id`**, or the two logs fork. Syncing copies mistakes (a delete reaches both phones), so keep the 30-day Trash and remind her to export if she has not for 30 days.

**Effort.** The sync note's table adds up to roughly 5 to 6 weeks for sync, photos, the conflict notes and the listener (estimate, one developer). Its headline figure for the log-and-merge core alone is 3 to 5 weeks.

---

## 8. Updates and distribution

**Ship signed APKs on GitHub Releases and register the app with Google now.** This costs nothing and keeps updates working when verification reaches India.

| Date | Event | Source |
|---|---|---|
| 30 Sep 2026 | Enforcement live for seven named app stores in Brazil, Indonesia, Singapore, Thailand | [guide](https://developer.android.com/developer-verification/guides.md.txt) |
| 15 Jul 2026 (FAQ) | Direct sideloading "won't apply yet" | [FAQ](https://developer.android.com/developer-verification/guides/faq.md.txt) |
| 19 Nov 2026 | Global rollout begins January 2027 with the same seven distributors, then expands to all installation sources on certified devices "over several months" (checked for this report) | [Google post](https://developer.android.com/blog/posts/android-developer-verification-2027) |
| India | No India-specific date in any official source I read | - |

An unregistered app can then be installed or updated only with ADB or an "advanced flow" (developer options, a one-time 24-hour wait, biometrics or PIN). The mother cannot reasonably do that. Whether an already-installed unregistered app keeps running is not stated. Register first so it never matters.

**The free account.** Limited distribution: no fee, no government ID, a Google account with 2-Step Verification, a Google payments profile (legal name and address), a contact e-mail, and a QR or link handshake with consent on each device. It can be upgraded to a full account later but not the reverse. Pick a distinctive package name such as `io.github.sharmaji1907.homie`. Registration needs the SHA-256 of the signing key, so **create the final keystore first**, valid 25 years or more, with two offline encrypted copies. A different key means a different app and a fresh install [[signing](https://developer.android.com/studio/publish/app-signing)]. Registration ties the developer's legal name to the package; it sends no user data.

**The in-app updater.** Off by default, clearly labelled. It uses `PackageInstaller` with `UPDATE_PACKAGES_WITHOUT_USER_ACTION`, which can make a self-update near-silent after the first "Install unknown apps" approval ([session params](https://developer.android.com/reference/android/content/pm/PackageInstaller.SessionParams); whether it truly skips the prompt on these phones is a test). Check a small `version.json` on the latest release and verify a published SHA-256 before installing. Unauthenticated GitHub API calls are limited to 60 per hour per IP, which is plenty. The check reveals only the phone's IP address and app version to GitHub. A daily WorkManager job on Wi-Fi is enough. Release assets can be up to 2 GiB each, so GitHub Releases can also host the model files.

**Other channels.** Obtainium is GPL-3.0, so recommend it as a separate optional app and never bundle it. F-Droid would reject proprietary libraries such as ML Kit. IzzyOnDroid accepts developer-signed APKs. Revisit both at v1.0 if Homie goes public. For strangers' phones a free limited account does not scale; a full account is US$25 with government ID. Decide that later.

---

## 9. Storage budget

**Homie fits in 2 GB in every configuration; the full-AI case is tight but safe.** Figures are in MB. All app, update and database sizes are estimates until measured; model sizes come from the cited model pages; photo size is the extrapolation in section 6.

| Item | No optional AI | + Tier 1 | + Tiers 1 and 2 | Basis |
|---|---|---|---|---|
| App (APK, installed, arm64; Compose, whisper.cpp, LiteRT, SQLite 1.3 MB) | 60 | 60 | 60 | Estimate: 20 to 60 MB, upper end |
| Space for one update download | 60 | 60 | 60 | Estimate: a second APK exists briefly |
| Voice: Hinglish Whisper q5_0 (55) + VAD (1) + optional TTS fallback (90) | 150 | 150 | 150 | Model pages; TTS only if no local voice |
| Tier 1: SigLIP 2 FP16 + label embeddings | 0 | 188 | 188 | Model card |
| Tier 2: Qwen3.5-0.8B Q4_K_M (533) + projector (205) | 0 | 0 | 738 | Unsloth GGUF listing |
| Database (a few thousand rows plus history and change log) | 25 | 25 | 25 | Estimate: under 20 MB |
| Photos and thumbnails, capped in settings | 500 | 500 | 500 | About 4,000 photos at 125 KB, or about 1,250 to 2,000 at 250 to 400 KB (estimates) |
| **Homie total** | **795** | **983** | **1,721** | |
| **Headroom** (2,048 MB minus total, kept free) | **1,253** | **1,065** | **327** | |

Notes on the table:
- **Not counted but on the same phone.** Google's Hindi speech pack and any Android Hindi voice live in Google's apps (sizes not found). Check them on the phones and reserve them from the headroom.
- **Model downloads.** Download models directly to their final file with resume and no unpack step. A 738 MB file that is copied or unpacked can briefly need twice the space.
- **Backup export** is streamed to the destination, as in section 7.
- **If the photo cap is hit,** show "Homie is using N MB of 2 GB" and stop new photos. Both phones share the same data, so both reach the cap together.
- **Do not keep original camera files;** a modern phone photo is several MB and would break the budget in a few hundred items.

---

## 10. Recommended build order

**Ship a single-phone v1 that does the core loop, then add one big thing per release.** Calendar estimates are mine, for one developer working with Claude Code, and are not from the notes except where stated.

| Release | Build | What the mother can do afterwards | Rough time |
|---|---|---|---|
| **Week 0: test spike** (not a release) | Throw-away app, free developer account, signing key, tests in section 12 | Nothing yet. She reads labels and says 20 sentences | 1 week |
| **v1.0 Put away and ask** | Home with two buttons; voice put-away and ask (engine A, or B if the test says so); system-camera photo; confirm card with tiles; typed fallback; place picker; history of moves; "mil gaya" and "yahan nahi hai"; export and import backup; storage screen; sync-ready data model | Say where she put something, with a photo; ask where something is; correct a wrong guess; see the same answer with place and age; type if voice fails | 4 to 6 weeks |
| **v1.1 Keeps itself true** | Expiry dates and the "ध्यान दें" list; one daily notification; Trash and undo; colour tag from Palette; opt-in updater; read-aloud if a local Hindi voice exists | Be told what expires soon; mark things used up; hear answers; get fixes without the owner visiting | 2 to 3 weeks |
| **v1.2 Two phones** | QR pairing, pinned TLS, NSD, "Sync now" while both apps are open, last-synced label, conflict notes | See what the owner added and the reverse; lose a phone without losing the list | 4 to 5 weeks (sync note's table) |
| **v1.3 Quiet sync and smart help** | Optional background listener after battery tests; rule-based "aaj kya pehnu"; tier 1 name suggestions as optional download | Sync without opening both apps; ask which dress to wear; get name and colour suggestions from a photo | 3 to 4 weeks |
| **v1.4 and later (each only if wanted)** | Tier 2 vision model; barcode scan (zxing-cpp); home-screen widget; Devanagari OCR; online Gemini (if allowed); F-Droid | Extras, none needed for daily use | Not estimated |

**Which phone first.** The mother's phone holds the inventory in v1. The owner's phone is for testing and the one-time setup (Hindi pack, microphone and notification permission, the updater). Two separate inventories before sync would confuse her.

**Docs come first.** `CLAUDE.md` and `docs/` still describe a Python and FastAPI server. By project rule 5, rewrite the PRD, architecture, data model, tech stack and roadmap for the phone before v1.0. This report does not change any of them.

---

## 11. Conflicts between the notes, and where I land

**Five conflicts were named in the brief, plus four I found while merging.** For each: the positions, my position, and what the notes cannot settle.

### (a) ML Kit Image Labeling and Devanagari OCR in the default tier

- **Positions.** The AI note puts ML Kit Image Labeling (about 430 labels, +5.7 MB) and Devanagari text recognition (about 4 MB per script) in the default tier. The platform, speech and UX notes say ML Kit sends metrics to Google and is under proprietary terms, and the AI note's own traps section says the same.
- **Checked for this report.** ML Kit's terms say the APIs "may contact Google servers from time to time in order to receive things like bug fixes, updated models" and "send metrics about the performance and utilization of the APIs in your app to Google". They also say ML Kit "does not send" the input data or outputs to Google, and that the developer must inform users [[ML Kit terms](https://developers.google.com/ml-kit/terms)]. The data disclosure lists diagnostic data [[disclosure](https://developers.google.com/ml-kit/android-data-disclosure)].
- **My position: ML Kit is not in the default build, and not in v1 to v1.3.** Three reasons. (1) Rule 1 says nothing leaves the phone, and metrics do. (2) Rule 3 allows only permissive licences for code and weights, and ML Kit is a proprietary binary under Google's terms. It also blocks F-Droid. (3) The gain is small: the label map has about 430 coarse English labels, and "Shirt" and "Bottle" are missing. Palette (colour) and SigLIP 2 (category and name) cover the same job with plain files and no Google network code. OCR is not needed for the core loop, so defer it.
- **Not settled.** Whether the bundled image labeller actually makes network calls was not confirmed by any note. A packet capture on a test phone would answer it. If SigLIP 2 fails on real photos, revisit ML Kit as a separate optional build, labelled and off by default (decision D3).

### (b) The free account limit: 20 or 50 devices

- **Checked for this report.** Google's limited-distribution page now says "Share apps with up to 50 devices". Google's 19 Nov 2026 post says it expanded the limit "from 20 to 50 authorized devices" [[page](https://developer.android.com/developer-verification/guides/limited-distribution), [post](https://developer.android.com/blog/posts/android-developer-verification-2027)]. The notes say the 15 Jul guide table and the FAQ still show 20; I did not re-fetch those.
- **Resolved: 50 is current and 20 is the older figure.** Two phones fit either way, so nothing in Homie depends on the number.

### (c) Output script: Devanagari from Android, Latin from Whisper Hinglish

- **Positions.** The speech note finds Latin output simplest, because English nouns come out in English spelling. The UX note finds Android returns Devanagari with English words transliterated, with unstable spellings.
- **My position: the matcher is script-agnostic.** The recogniser interface returns a list of hypotheses, each tagged with its script. Every hypothesis, and every stored name and alias, goes through the phonetic key in section 3. Latin and Devanagari then meet in the same key space. When she corrects a name, Homie stores the new spelling as an alias.
- **Not settled.** The key rules are untested on real speech. No key can repair a plausible wrong word such as "डीसी" for "dizzy". The confirm card and the photo are the defence. The week-one test measures "item and place found", not word error rate, for this reason.

### (d) Training-data licences of the Whisper Hinglish models

| Model | Weights | Training data | Verdict |
|---|---|---|---|
| Oriserve Whisper-Hindi2Hinglish-Swift (whisper-base) | Apache-2.0 | "Specially curated proprietary dataset", labelled by an unnamed model; not disclosed | Weights pass the rule. Data cannot be audited |
| abhishekgautamm/whisper-base-hinglish | MIT | Includes SLURP, whose audio is CC BY-NC 4.0 (checked for this report: text CC BY 4.0, audio CC BY-NC 4.0 [[SLURP](https://github.com/pswietojanski/slurp)]); the card says to check corpus licences before commercial use. Other corpora (MUCS, SPIRE, Fluent Speech Commands) were not confirmed | Exclude from any redistributed build |
| Collabora whisper-base-hindi | CC-BY-4.0 | About 3,000 h, all listed with licences (mostly CC BY, CC0, Apache; one CC BY-SA set) | Cleanest chain, but Devanagari only, and CC-BY is not on the literal list |

- **My position.** Do not put any Hinglish model inside the repository or the APK. Treat each as a separately downloaded file with its own licence line in `docs/TECH_STACK.md`. Test all three privately in week one. If Swift is accepted, record "training data undisclosed" next to it. If the owner wants a fully traceable chain, use Collabora plus Hindi-to-Latin transliteration in Homie, once CC-BY-4.0 is accepted (D2).
- **Not settled.** Whether non-commercial training audio affects a model's weights legally is outside what these notes can answer, and I do not claim an answer. The hardware and accuracy comparison also needs the week-one recordings.

### (e) Hindi search: FTS5 tokenisation versus normalisation in app code

- **Positions.** The platform note measured FTS5's failure on Devanagari and says to normalise. The earlier report (home-computer design) used FTS5 with a Devanagari-safe `unicode61` tokenizer plus trigram. The UX note says a linear scan is enough and wondered whether a bundled SQLite had FTS5.
- **My position: normalise in app code, and treat FTS5 as an optional index over the Latin key column.** This agrees with the measurement and with the earlier report's `tokenchars` idea, which still needs normalisation on top.
- **Not settled.** The measurement is on laptop SQLite 3.45.1, not on a phone. Whether a scan of a few thousand rows is fast enough on the phones is an estimate. The platform SQLite on Android 17 was not tested for FTS5 or an ICU tokenizer.

### Four further conflicts

- **(f) Which recogniser is the default.** The UX and similar-apps notes start with Android's recogniser; the speech note says test first. I side with the speech note: build A first, behind the interface, and promote B when the test says A fails for her voice. B costs about a week to wire in if A fails.
- **(g) Is the local-network permission relevant?** The platform note calls it "not relevant to a phone-only app, which uses no LAN". The sync note says the listening phone needs it. Both are right: not relevant for v1, relevant from v1.2 when targeting API 37.
- **(h) Photo size.** The notes give 125 KB (WebP 1024 px, measured bytes per pixel then scaled), 150 to 300 KB (JPEG 1,280 px) and 150 to 400 KB. The budget uses 125 KB but caps by megabytes, not by photo count, so a wrong guess cannot break the 2 GB limit.
- **(i) "Android 16 added a built-in on-device engine".** One blog in the UX and speech notes says so; the speech note rates it low quality. Ignore it until a phone test shows it.

---

## 12. Decisions for the owner

**Eleven questions. My recommendation is first in each; none needs more than a yes or no.**

**D0. Rewrite CLAUDE.md rule 1 for a phone with no server?** Rule 1 now says "the one allowed network call is to the local model server". On a phone there is no such server. Update checks, model downloads, Google's one-time Hindi pack download and any online option are all network calls. *Options:* (a) keep rule 1 word for word, which forbids the updater and model downloads; (b) change it to "nothing leaves the phone by default; user-started downloads from GitHub are allowed; any other online feature is off by default, labelled, and sends the minimum". *Recommend (b).* The privacy rule file already says online features must be off by default and labelled. I stopped at this conflict rather than work around it, and changed no file.

**D1. Allow online smart questions through the Gemini free tier?** Rule 1 says local only. The free tier lets Google use submitted content to improve products, and human reviewers may read inputs and outputs. Users must be 18 or older, and quota is shared per project [[terms](https://aistudio.google.com/docs/terms), [pricing](https://aistudio.google.com/docs/pricing)]. *Options:* (a) never; (b) opt-in later, owner pastes their own key, anonymised summary only ("3 tops: red cotton, blue linen; 31 C"), the payload shown before sending; (c) on by default. *Recommend (a) for v1 to v1.3 and (b) only if the rule-based answers feel too stiff.* Never (c).

**D2. Accept CC-BY-4.0 for optional model and data files?** It would allow Collabora whisper-base-hindi, indic-tiny-tts-hindi, laghu-tts and Open-Meteo data. It is not on the literal list ("MIT, BSD, Apache-2.0, ISC or similar"). *Options:* (a) no; (b) yes for separately downloaded files, with attribution on a licences screen and in `docs/TECH_STACK.md`; keep CC-BY-SA, non-commercial and OpenRAIL out. *Recommend (b).* The privacy rule already accepts a share-alike data licence as an optional download with attribution, and CC-BY asks for less.

**D3. Accept ML Kit?** *Options:* (a) never; (b) only as a separate, labelled, off-by-default build if SigLIP 2 fails on real photos; (c) in the default build. *Recommend (a) for now, with (b) as the fallback.* See 11(a). Platform APIs (`SpeechRecognizer`, `TextToSpeech`, Palette) are not ML Kit.

**D4. Is Android's own on-device recogniser and Hindi voice acceptable as the default?** It is Google's proprietary pack, not shipped by Homie. Its on-device behaviour is an API contract, not a published guarantee. *Options:* (a) yes, if an airplane-mode test and per-app network accounting show nothing leaves, with whisper.cpp as the open fallback; (b) whisper.cpp only. *Recommend (a), decided by the week-one test.*

**D5. Which Hinglish Whisper model is acceptable?** See 11(d). *Options:* (a) Swift, noting undisclosed data; (b) Collabora Hindi plus transliteration, needing D2; (c) abhishekgautamm for private testing only. *Recommend (a) if accuracy is clearly better in the test, else (b). Never ship (c) in a release.*

**D6. Sync in v1 or later?** *Options:* (a) v1 with sync (adds about 5 weeks and Android 17 permission, battery and router risk to the first release); (b) v1 single-phone with the sync-ready model, sync in v1.2; (c) never. *Recommend (b).* A working single phone is already a complete product, and export and import covers "new phone".

**D7. Register the free limited-distribution account now?** It needs 2-Step Verification, a payments profile with the owner's legal name and address, and sharing the legal name with Google. *Options:* (a) now; (b) when v1.0 is ready; (c) never, and rely on ADB or the advanced flow. *Recommend (a).* Registration is open now, enforcement starts in January 2027, and the key and package name are permanent anyway. Confirm the QR handshake works on the mother's phone in India.

**D8. Try Gemini's "remember where you put" in Find Hub first?** *Options:* (a) yes, a 30-minute test on day one; (b) skip. *Recommend (a), with dummy items only* (it likely stores data on the Google account, which is unconfirmed). If it understands her Hindi and she likes it, narrow Homie to what it lacks: nested places, history, expiry, clothes and local-only storage.

**D9. Who holds the inventory in v1, and who sets up?** *Recommend* the mother's phone, with the owner doing setup in person (Hindi pack, permissions, battery exemption, updater switch). A 15-minute setup is a UX goal to test.

**D10. Voice or photo first for put-away?** *Recommend* photo optional, then voice, as in the wireframe, and ask her in the week-one session. This one is hers, not the owner's.

---

## 13. What only testing on the two phones can answer

**Run these in the first week with a throw-away spike app, then one session with the mother.** Pass lines marked "proposal" are mine, not from a benchmark. Keep all recordings on the phones, delete them after, and never commit them.

| # | Question | How | What decides |
|---|---|---|---|
| 1 | What are the exact phones? Android and security-patch level, chip, `MemTotal`, page size (4 or 16 KB), Play services present | `getprop`, `adb shell getconf PAGE_SIZE`, `/proc/meminfo` | Every later estimate |
| 2 | Memory tier and limits | `am memory-limiter status` | Tier 2 size ceiling |
| 3 | Does Gemini plus Find Hub understand her Hindi? (dummy items) | 30 minutes on her phone | D8 and scope |
| 4 | Does the Limited Distribution handshake work in India and on her phone? Is "Install unknown apps" allowed (no managed policy)? | Real account, QR, install | D7 |
| 5 | Does a silent self-update skip the prompt? | Spike app updates itself from a GitHub release | Updater design |
| 6 | Does platform SQLite accept `fts5`? Does `VACUUM INTO` work? Do bundled and platform SQLite behave like the laptop on Devanagari? | Small SQL script in the spike | Search design (e) |
| 7 | How fast is a scan of 3,000 synthetic rows with the phonetic key? | Timer in the spike | Scan versus FTS5 |
| 8 | Is the on-device recogniser available for hi-IN and en-IN? What size is the pack? Does it work in airplane mode with zero network traffic from Homie? | `isOnDeviceRecognitionAvailable`, `checkRecognitionSupport`, per-app network stats | Engine A, D4 |
| 9 | Which script does engine A give? Do language switching and biasing strings help? | 60 sentences per speaker | Section 11(c) |
| 10 | Engine B: release-build latency (median, worst) for 2 to 6 s clips with full and reduced audio context; peak RAM; heat after 20 queries; battery per 100 queries | Same recordings, `dumpsys meminfo` | Engine choice |
| 11 | Compare Swift, abhishekgautamm (private only) and Collabora plus transliteration on identical recordings. Does a household-vocabulary prompt help or hurt? | Score "item and place found" | D5 |
| 12 | Voice accuracy for the mother: 90% or better item-and-place on the first card, 9 in 10 in the top three (proposal) | 60 sentences each in quiet room at 30 cm, kitchen noise at 1 m, hurried tone; at least 15 English, 15 Hindi, 30 mixed | v1 default |
| 13 | Does a local Hindi TTS voice exist (`getVoices`, `isNetworkConnectionRequired`)? Does she find it clear (three-point scale)? | 10 answers through each voice | Read-aloud |
| 14 | Do native libraries load without the 16 KB back-compat warning? What is the real APK size? | `zipalign -c -P 16`, `apkanalyzer` | Size budget |
| 15 | SigLIP 2 on 50 real photos (kurtas, sarees, steel containers, packets) against plain Palette; int8 size and accuracy | In-house photo set | Tier 1 value |
| 16 | Qwen3.5-0.8B: seconds per photo, peak RSS, heat on both phones; does the GPU backend run out of memory? Do memory-mapped weights count towards the limit? | AI Edge Gallery's benchmark screen, then a real build | Tier 2 go or no-go |
| 17 | Does `checkStatus()` for Gemini Nano pass on either phone? | Spike call | Bonus tier only |
| 18 | NSD: do the phones find each other on the home router (client isolation, mesh, 2.4 or 5 GHz)? How long? | Two-phone spike | Sync design |
| 19 | Does advertising need `ACCESS_LOCAL_NETWORK` at target 37? Is a custom trust manager OK with certificate transparency on? | Target-37 spike | v1.2 plan |
| 20 | Does a foreground service survive overnight on both phones? Battery per day with it? Is the notification clear to her? | `dumpsys batterystats` over days | v1.3 listener |
| 21 | Does device-to-device phone transfer carry the database and photos when cloud backup is excluded? | Test on a spare phone if one exists | Backup design |
| 22 | Do bundled libraries and the app stay stable at the largest font and display size? | Largest settings | UX |
| 23 | **The mother's session (30 to 60 minutes):** which language and script she speaks and reads; her words for places (almirah, patti, khana, dabba, peti, tijori, pooja ghar); 20 "where did you put it" and 20 "where is it" sentences; the labels; Yes and No buttons at 56, 72 and 96 dp; noise at home; whether she likes read-aloud; photo first or voice first; how she names colours; which groceries matter and when she would notice a reminder | Paper notes; phone only if she agrees | The test set, labels, D10 |

Decision rule for voice: pick the default per phone by item-and-place accuracy first and latency second; keep the other engine as the fallback; record the choice in `docs/ARCHITECTURE.md`.

---

## 14. Sources

**The six research notes** (all in `research_notes/Homie phone-only/`): `app_platform_build_updates.md`, `speech_on_phone.md`, `ondevice_ai_vision_llm.md`, `sync_two_phones.md`, `ux_and_features_on_phone.md`, `similar_phone_apps.md`. Every figure above carries the label it had in its note. The notes themselves list the earlier report's research notes as sources of the Whisper and Silero sizes. Earlier report for style and for the OCR names: `reports/Homie free tools and Claude skills.md`.

**Checked for this report on 30 Nov 2026** (to resolve conflicts):
- https://developer.android.com/developer-verification/guides/limited-distribution : limit "up to 50 devices", free, no government ID, requirements.
- https://developer.android.com/blog/posts/android-developer-verification-2027 : 19 Nov 2026; global rollout from January 2027; limit raised from 20 to 50.
- https://developers.google.com/ml-kit/terms : metrics sent to Google; server contact; input not sent; duty to inform users.
- https://github.com/pswietojanski/slurp : SLURP audio CC BY-NC 4.0, text CC BY 4.0.
- The Hugging Face card of abhishekgautamm/whisper-base-hinglish could not be opened for this check; its claims rest on the speech note.

**Platform, build, database, updates**
- https://developer.android.com/build/releases/gradle-plugin (AGP 9.5)
- https://developer.android.com/jetpack/androidx/releases/compose (Compose 1.13.0)
- https://developer.android.com/jetpack/androidx/releases/room3 (Room 3.0.3)
- https://developer.android.com/jetpack/androidx/releases/sqlite (androidx.sqlite 2.7.1)
- https://developer.android.com/reference/androidx/room3/Fts5 (FTS5 needs the bundled driver)
- https://android.googlesource.com/platform/external/sqlite/+/refs/heads/main/dist/Android.bp (AOSP flags)
- https://dl.google.com/android/maven2/androidx/sqlite/sqlite-bundled-android/2.7.1/sqlite-bundled-android-2.7.1.aar (inspected: 1,281,456 bytes arm64)
- https://developer.android.com/studio#command-line-tools-only (command-line tools, SDK licence)
- https://docs.github.com/en/billing/concepts/product-billing/github-actions (free runners)
- https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions (secrets)
- https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases (release limits)
- https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api (60 per hour)
- https://developer.android.com/studio/publish/app-signing (key loss, validity)
- https://source.android.com/docs/core/perf/memory-limiter (Android 17 limits)
- https://developer.android.com/about/versions/17/behavior-changes-all and https://developer.android.com/about/versions/17/behavior-changes-17 (Android 17 changes)
- https://developer.android.com/guide/practices/page-sizes (16 KB)
- https://developer.android.com/develop/background-work/services/alarms/schedule (alarms)
- https://developer.android.com/reference/android/content/pm/PackageInstaller.SessionParams (silent update)
- https://developer.android.com/developer-verification/guides.md.txt , https://developer.android.com/developer-verification/guides/faq.md.txt , https://developer.android.com/developer-verification/guides/open-source-app-registration.md.txt (verification guides, FAQ, registries)
- https://github.com/ImranR98/Obtainium (GPL-3.0) ; https://www.f-droid.org/en/docs/Inclusion_Policy/ ; https://izzyondroid.org/docs/general/AppInclusionPolicy/

**Speech**
- https://developer.android.com/reference/android/speech/SpeechRecognizer , https://developer.android.com/reference/android/speech/RecognizerIntent , https://developer.android.com/reference/android/speech/RecognitionSupport
- https://hackernoon.com/testing-androids-on-device-speech-recognition-with-hindi-english-code-switching (one-speaker test)
- https://developers.google.com/ml-kit/genai/speech-recognition/android (ML Kit GenAI speech; alpha; hi-IN beta)
- https://github.com/ggml-org/whisper.cpp/releases ; https://raw.githubusercontent.com/ggml-org/whisper.cpp/HEAD/examples/whisper.android/README.md
- https://voiceping.net/en/blog/research-offline-speech-transcription-benchmark/ (Galaxy S10 timings)
- https://huggingface.co/Oriserve/Whisper-Hindi2Hinglish-Swift ; https://huggingface.co/anish2305/airnote-hinglish-stt-ggml (55.3 MB q5_0)
- https://huggingface.co/abhishekgautamm/whisper-base-hinglish ; https://huggingface.co/collabora/whisper-base-hindi
- https://github.com/snakers4/silero-vad ; https://github.com/k2-fsa/sherpa-onnx ; https://alphacephei.com/vosk/models
- https://developer.android.com/reference/android/speech/tts/Voice ; https://huggingface.co/sulabhkatiyar/indic-tiny-tts-hindi
- https://support.google.com/gboard/answer/17468539?hl=en ; https://arxiv.org/pdf/2212.04356 (Whisper paper)

**AI**
- https://developers.google.com/edge/litert-lm/models/gemma-4 (Gemma 4 sizes)
- https://huggingface.co/litert-community/SigLIP2-base-patch16-224 (SigLIP 2, 185 MB)
- https://huggingface.co/Qwen/Qwen3.5-0.8B ; https://huggingface.co/litert-community/Qwen3.5-0.8B ; https://huggingface.co/litert-community/Qwen3.5-2B ; https://huggingface.co/api/models/unsloth/Qwen3.5-0.8B-GGUF?blobs=true
- https://github.com/ggml-org/llama.cpp/releases ; https://github.com/google-ai-edge/LiteRT-LM
- https://github.com/RomanQuintero/pocket-llama (self-reported thermal data)
- https://developers.google.com/ml-kit/android-data-disclosure ; https://developers.google.com/ml-kit/genai/prompt/android/get-started
- https://open-meteo.com/en/terms ; https://aistudio.google.com/docs/terms ; https://aistudio.google.com/docs/pricing
- https://github.com/zxing-cpp/zxing-cpp (barcodes; 833 KB arm64 measured in the UX note)

**Sync and backup**
- https://developer.android.com/privacy-and-security/local-network-permission
- https://developers.google.com/nearby/connections/overview
- https://developer.android.com/develop/connectivity/wifi/use-nsd
- https://developer.android.com/develop/background-work/services/fgs/service-types
- https://developer.android.com/identity/data/autobackup
- https://martin.kleppmann.com/2021/10/07/crdt-tree-move-operation.html ; https://www.cse.buffalo.edu//~demirbas/publications/hlc.pdf
- https://github.com/vlcn-io/cr-sqlite ; https://github.com/automerge/automerge-java

**UX and similar apps**
- https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/ToCHI2711_Medhi.pdf ; https://aclanthology.org/2025.hcinlp-1.6.pdf ; https://arxiv.org/abs/2403.02421
- https://developer.android.com/training/permissions/evaluating (system camera intent) ; https://developer.android.com/develop/ui/views/notifications/notification-permission
- https://developers.google.com/speed/webp/docs/webp_study (WebP versus JPEG)
- https://blog.google/products-and-platforms/platforms/android/android-drop-september-2026/ ; https://9to5google.com/2026/09/11/find-hub-remembered/ ; https://www.digitaltrends.com/cool-tech/gemini-can-now-remember-where-you-store-your-belongings-so-you-dont-have-to/
- https://github.com/bigdevwhale/hob ; https://github.com/alunoadsnoite/onde-guardei ; https://github.com/NielsLee/FoodRecords ; https://github.com/enricofrigo/dispensa ; https://github.com/nidamanx/formica ; https://github.com/google-ai-edge/gallery
