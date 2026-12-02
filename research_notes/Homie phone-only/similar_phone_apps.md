# Similar phone apps and open-source Android projects (state as of 30 November 2026)

Method. GitHub and Codeberg figures (stars, licence, dates, release assets) come from the public APIs queried on 2026-11-30. F-Droid dates are the "Added on" date of the latest version on the app's F-Droid page. Feature text is from each app's own README or store page. "UNVERIFIED" marks anything I could not confirm at a primary source. Stars and downloads are small for almost every project here, so treat them as "exists and is alive", not as proof of quality. Gaps are marked GAP; the main ones are Indian-market reviews and rupee pricing, and on-device speed on mid-range phones.

## 1. Bottom line

- No open-source Android app combines nested places, photos, history, expiry, Hindi/Hinglish and voice. The closest are tiny, weeks-old projects by single developers: Hob (MIT, rooms/places/numbered boxes, English and Russian, no voice, 0 stars), Onde Guardei? (MIT, Flutter, nested locations plus location-change history, Portuguese UI) and boxorg (MIT, photo plus numbered box, no nesting). Each is a design reference, not a base to fork.
- For expiry, the only permissively licensed finished apps are FoodRecords/"Fridgey" (Apache-2.0, Kotlin, 186 stars, v2.2.10 on 2026-04-12) and Baly Groceries Tracker (MIT, Flutter, 3 stars). Dispensa, the most featureful pantry app, is GPL-3.0 in its repository even though F-Droid's page says MIT (see section 2), so copy ideas, not code.
- Two-phone sync without a server already has a working pattern: Formica (AGPL-3.0, so ideas only) exports a file, the other phone previews and merges it, keeps the last 5 pre-import copies and can undo. Dispensa syncs through a shared folder (Syncthing, WebDAV, Google Drive) with a QR-code invite. For two phones this file-or-folder approach is enough; no server is needed.
- Homebox, Grocy, Ferret, Kept and OpenBin have no official Android apps that I found. Only Grocy has a real community Android client (patzly/grocy-android, GPL-3.0, 1,214 stars), and it needs a Grocy server. Ferret and Kept are web apps (PWAs). Nothing to reuse from them for a no-server design except ideas.
- Voice on Android has three realistic routes, with a catch each. (a) The system `SpeechRecognizer` on-device mode (API 31+) with hi-IN: free, zero APK size, but a builder testing it with his Hindi-speaking mother in October 2026 found English words in Hindi sentences came back as wrong Devanagari until he switched to high-precision language switching (Android 14+), and some Android 12 phones have no on-device recognizer at all. (b) Google's ML Kit GenAI Speech Recognition: lists hi-IN, but only as beta, the API is alpha, and "Advanced" mode runs only on Pixel 10/11 and Galaxy S26-class chips; "Basic" works on API 31+. It is a proprietary Google SDK, which may conflict with the project's "permissive licences only" rule (my reading, owner to decide). (c) Bundle whisper.cpp (MIT) or sherpa-onnx (Apache-2.0): fully open, but model files cost storage and Hindi quality depends on a fine-tuned model.
- The 2 GB cap rules out Gemma 4 E2B as a downloaded model: Google lists it at 2.58 GB on disk (E4B 3.65 GB). Smaller models are needed, or an OS-managed model (AICore/Gemini Nano) that sits outside the app's storage; that route works only on supported devices and is not open source.
- Reference apps for on-device AI show the real costs: PocketPal AI's APK is 281 MB, AI Edge Gallery's is 83 MB (103 MB for chip-specific builds), and their issue trackers are full of model-load crashes, GPU instability and, on Android 16 phones, a 16 KB memory-page-size crash. A phone-only Homie should keep AI strictly optional and download models on demand.
- The biggest competitor is the phone itself: since the September 2026 Android Drop, Gemini can "remember where you put" items and save them, with an optional photo, in Google's Find Hub "Remembered" tab (Android 16+, where Gemini and Find Hub are available; Hindi support and cloud storage not confirmed). It is a flat list with no nesting, history, expiry or clothes. Test it on the owner's phones in Hindi before finalising scope.
- What looks new (inferred from this survey, not proven; Gemini plus Find Hub covers only the simplest slice): a free, offline, no-server household memory that is voice-first in Hindi/Hinglish for a non-technical user, covering clothes, groceries with expiry, and nested places with history. Each ingredient exists separately; the combination, and the Hindi voice, do not exist as open source that I could find.
- Reuse rather than build: Android Room/Compose patterns from Hob, FoodRecords or Dispensa (Dispensa for ideas only); whisper.cpp or sherpa-onnx for speech; the AI Edge Gallery codebase (Apache-2.0) as a reference for model download, ASR and TTS wiring; Formica's merge-by-file design as an idea. Do not copy code from Dispensa, FreshMate, Prepper, Formica, ChatterUI or Grocy Android (all GPL or AGPL).

## 2. Open-source Android apps

Licence column states what the repository's LICENSE file or the F-Droid page says. "Reusable?" means code could be copied into an MIT project.

| Name | Licence | Last release | Popularity | Stack | Features | Voice / Hindi / AI | Reusable? |
|---|---|---|---|---|---|---|---|
| [Hob](https://github.com/bigdevwhale/hob) | MIT (LICENSE file; GitHub shows "NOASSERTION") | v1.0.4, 2026-11-25 | 0 stars; created 2026-11-06; APK about 4 MB | Kotlin, Jetpack Compose, Room, DataStore; Android 9+ | Places > rooms > "places to keep things" > numbered boxes; "where is" search; lent-things reminders; children's clothes size tracking; yearly clear-out; one-file backup and CSV; no internet permission | None. English and Russian only | Yes (MIT), but brand new and unproven. Best data-model and UX reference |
| [Onde Guardei?](https://github.com/alunoadsnoite/onde-guardei) | MIT | v0.5.1, 2026-11-22 (F-Droid 2026-11-25) | 3 stars; created 2026-10-21 | Dart (Flutter); Android 7+ | Photos and names; nested locations; location-change history; accent-insensitive search; drafts; photo-inclusive backup and restore; no account | None. Brazilian Portuguese UI (0.5.0 notes mention English and Spanish) | Yes (MIT). Closest match to "nested places plus history" |
| [boxorg](https://codeberg.org/anderslum/boxorg) | MIT | v1.1.2, 2026-10-22 (F-Droid 2026-10-25) | 4 stars on Codeberg; created 2026-08-09; APK about 18 MB (arm64) | TypeScript (React Native, UNVERIFIED which framework); Android 7+ | Photo of each item, frame it, assign to a numbered box; search by label or `#12`; photo shown with each match; no nesting | None | Yes (MIT). Simple, photo-first idea |
| [Flindex](https://f-droid.org/en/packages/de.asmw.flindex/) | MIT | v1.1.0, 2022-06-17 | not checked | Not checked; APK 19 MiB | Containers marked with NFC tags or barcodes; search; import/export | None | Stale (4 years); NFC idea only |
| [Dispensa: Pantry & Expiry](https://github.com/enricofrigo/dispensa) | GPL-3.0 in the repo's LICENSE file; F-Droid's page says MIT. Treat as GPL until the author clarifies | v0.1.19, 2026-11-25 (F-Droid) | 29 stars; created 2025-07-21; APK 3.6 MiB | Java, Gradle modules for sync (Drive, WebDAV, local folder) | Barcode lookup (Open Food Facts), expiry-date OCR from the label, shelf life after opening, custom storage locations, shopping list, family sync by QR invite, backups | None. English, Italian, German, Brazilian Portuguese | No (GPL). Ideas: opened-package shelf life, folder-based sync |
| [FoodRecords ("Fridgey")](https://github.com/NielsLee/FoodRecords) | Apache-2.0 | v2.2.10, 2026-04-12 | 186 stars; 20 open issues; APK 16 MB; about 447 downloads of the latest APK | Kotlin; Android 8+ | Photo, name, production date and shelf life per food; sorted by time to expiry; notifications | None stated. Chinese/English origin | Yes (Apache-2.0). Best permissive expiry reference |
| [FreshMate](https://github.com/Battor/freshmate) | GPL-3.0-or-later | 0.2.8, 2026-10-12 (F-Droid) | 4 stars | Kotlin | Expiry buckets, reminders, history with restore; offline; update check opt-in | None. Chinese and English | No (GPL) |
| [Baly Groceries Tracker](https://github.com/rw-account/baly_groceries_tracker) | MIT | v1.1.5, 2026-09-09 | 3 stars; APK about 25 MB | Dart (Flutter) | Stock-level tracking of staples, run-out alerts | None | Yes (MIT), tiny |
| [Prepper](https://gitlab.com/escapedcanadian/prepper) | GPL-3.0-only | 0.8.3, 2026-10-22 | 0 stars on GitLab | Not checked; Android 13+ | Barcode/QR; containers with arbitrary nesting; expiry and shelf life; backup | None | No (GPL). Nesting model is an idea |
| [Formica](https://github.com/nidamanx/formica) | AGPL-3.0 | v1.0.1, 2026-11-27 | 1 star; created 2026-11-23; APK about 2 MB | Kotlin; Android 8+; no internet permission | Pantry with packs and expiry, opened-on dates, minimum stock, shopping list, daily notification; two-phone sync by exchanging a file with preview, merge, last-5 backups, undo | None. EN, IT, FR, DE, ES | No (AGPL). Merge-by-file design is the idea worth copying |
| [Shelfie](https://github.com/qwiklly/Shelfie) | MIT | v2.0.0, 2026-11-15 | 9 stars; APK about 34 MB | C# .NET MAUI Blazor; optional ASP.NET sync server | Barcode (Open Food Facts), expiry reminders, shopping list, custom categories, storage places, history, CSV | None. English and Russian | Yes (MIT) but stack is unusual; the optional server is against the no-server constraint |
| [ClosetArchive / MyCloset X](https://github.com/bahaaTuffaha/Project-ClosetArchive) | MIT | v1.2.0, 2026-07-19 (F-Droid 2026-07-21) | 44 stars; 1,376 downloads of the latest APK; APK 101 MB | TypeScript (React Native) | Clothing items, filtering, event log, collections, laundry notifications, local import/export, "export wardrobe for LLM" | None | Yes (MIT). Only open wardrobe app found; 101 MB APK is a warning on size |
| [Magic Home Inventory](https://github.com/TWiStErRob/net.twisterrob.inventory) | GitHub's API shows none; LICENSE file not checked | v1.2.0 on GitHub, 2023-08-30; Play Store app | 23 stars; 173 open issues | Java | Long-running Play Store home inventory app | UNVERIFIED | Unknown; check before any reuse |
| [HomeBasket](https://github.com/joker7866/homebasket) | None (no licence file seen); all rights reserved by default | v1.0.2, 2026-10-15 | 0 stars; APK about 30 MB | Kotlin, Compose, Material 3, Room (22 tables), Hilt | Indian-household pantry with expiry, meal planner, shopping list, budget reports; barcode and bill scanning with Google ML Kit; voice commands; encrypted backups | Hindi, Tamil, English UI; voice command parser (how good is unverified) | No licence, so no. Shows an Indian-household feature set |
| [SafeHome Inventory](https://github.com/GitHub-HackDay/safe-home-inventory) | None | Hackathon, 2025-10-21 | 4 stars | Kotlin, CameraX, ONNX Runtime Mobile 1.18, YOLOv8n | Camera detection of household objects, claimed about 170 ms per frame (README claim) | On-device detection | No. YOLOv8 is Ultralytics, ruled out by Homie's rules |
| [Grocy Android](https://github.com/patzly/grocy-android) | GPL-3.0 | v3.8.3, 2026-01-02 | 1,214 stars; 179 open issues; APK 36 MB | Java | Companion client for a Grocy server | None | No (GPL); needs a server |

Not open source but closest in concept: Store & Forget (proprietary, freemium, Android only; photograph items, "Smart Scan", plain-language "where is it" search, QR location labels, local-first with Google Drive or Nextcloud backup). Source: its Product Hunt and AlternativeTo listings, mostly developer-written; Play Store page not found.

What users complain about (limited evidence). The open-source apps above have too few issues to show patterns. Two signals: Magic Home Inventory has 173 open issues for 23 stars, and the earlier research already cites commercial-app reviews complaining about too many steps and unreliable sync. I did not read per-app reviews; this is a gap.

Observations worth acting on:
- Almost all of these are weeks or months old and single-developer; some read as AI-assisted. Release cadence is not evidence of maturity.
- Only Hob and HomeBasket touch Indian use (HomeBasket) or "children's clothes" (Hob). Nobody ships Hindi voice.
- APK sizes vary from 2 MB (Formica, native Kotlin) to 101 MB (React Native). Homie's 2 GB cap is not threatened by the app itself; models are the problem.

## 3. Server projects' Android apps

| Project | Licence | Android app? | Notes |
|---|---|---|---|
| Homebox (sysadminsmedia) | AGPL-3.0 | No official app found | A GitHub discussion on the original repo says "there is no Homebox app for Android" ([discussion 849](https://github.com/hay-kot/homebox/discussions/849)). A third-party iOS app, "Manager for Homebox", exists. Use is through the browser. Not confirmed whether a community Android client exists (UNVERIFIED) |
| Grocy | MIT (server) | Yes, community: Grocy Android (GPL-3.0, 1,214 stars, v3.8.3 2026-01-02) | Needs a running Grocy server. Also Grocy Fridge Scanner (earlier note: Kotlin, on-device Gemma, README says MIT but no licence file, 0 stars) |
| Ferret | MIT | None found | React 19 PWA; earlier note says AI features need your own model servers. Installing a PWA over plain HTTP is blocked on phones |
| Kept | AGPL-3.0 | None found | Earlier note says it "installs as an offline-capable app" (PWA) and needs Postgres |
| OpenBin | AGPL-3.0 | None found | Web app |
| Home Organizer "HO-AI" | GPL | Android companion exists (earlier note) | Built partly because browsers block camera and microphone over local HTTP |

Takeaway: none of these gives a no-server Android app to reuse. A PWA could in principle be served from the phone itself, but the earlier research already found plain-HTTP limits (no service worker, no live camera or microphone). A native Android app avoids that.

## 4. On-device AI reference apps

Figures from GitHub API on 2026-11-30 unless noted.

| Name | Licence | Stack | Runtime | Models | Notes |
|---|---|---|---|---|---|
| [Google AI Edge Gallery](https://github.com/google-ai-edge/gallery) | Apache-2.0 | Kotlin (Android) | LiteRT, LiteRT-LM; ML Kit for speech on Android | Gemma 4 (E2B/E4B), FunctionGemma 270M, EmbeddingGemma 2; ASR/TTS bundles (Parakeet-TDT 0.6B, Kokoro-82M and others on non-Android) | 25,525 stars; v1.0.23 on 2026-11-04; APK 83 MB (chip-specific builds 103 MB); Android 12+; 504 open issues. Voice chat added 2026-11-10. Issues: GPU instability on Pixel 8/10 Pro, "Failed to create engine" with Gemma-4-E4B. Best open reference for model download and voice wiring |
| Gemma 4 E2B (model, via LiteRT-LM) | Apache-2.0 | n/a | LiteRT-LM | Gemma 4 E2B | Google's table: 2.58 GB on disk; on Galaxy S26 Ultra CPU 557 tok/s prefill, 47 tok/s decode, 1.8 s to first token, 1,733 MB peak; GPU 52 tok/s decode, 676 MB peak; Raspberry Pi 5 (16 GB) CPU 8 tok/s decode. Flagship numbers only; no mid-range numbers found. [LiteRT-LM](https://github.com/google-ai-edge/LiteRT-LM) is Apache-2.0, v0.20.0 on 2026-11-23 |
| [whisper.cpp](https://github.com/ggml-org/whisper.cpp) | MIT | C/C++ with Android example `examples/whisper.android` | ggml (CPU) | Whisper tiny to large; Hindi via multilingual or fine-tuned models | 55,685 stars; v1.9.6 on 2026-11-23. Its example README recommends the tiny or base models on Android. No whisper.cpp timing on a mid-range phone found (gap); Arm and Qualcomm publish figures only for flagship chips |
| [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | Apache-2.0 | C++ with Kotlin/Java API; AAR 49 MB | ONNX Runtime | Many ASR, TTS, VAD models | 16,335 stars; v2.0.3 on 2026-11-22. Official lists did not show a Hindi Whisper model in my search; a third-party pack ("indic-asr-onnx", Whisper-small Hindi, about 358 MB int8, from vasista22's fine-tune) exists but I did not check its licence |
| [PocketPal AI](https://github.com/a-ghorbani/pocketpal-ai) | MIT | React Native, `llama.rn` and `whisper.rn` (both MIT) | llama.cpp with CPU, OpenCL/Adreno GPU, Hexagon NPU | Any GGUF (Gemma, Qwen, Phi, Llama) | 9,915 stars; v1.24.0 on 2026-11-17; APK 281 MB. Voice input is on-device Whisper (whisper.cpp). Issues: model-load crashes (#89, #147), Snapdragon 8 Gen 5 / Android 16 crash tied to the 16 KB page size (#512, closed as stale 2026-10-16). Has an opt-in phone leaderboard |
| [SmolChat-Android](https://github.com/shubham0204/SmolChat-Android) | Apache-2.0 | Kotlin | llama.cpp | Any GGUF | 926 stars; v17 on 2026-11-01; APK 111 MB. Native Kotlin llama.cpp wrapper, a cleaner base than React Native |
| [Maid](https://github.com/Mobile-Artificial-Intelligence/maid) | MIT | Flutter/TypeScript (UNVERIFIED which) | llama.cpp | GGUF | 2,793 stars; v3.0.0 on 2026-03-10; APK 81-89 MB |
| [ChatterUI](https://github.com/Vali-98/ChatterUI) | AGPL-3.0 | React Native | llama.cpp | GGUF | 2,958 stars; v0.10.0 on 2026-09-22; APK 62 MB. AGPL: ideas only |
| [MLC LLM / MLC Chat](https://github.com/mlc-ai/mlc-llm) | Apache-2.0 | Python compiler, TVM | OpenCL/Vulkan | Compiled model libraries | 23,439 stars; no GitHub "latest release" found, so Android app packaging and size UNVERIFIED |
| [Cactus](https://github.com/cactus-compute/cactus) | Apache-2.0 | Multi-platform SDK | Own runtime | Small models | 15,012 stars; created 2026-02-24; tagline "Sub-50mb agentic, voice and vision intelligence for consumer devices". Not tested by me |
| [llama.rn](https://github.com/mybigday/llama.rn) / [whisper.rn](https://github.com/mybigday/whisper.rn) | MIT | React Native bindings | llama.cpp / whisper.cpp | any | 1,081 and 811 stars; latest 2026-08. Example APK 177 MB |
| ExecuTorch | GitHub shows "NOASSERTION" (BSD-style historically; UNVERIFIED) | C++/Java | XNNPACK, etc. | PyTorch exports | 5,202 stars; v1.6.0 on 2026-11-12. Arm publishes Whisper-small/tiny ExecuTorch builds for Android |
| Layla | Proprietary (AlternativeTo) | closed | llama.cpp-style (UNVERIFIED) | 4 GB model downloaded after install | Play listing says it supports "the latest flagship phones (8GB+ RAM)"; freemium with tiers; prices conflict between listings |
| [Voxscribe](https://f-droid.org/packages/org.y20k.voxscribe/) | MIT | Android | whisper.cpp | Multilingual Whisper (needs a non-".en" model) | Offline voice input; microphone permission only, no internet permission; Hindi not explicitly confirmed |
| [WhisperInput](https://github.com/alex-vt/WhisperInput) | MIT | Android | Whisper | Whisper | Experimental offline keyboard; English documented, multilingual possible |
| ML Kit GenAI Speech Recognition | Google proprietary SDK (free) | Android, `genai-speech-recognition:1.0.0-alpha2` | AICore / Gemini Nano (Advanced) or system recognizer (Basic) | Google system models | Alpha. hi-IN is beta in both modes. Basic needs API 31+; Advanced only on Pixel 10/11 and Galaxy S26-class chipsets; unsupported on unlocked bootloaders. Zero APK cost ([docs](https://developers.google.com/ml-kit/genai/speech-recognition/android)) |
| Android `SpeechRecognizer` on-device | Platform API | Platform | System | System | API 31+; call `isOnDeviceRecognitionAvailable()` first or it throws. Real-speaker test (hi-IN, Oct 2026): some English words in Hindi speech came back as wrong Devanagari ("dizzy" became "डीसी") until `LANGUAGE_SWITCH_HIGH_PRECISION` with hi-IN and en-IN (Android 14+) was set; slower to commit but correct ([write-up](https://hackernoon.com/testing-androids-on-device-speech-recognition-with-hindi-english-code-switching)). One developer's test, not a benchmark |

Patterns across these apps:
- App size: native Kotlin apps are 2-111 MB; React Native ones 62-281 MB. Models are downloaded after install, never bundled.
- Model download is the main storage cost (Gemma 4 E2B 2.58 GB; Layla 4 GB). Whisper tiny/base and small speech models are hundreds of MB at most (exact sizes UNVERIFIED here; see earlier `speech_to_text.md`).
- Crash and compatibility reports concentrate on native libraries and GPU back-ends across many SoCs. Homie has two known phones, so it can test those exact devices.

## 5. Commercial apps in India

Scope note. I did not find any commercial app that is built for India and does "where did I keep it" with Hindi voice. What exists is below; much of it comes from store-listing snippets in search results, which I could not open in full. Prices in rupees were not found for any of these (GAP).

### 5.1 The platform itself is now a competitor: Gemini plus Find Hub "Remembered"

- Google's September 2026 Android Drop says you can ask Gemini to remember where you put items that have no tracker: "Hey Google, remember in Find Hub that I put my passport in my bedroom drawer", with an optional photo; you ask Gemini for the location later ([Google blog](https://blog.google/products-and-platforms/platforms/android/android-drop-september-2026/)).
- Find Hub 3.1.732-02 rolled out widely on 2026-09-11 with a new "Remembered" tab (bookmark icon badged with the Gemini spark) and a "Manual entry" option ([9to5Google](https://9to5google.com/2026/09/11/find-hub-remembered/)).
- It needs Android 16 or newer and works only in countries where both Gemini and Find Hub are available ([Digital Trends](https://www.digitaltrends.com/cool-tech/gemini-can-now-remember-where-you-store-your-belongings-so-you-dont-have-to/)). Both owner phones are Android 17 class, so they qualify on OS version.
- Not confirmed in anything I read: whether it works in Hindi or Hinglish, whether data is stored on the Google account (probable, since it lives in Find Hub; UNVERIFIED), whether it supports nesting, history, expiry or clothes. It is a flat list of "item, place, photo".
- Consequence: the simple "where did I put my passport" case is now free on the owner's phones if Gemini understands the mother's Hindi. Homie's value must be what Find Hub does not do: structured nested places, history of moves, expiry, clothes and groceries, a family-shared view, local-only storage. This needs a hands-on test on the real phones before the plan is fixed.

### 5.2 Play Store apps seen in search (listing snippets only; UNVERIFIED beyond the snippet)

| App | What the listing says | Hindi / voice | Notes |
|---|---|---|---|
| [NestCache](https://play.google.com/store/apps/details?id=com.nestcache.app) | Household inventory with quantities and storage locations; add by barcode, voice or manually; stored on device | Voice yes; Hindi not mentioned | Closest commercial Android match to "where is it"; premium version exists; price not seen |
| [Fango: Food Expiration Tracker](https://play.google.com/store/apps/details?id=fi.fango.app) | Expiry reminders on what to use first | Update note says Hindi was added as a language; no voice | Expiry only, no places |
| [ShelfCue: Grocery & Pantry](https://play.google.com/store/apps/details?id=com.shelfcue) | Grocery lists, pantry dates, local reminders; developer based in Goa, India; Android 10+ | Hindi and voice not mentioned | Indian developer |
| [KITCHENPAL](https://producthunt.com/r/4aac5297b264ab) | Expiry alerts, family share and sync | Not mentioned | Sync implies a cloud service (UNVERIFIED) |
| [Pantrium](https://play.google.com/store/apps/details?id=com.pantrium.app) | Colour-coded expiry dashboard, voice features | Hindi not mentioned | |
| GetWardrobe ([App Store listing](https://apps.apple.com/app/id656212466)) | Wardrobe and outfit planner; free with in-app purchases; premium unlocks unlimited items and AI outfits | Hindi listed among its languages (iOS listing) | iOS listing; Android availability not checked |
| Drapis ([Product Hunt](https://www.producthunt.com/products/drapis)) | "AI stylist for Indian closets": detects colour, type and fabric; handles sarees, kurtas, lehengas, sherwanis | Hindi not mentioned | No pricing found. Earlier notes list Stylz and Ukti as other Indian wardrobe start-ups; they did not appear in this session's searches |

### 5.3 What this suggests (inference, not data)

- Winners and losers in this category cannot be read from this survey: I found no download counts, ratings or review text for Indian users. The earlier research's reasons for failure still stand: item caps and subscriptions (Sortly's 100-item free tier), vendor clouds, no Hindi.
- Pricing pressure is on the cloud-and-subscription apps; a free local app has no item cap and no account, which is a real difference but one this survey cannot show users value.
- GAP: review text for Indian users, rupee pricing, Samsung Galaxy AI and other OEM "remember" features, whether Gemini's Find Hub memory understands Hindi.

## 6. Positioning and what to reuse

What exists:
- Place-and-box inventory, offline, photo-based: boxorg, Hob, Onde Guardei?, Flindex (all MIT).
- Expiry and pantry: Dispensa (GPL), FoodRecords (Apache-2.0), Formica (AGPL), FreshMate (GPL), Baly (MIT), Shelfie (MIT).
- Wardrobe: ClosetArchive (MIT, React Native, 101 MB APK).
- Two-phone sync without a server: Formica (file merge), Dispensa (shared folder, QR invite).
- Voice and on-device AI components: all available as open code or system APIs (section 4).
- Voice "remember where I put X" on the phone itself: Gemini with Find Hub's Remembered tab (Android 16+; flat list, photo optional; Hindi unverified).
- An Indian-household pantry app with Hindi UI and voice commands: HomeBasket (no licence).

What looks missing (my inference from this survey; I may have missed closed or non-English projects):
1. One free offline app covering all three categories (clothes, groceries with expiry, accessories/household) with nested places and a location history.
2. Voice-first use in Hindi and Hinglish for a non-technical user, with a manual path.
3. Hindi and Hinglish queries over item names ("chawal kahan hai"). No project documents this.
4. A design that treats two phones as the whole system, with simple, safe merge.

What to reuse rather than build:
- Data model and screens: study Hob (MIT) and Onde Guardei? (MIT) first; they are the only permissive apps with rooms, nested places and history. Read FoodRecords (Apache-2.0) for expiry. Check licence and age before copying anything, since these are weeks old.
- Sync: copy the idea from Formica (preview, merge, last-5 backups, undo) and Dispensa (shared folder with Syncthing, QR invite). Write the code fresh.
- Speech: start with the Android on-device recognizer using hi-IN plus en-IN and `LANGUAGE_SWITCH_HIGH_PRECISION` (Android 14+; the target phones are Android 17), with `isOnDeviceRecognitionAvailable()` checked. Keep whisper.cpp (MIT) or sherpa-onnx (Apache-2.0) as the fully open fallback, with the user able to edit and veto the transcript. Test with the mother's real speech before choosing.
- Models: do not plan for a 2.58 GB Gemma 4 E2B download under a 2 GB cap. Treat any language model as an optional small download, or use OS-managed AI where available, and keep every feature working without it.
- Reference code for on-device AI: Google AI Edge Gallery (Apache-2.0) for downloads, ASR/TTS and benchmarking; SmolChat (Apache-2.0) for a plain Kotlin llama.cpp wrapper.
- Licence hazards to avoid: Dispensa (GPL despite the F-Droid label), FreshMate, Prepper, Grocy Android (GPL); Formica, ChatterUI (AGPL); YOLOv8/Ultralytics; HomeBasket and SafeHome (no licence). ML Kit GenAI is proprietary, so the owner must decide whether it counts under "permissive licences only"; it would also bar F-Droid distribution (my inference).
- Distribution: Formica's route is a template: signed GitHub releases, SHA256SUMS, build attestation and an Obtainium link; F-Droid later. This fits "installs come from GitHub".

## 7. Sources

1. https://f-droid.org/en/packages/io.gothub.boxorg/ - boxorg listing (MIT, v1.1.2, 2026-10-25)
2. https://codeberg.org/anderslum/boxorg - boxorg repository and README; API used for stars and release assets
3. https://github.com/bigdevwhale/hob - Hob repository, README and MIT LICENSE; v1.0.4
4. https://f-droid.org/en/packages/br.com.valdenor.ondeguardei/ - Onde Guardei? listing (MIT, nested locations, history)
5. https://github.com/alunoadsnoite/onde-guardei - Onde Guardei? repository (Dart, 3 stars, v0.5.1)
6. https://f-droid.org/en/packages/de.asmw.flindex/ - Flindex listing (MIT, last version 2022-06-17)
7. https://f-droid.org/en/packages/eu.frigo.dispensa/ - Dispensa listing (says MIT; features, sync)
8. https://github.com/enricofrigo/dispensa - Dispensa repository; LICENSE file is GPL-3.0
9. https://f-droid.org/en/packages/com.battor.freshmate/ - FreshMate listing (GPL-3.0-or-later)
10. https://github.com/Battor/freshmate - FreshMate repository
11. https://f-droid.org/en/packages/lying.fengfeng.foodrecords/ - FoodRecords/"Fridgey" listing (Apache-2.0)
12. https://github.com/NielsLee/FoodRecords - FoodRecords repository (186 stars, v2.2.10)
13. https://f-droid.org/en/packages/com.baly_groceries_tracker.app/ - Baly Groceries Tracker listing (MIT)
14. https://github.com/rw-account/baly_groceries_tracker - Baly repository
15. https://f-droid.org/en/packages/io.github.escapedcanadian.prepper/ - Prepper listing (GPL-3.0-only, nesting)
16. https://f-droid.org/en/packages/com.slanttech.warecache/ - warecache companion app listing (GPL-3.0-only)
17. https://github.com/nidamanx/formica - Formica repository and README (AGPL-3.0, file merge sync)
18. https://github.com/qwiklly/Shelfie - Shelfie repository (MIT, .NET MAUI)
19. https://f-droid.org/en/packages/com.myclosetx/ - MyCloset X listing (MIT)
20. https://github.com/bahaaTuffaha/Project-ClosetArchive - ClosetArchive repository (44 stars, 101 MB APK)
21. https://github.com/TWiStErRob/net.twisterrob.inventory - Magic Home Inventory repository
22. https://github.com/joker7866/homebasket - HomeBasket repository (Hindi/Tamil UI, voice commands, no licence)
23. https://github.com/GitHub-HackDay/safe-home-inventory - hackathon app with on-device YOLOv8
24. https://github.com/patzly/grocy-android - Grocy Android client (GPL-3.0)
25. https://github.com/hay-kot/homebox/discussions/849 - discussion stating Homebox has no Android app
26. https://www.producthunt.com/products/store-forget - Store & Forget listing (proprietary, local-first)
27. https://alternativeto.net/software/store-and-forget/about/ - Store & Forget features and licence label
28. https://github.com/google-ai-edge/gallery - AI Edge Gallery repository and README (Apache-2.0)
29. https://developers.googleblog.com/on-device-speech-recognition-and-text-to-speech-in-google-ai-edge-gallery/ - Google blog, 2026-11-10, on-device ASR/TTS
30. https://ai.google.dev/edge/litert-lm/models/gemma-4 - Gemma 4 on LiteRT-LM: sizes, speeds, Apache-2.0
31. https://github.com/google-ai-edge/LiteRT-LM - LiteRT-LM repository (Apache-2.0)
32. https://github.com/google-ai-edge/gallery/issues/557 - "Failed to create engine" with Gemma-4-E4B
33. https://github.com/google-ai-edge/gallery/issues/280 - GPU stability issues on Pixel phones
34. https://github.com/ggml-org/whisper.cpp - whisper.cpp repository (MIT)
35. https://github.com/ggml-org/whisper.cpp/tree/master/examples/whisper.android - Android example (README recommends tiny or base)
36. https://github.com/k2-fsa/sherpa-onnx - sherpa-onnx repository (Apache-2.0)
37. https://huggingface.co/ippocode/indic-asr-onnx - third-party Hindi Whisper pack for sherpa-onnx (licence not checked)
38. https://github.com/a-ghorbani/pocketpal-ai - PocketPal AI repository and README (MIT)
39. https://github.com/a-ghorbani/pocketpal-ai/issues/512 - Android 16 / 16 KB page size crash report
40. https://github.com/Vali-98/ChatterUI - ChatterUI repository (AGPL-3.0)
41. https://github.com/mlc-ai/mlc-llm - MLC LLM repository (Apache-2.0)
42. https://github.com/Mobile-Artificial-Intelligence/maid - Maid repository (MIT)
43. https://github.com/shubham0204/SmolChat-Android - SmolChat repository (Apache-2.0)
44. https://github.com/cactus-compute/cactus - Cactus repository (Apache-2.0)
45. https://github.com/mybigday/llama.rn - llama.cpp React Native binding (MIT)
46. https://github.com/mybigday/whisper.rn - whisper.cpp React Native binding (MIT)
47. https://github.com/pytorch/executorch - ExecuTorch repository
48. https://play.google.com/store/apps/details?id=com.layla - Layla Play listing (4 GB model, flagship phones); licence from AlternativeTo
49. https://alternativeto.net/software/layla/about - Layla labelled proprietary and freemium
50. https://f-droid.org/packages/org.y20k.voxscribe/ - Voxscribe offline voice input (MIT, whisper.cpp)
51. https://github.com/alex-vt/WhisperInput - WhisperInput offline keyboard (MIT)
52. https://developers.google.com/ml-kit/genai/speech-recognition/android - ML Kit GenAI Speech Recognition: modes, hi-IN beta, supported devices
53. https://hackernoon.com/testing-androids-on-device-speech-recognition-with-hindi-english-code-switching - real-speaker Hindi/English test of the on-device recognizer, 2026-10-02
54. https://developer.android.com/reference/android/speech/SpeechRecognizer - platform on-device recognizer API
55. Earlier notes: `research_notes/Homie free tools and Claude skills/similar_open_source_projects.md` and `problem_and_market.md` - Ferret, Kept, OpenBin, HO-AI, Grocy Fridge Scanner and commercial-app pricing
56. https://blog.google/products-and-platforms/platforms/android/android-drop-september-2026/ - Google, September 2026 Android Drop: Gemini remembers where you put things in Find Hub
57. https://9to5google.com/2026/09/11/find-hub-remembered/ - Find Hub 3.1.732-02 rollout with the "Remembered" tab, 2026-09-11
58. https://www.digitaltrends.com/cool-tech/gemini-can-now-remember-where-you-store-your-belongings-so-you-dont-have-to/ - requirements: Android 16+, countries with Gemini and Find Hub
59. https://www.androidcentral.com/apps-software/no-tracker-tag-gemini-can-now-store-item-locations-right-in-find-hub - coverage of the same feature
60. https://play.google.com/store/apps/details?id=com.nestcache.app - NestCache listing (voice input, storage locations)
61. https://play.google.com/store/apps/details?id=fi.fango.app - Fango expiry tracker listing (Hindi added)
62. https://play.google.com/store/apps/details?id=com.shelfcue - ShelfCue listing (Goa-based developer)
63. https://play.google.com/store/apps/details?id=com.pantrium.app - Pantrium listing
64. https://producthunt.com/r/4aac5297b264ab - KITCHENPAL listing
65. https://apps.apple.com/app/id656212466 - GetWardrobe listing (Hindi among languages, in-app purchases)
66. https://www.producthunt.com/products/drapis - Drapis, AI wardrobe app for Indian closets
