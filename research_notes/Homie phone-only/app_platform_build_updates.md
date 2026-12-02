# Homie phone-only: app platform, build, updates, database, Android 16/17

Research date: 30 November 2026. Author: research agent for the Homie owner. Sources are numbered in section 6 and cited as [n].

Labels used throughout:
- **Measured (by me)**: I downloaded or ran it on the Linux laptop today. Method is stated. Laptop results are a proxy, not a phone result.
- **Measured (third party)**: someone else measured it; named in the text.
- **Vendor-stated**: from the project's own README or docs, not independently measured.
- **Estimate**: my reasoning, not a measurement. Never treat as fact.

---

## 1. Bottom line

1. **Build a native Android app: Kotlin + Jetpack Compose, Android-only, arm64-v8a only.** It is the only option where speech, camera, notifications, SQLite and JNI to llama.cpp, whisper.cpp or sherpa-onnx are first-class, where Claude Code has the most training material, and where there is no extra runtime to ship. Flutter and React Native work but add a second runtime, a larger APK and a bridge layer for no benefit on a two-phone Android-only project. A PWA cannot schedule local notifications and cannot guarantee offline Hindi speech (section 3.6).
2. **Database: Room 3.0.3 with `BundledSQLiteDriver` (androidx.sqlite 2.7.1).** Android's platform SQLite is built with FTS3/FTS4 only, not FTS5 [32]; Room 3 documents that FTS5 needs the bundled driver [30]. Cost is about 1.3 MB for arm64 (measured, section 3.4). Room 3 also gives schema export and auto-migrations, which the project rules require from v0.2.
3. **Do not trust any SQLite full-text tokenizer to handle Devanagari or Hinglish by default.** I measured that FTS5 `unicode61` cuts Hindi words at every vowel sign (section 3.4). Normalise and transliterate in app code, and treat FTS as an optional speed-up. A household inventory is small enough that a plain scan of a normalised column is probably fast enough (estimate).
4. **Distribution: GitHub Releases plus an in-app updater, opt-in and off by default.** Zero cost, works on Wi-Fi, no Play Store. Use `PackageInstaller` with `UPDATE_PACKAGES_WITHOUT_USER_ACTION` so a self-update can be near-silent after the first "Install unknown apps" approval [21]. Obtainium is GPL-3.0 [41]: acceptable as a separate optional app the user installs, never shipped inside Homie.
5. **Developer verification is the main risk, and the fix is free.** As of 30 Nov 2026 enforcement is live only for installs through seven named app stores in Brazil, Indonesia, Singapore and Thailand; direct sideloading is not yet covered [2][4]. Google announced on 19 Nov 2026 that the global rollout starts **January 2027** and will spread to **all installation sources** "over several months" [6]. India has no published date. When it reaches India, an **unregistered** app cannot be installed or updated on a certified phone except via ADB or a 24-hour "advanced flow" [2][10]. **Register Homie's package name and signing key now in a free Limited Distribution account** (no government ID, no fee, up to 50 devices) [3][6]. This covers both family phones and keeps the in-app updater working.
6. **If Homie becomes public, a free limited account does not scale.** For other people's phones the options are a Full Distribution account (US$25, government ID) [2], or users doing the advanced flow (developer options, 24 h wait, biometric or PIN) [2][10], which is not realistic for non-technical users. Decide this later; do not let it block the family build.
7. **Build on the laptop with command-line tools only, then move builds to GitHub Actions.** Standard runners are free for public repositories [36]. Current toolchain from official pages: Android Gradle Plugin 9.5.1 (needs Gradle 9.6.0, JDK 17 or newer, Build-Tools 36.0.0, max API 37) [25], Compose 1.13.0 [27], Room 3.0.3 [28], command-line tools build 15859902 [26]. The installed JDK 21 is fine for AGP's stated minimum of 17 (inference).
8. **The release signing key is the single point of failure.** Losing it means no updates and no verification registration [40][2]. Generate it once on the laptop, store it as a base64 GitHub secret behind a protected environment (secrets are not passed to forked-PR workflows [39]), and keep two offline encrypted copies.
9. **Android 17 adds a per-app memory limit that directly affects on-device AI.** On a "6 GB class" phone a visible app is capped at 4096 MiB and a background one at 2048 MiB; on 8 GB, 5120 and 3072 MiB [17]. Run any LLM only in the foreground, keep it well under about 1.5 GB resident (estimate), and test with `am memory-limiter status` on the real phones.
10. **Keep AI behind interfaces with manual fallbacks and a fake implementation.** This satisfies the project rule that AI is optional, and it is what makes the app testable on a laptop (section 3.7).

---

## 2. Options compared

| Option | Version and date | Licence | APK or download size | Fit for on-device AI and speech | Offline | Testability on Linux laptop | Maintenance status |
|---|---|---|---|---|---|---|---|
| **Native Kotlin + Compose** | Kotlin 2.4.20 (7 Sep 2026; 2.5.0-RC 11 Nov) [49]; Compose 1.13.0 (18 Nov 2026) [27]; AGP 9.5.1 [25] | Apache-2.0 (AndroidX, Kotlin); Compose Apache-2.0 | Estimate: 4-8 MB with R8 before native libs. Anecdotal: a minimal R8 Compose app was 1.9 MB, and removing the material library cut it to 504 KB [55] | Best: JNI/CMake to llama.cpp (MIT) and whisper.cpp (MIT), AAR for sherpa-onnx (Apache-2.0), LiteRT (Apache-2.0), ONNX Runtime (MIT, 59 MB AAR measured) | Yes, everything local | JVM unit tests; Robolectric (README claim of API 37 support is from an unverified mirror [54]); bundled SQLite runs on the laptop JVM [29]; emulator needs KVM (not tested here) | Google first-party, monthly releases |
| **Flutter** | 3.44.0 announced 20 May 2026; docs list a 3.47 on 12 Aug 2026 (not verified) [51] | BSD-3-Clause (not re-checked this pass) | Flutter docs describe a "Measuring your app's size" workflow [48]; blog figures range 10-22 MB for hello-world, not like-for-like [48]. Estimate: 10-15 MB per-ABI before models | Via FFI or plugins; adds a Dart-to-native bridge on top of JNI; I did not verify sherpa-onnx or llama.cpp Flutter packages | Yes | `flutter test` widget tests run headless on Linux (from general knowledge, not re-verified) | Active (Google) |
| **React Native** | 0.88 (Oct 2026); 0.89 in RC [50] | MIT | Not measured; estimate larger than native (Hermes + JS bundle) | `llama.rn` and `whisper.rn` exist and are MIT [46]; `llama.rn` v0.10+ requires the New Architecture [46] | Yes | Jest on Node 20 | Active (Meta); about two minor releases per quarter, so upgrade churn for one developer |
| **Kotlin Multiplatform / Compose Multiplatform** | Room 3 and androidx.sqlite are KMP-ready [28][29] | Apache-2.0 | Same as native on Android | Same as native | Yes | Same as native, plus shared tests | Not separately evaluated. No benefit for an Android-only app. Keep domain code in a pure-Kotlin module so KMP stays possible |
| **PWA on GitHub Pages** (IndexedDB/OPFS or SQLite WASM) | n/a | n/a | No APK; free hosting | Weak: WASM or WebGPU only (not evaluated in this pass). Web Speech API may send audio to a server; `processLocally` exists but Android Chrome and Hindi support are unconfirmed [47] | Needs a service worker; storage eviction rules not researched for Android | Playwright or similar (not researched) | Browser-dependent |

Native libraries, measured or checked today:

| Library | Version and date | Licence | Notes |
|---|---|---|---|
| llama.cpp | b12858, 30 Nov 2026 [44] | MIT [45] | Release page lists Android arm64 prebuilts (CPU, Snapdragon) |
| whisper.cpp | v1.9.6, 23 Nov 2026 [45] | MIT [45] | |
| sherpa-onnx | v2.0.3, 22 Nov 2026 [45] | Apache-2.0 [45] | Bundles its own ONNX Runtime |
| LiteRT | v2.4.1, 28 Nov 2026 [45] | Apache-2.0 [45] | |
| LiteRT-LM | v0.20.0, 23 Nov 2026 [45] | Apache-2.0 (code) [45] | Model weights it commonly runs have their own terms; not checked here |
| ONNX Runtime Android | 1.32.0, 13 Nov 2026 [35] | MIT (POM) [35] | **Measured**: AAR 59,335,382 bytes; arm64 `libonnxruntime.so` 36,307,784 bytes; 16 KB LOAD alignment present |
| androidx.sqlite-bundled | 2.7.1, 9 Sep 2026 [29] | Apache-2.0 wrapper (POM) [33]; SQLite itself public domain (general knowledge) | **Measured**: AAR 2,551,019 bytes; arm64 `libsqliteJni.so` 1,281,456 bytes; contains FTS5; LOAD alignment 0x4000 |
| requery/sqlite-android | 3.50.4 [34] | Apache-2.0 [34] | Vendor-stated 1.7 MB arm64. Legacy SupportSQLite API, which Room 3 dropped [28]; not needed |

---

## 3. Details and evidence

### 3.1 Platform choice

**Why native.** Three reasons, in order of weight.
1. Every piece Homie needs sits on Android APIs: `SpeechRecognizer` [22], camera and photo picker, WorkManager, `PackageInstaller` [21], `AlarmManager` [20], notifications. In Flutter or React Native each is a plugin written by someone else, with its own Android-version lag.
2. On-device AI needs native libraries anyway. In native Kotlin that is one layer (JNI). In Flutter or React Native it is two layers (bridge plus JNI).
3. One developer working with Claude Code: Kotlin, Gradle and Android docs are the best-covered target. One caveat: AGP is at 9.x and Room at 3.x, with breaking changes from the 2.x versions most training data covers (Room 3: new package `androidx.room3`, KSP only, coroutine-only, no SupportSQLite [28]). Pin the versions and tell Claude Code to read the current release notes.

**Why not Flutter.** It is a fine toolkit, but Homie is Android-only and phone-only, so cross-platform buys nothing. The engine adds size, and the Dart-to-C++ FFI path has to be built or trusted from third-party packages (not verified). Its one real advantage is headless widget tests on Linux. Revisit only if iPhones ever matter.

**Why not React Native.** `llama.rn` and `whisper.rn` are MIT and ready-made [46], which is attractive, but the maintainer cadence (0.86 in June, 0.88 in October [50]) means regular upgrades, and `llama.rn` v0.10+ needs the New Architecture [46]. Maintainability for one developer is worse than native.

**KMP.** No gain for Android-only. The prudent step is to put business logic (placement tree, search normalisation, history) in a pure-Kotlin Gradle module with JVM tests.

**Suggested shape (recommendation, not researched):** `:app` (Compose UI), `:core` (pure Kotlin: tree rules, query normalisation, Hinglish transliteration), `:data` (Room 3), `:ai` (interfaces plus JNI engines plus fakes).

### 3.2 Building release APKs on Linux with command-line tools only

Facts from official pages:
- Command-line tools download: `commandlinetools-linux-15859902_latest.zip`, 181.8 MB, SHA-256 `4e4c464f145a7512b57d088ac6c278c03c9eea610886b35a5e0804e74eedf583` [26]. Use the bundled `sdkmanager` for other packages.
- SDK licence (dated 28 Apr 2026): use only to develop for compatible Android implementations; no redistribution or modification of the SDK [26]. So CI must download it, never commit it.
- AGP 9.5 (stable fix release 9.5.1): minimum and default Gradle 9.6.0, SDK Build-Tools 36.0.0, JDK 17 (minimum and default), default NDK 28.2.13676358, max supported API 37 [25]. The page does not state a release date for 9.5.1.
- NDK r28 and higher compile 16 KB-aligned by default; AGP 8.5.1+ packs libraries uncompressed and zip-aligned [19]. With AGP 9.5 and NDK 28.2 this is automatic. Verify with `zipalign -c -P 16 -v 4 app.apk` and `llvm-objdump -p lib.so | grep LOAD` (alignment 2**14) [19].
- Signing from the command line is `apksigner` [40]; or put a signing config in Gradle that reads `keystore.properties`, which must never be committed [40].

Suggested laptop procedure (untested here; I did not install the SDK). Package names must be confirmed with `sdkmanager --list` because I did not verify the exact id for API 37 or the CMake version:
1. Unzip the tools into `$ANDROID_HOME/cmdline-tools/latest`.
2. `sdkmanager --licenses`, then install `platform-tools`, the API 37 platform, `build-tools;36.0.0`, `ndk;28.2.13676358` and a CMake package.
3. `./gradlew assembleRelease` from a Gradle 9.6 wrapper. JDK 21 is installed; AGP requires 17 or newer.

**Free CI.** Standard GitHub-hosted runners are free in public repositories, and the usage does not draw on any allowance [36]. The page states no cap. A private repository on the Free plan gets US$12 of compute per month, roughly 2,000 Linux minutes by my arithmetic at the stated US$0.006 per minute [36]. A Compose plus NDK build is not measured; budget 10-20 minutes per release (estimate).

Suggested workflow: trigger on tag `v*`; set up JDK 21; install SDK packages with the cached cmdline-tools; decode the keystore from a secret; build; `apksigner verify`; compute SHA-256; attach the APK, a `version.json` and the checksum to a GitHub Release. Pin third-party actions by commit hash (I did not check action versions).

**Keystore handling in an open-source repo.**
- Secrets are not passed to workflows triggered from forks, apart from `GITHUB_TOKEN` [39]. Do not use `pull_request_target` with a checkout of fork code (general security practice, not sourced here).
- A base64 secret is acceptable for small binaries but "is not a substitute for actual encryption"; the threshold for the larger-secret workaround is 48 KB [39]. A `.jks` is a few KB.
- Use a GitHub Environment named `release` with a required reviewer (the page does not describe this feature, so check the settings UI) and restrict release tags with a ruleset.
- The signing key must outlive the app: validity of 25 years or more, passwords strong and separate [40]. A different signing certificate means a different package name and a fresh install [40].
- Also keep the SHA-256 fingerprint of the certificate in the repo docs; Google's package registration needs it [5].
- Android 17 adds APK Signature Scheme v3.2 with a hybrid classical plus ML-DSA signature [16]. Optional; not needed for compatibility.

### 3.3 Distribution, in-app updater and Android developer verification

#### Status on 30 November 2026

| Date | Event | Source |
|---|---|---|
| Aug 2025 | Programme announced | [6] |
| Mar 2026 | Registration opened to all developers on Android Developer Console and Play Console | [6][2] |
| Aug 2026 | Developer APIs, limited distribution accounts and the user "advanced flow" launched | [1][8] |
| 30 Sep 2026 | Enforcement for installs from seven participating stores (Google Play, Honor, OPPO, Samsung Galaxy Store, Transsion Palm Store, vivo, Xiaomi GetApps) in Brazil, Indonesia, Singapore, Thailand, on certified devices running Android 8 (API 26) or higher | [1][4] |
| 19 Nov 2026 | Google: "global rollout will begin in January 2027" with the same seven distributors; protections "will continue to gradually expand to all countries to cover all installation sources on certified Android devices over several months" | [6] |

Important qualifications:
- **Direct sideloading is not covered yet.** Google's FAQ (updated 15 Jul 2026): if users sideload your app directly, "these new verification requirements won't apply to your app yet" [2].
- **India:** no India-specific date exists in any official source I read. India is inside "all countries" in 2027 [6]. Anything more precise (for example "India in January") would be a guess. My estimate: between January and mid-2027, with sideloaded installs last.
- **Scope is "certified Android devices"** (Play-certified phones). Verification checks do not run in comprehensively sanctioned countries [2].
- **ADB installs are exempt.** "As a developer, you are free to install apps without verification with ADB"; the 24-hour wait does not apply to ADB [2].
- **Updates:** "Unregistered apps can only be installed or updated when the advanced flow is enabled or by using ADB; if the advanced flow is disabled updates to unregistered apps will fail." [2] The source says nothing explicit about whether an already-installed unregistered app keeps running. Test or assume it does, but plan for updates to fail.
- Verification collects identity, not app content [2].

#### What it costs and who qualifies

| Account | Fee | ID | Limit | Fit |
|---|---|---|---|---|
| **Limited distribution** | Free [3] | No government ID [3] | Up to 50 authorised devices. Docs pages and the 19 Nov post say 50 (raised from 20) [3][6]; the 15 Jul guide table and the FAQ still say 20 [4][2]. Treat 20 as the safe floor; two phones fit either way | Hobbyists and "family and friends" [3]. Needs a Google Account with 2-Step Verification, a Google payments profile (legal name and address) and a contact e-mail [3] |
| **Full distribution** | US$25 [2]. Whether one-time or recurring is not stated in what I read. Google said it is "working to support multiple forms of payment" (Mar 2026) [2] | Government ID; organisations need a D-U-N-S number and a verified website [2][4] | Unlimited | Needed for public distribution to strangers |
| **Unregistered** | none | none | n/a | Users must use the advanced flow (below) or ADB |

How limited sharing works: a handshake using QR codes or links, with user consent on each device, and registration in the Android Developer Console [3]. A limited account can be upgraded to full, not the reverse [2]. Package-name registration needs the SHA-256 of the signing key [5]. If a package name is already claimed, a different name is recommended or an extra review is needed [2]; pick a distinctive id such as `io.github.sharmaji1907.homie`.

Advanced flow for unregistered apps (user side): enable Developer options, turn on "Allow apps from unverified developers", confirm you are not being coached, restart, wait a one-time 24 hours, authenticate with biometrics or PIN, then choose 7 days or indefinitely; each install still shows a warning [2][10]. Developer options can be switched off afterwards [2].

#### Effect on Homie

- **Two family phones, today:** nothing changes. An APK from GitHub installs as before, after the user allows "Install unknown apps" for the browser or for Homie.
- **Two family phones, from 2027:** if Homie is unregistered, installs and updates need ADB or the advanced flow. The mother cannot reasonably do a 24-hour developer-options procedure, and the updater would fail. **Therefore register now with a Limited Distribution account** and accept the invitation on each phone in person. Keep ADB over USB from the laptop as the emergency path.
- **Other people's phones, once public:** an unregistered public app forces every user through the advanced flow. Registering under a Full account removes that. Registries that publish apps can register keys for you through the Android Developer Console API, but you still need a verified account to link the app [5].
- **Open-source registry guide:** if a repository re-signs your APK (F-Droid style), you must register that repository key too [5].
- **Privacy note:** registration ties the developer's legal name to the package. It does not send app content or user data [2].

Platform hooks for the installer side exist in API 36.1: `PackageInstaller.getDeveloperVerificationServiceProvider()` and `SessionParams.setExtensionParams()` [21]. I did not find a documented use for ordinary apps.

#### In-app updater (PackageInstaller)

- `REQUEST_INSTALL_PACKAGES` lets the app install packages; the user must enable "Install unknown apps" for it once (general Android behaviour; the permission page I fetched was truncated) [21].
- A silent self-update is allowed when all of these hold [21]: `setRequireUserAction(USER_ACTION_NOT_REQUIRED)`; the app targets a recent enough API (for the installed app, API 34 or higher on Android 16, API 35 or higher on Android 17 per the table); the installer is the app updating itself; and the manifest declares `UPDATE_PACKAGES_WITHOUT_USER_ACTION`. The docs also say "Session owners should always be prepared to handle `STATUS_PENDING_USER_ACTION`" [21]. Target SDK 36 or 37 meets the conditions.
- Android replaces the app only if the new APK is signed with the same certificate [40]. Also verify a published SHA-256 before committing the session (defence in depth).
- **Check cheaply and privately:** unauthenticated GitHub REST calls are limited to 60 per hour per IP [38]; two phones on a home network are far below that. Alternatively fetch a small static `version.json` from the release's asset URL (`.../releases/latest/download/version.json`), which avoids the REST API (inference, untested). Each GitHub release asset must be under 2 GiB, a release may hold 1,000 assets, and there is no stated total or bandwidth cap [37]. That also makes GitHub Releases a free host for model files.
- **Privacy:** an update check reveals the phone's IP address and app version to GitHub. Per the project rules it must be off by default, clearly labelled, and send nothing else. Use WorkManager with an unmetered-network constraint and a daily interval; inexact timing is fine (section 3.5).

#### Obtainium, F-Droid, IzzyOnDroid

| | Licence and status | Notes for Homie |
|---|---|---|
| **Obtainium** | GPL-3.0 [41]. Available from GitHub Releases, IzzyOnDroid and F-Droid [41] | Installs and updates apps straight from their GitHub release pages [41]. Fine to recommend as an optional separate app; never bundle. It does not remove the verification requirement: your package must still be registered. For the mother, a built-in updater is simpler than a second app |
| **F-Droid** | Builds from source on its own servers with a 100 percent FLOSS toolchain; proprietary tracking or ad libraries and Google Play services are rejected; non-free dependencies may be allowed with "anti-feature" labels [42]. F-Droid publicly opposes developer verification [12] | Homie's own code qualifies if it avoids ML Kit and Play services. Not needed for the family build. F-Droid re-signs unless builds are reproducible, which complicates key registration [5]. Revisit at v1.0 |
| **IzzyOnDroid** | Accepts developer-signed APKs hosted on GitHub or Codeberg releases; release-key signed, not debuggable; roughly 30 MB per app as a rule of thumb [43] | A low-effort public channel that keeps your own signature. One article says it faces the same verification issue as F-Droid; I could not confirm how it will handle it [43] |

### 3.4 Local database

**SQLite versions on Android.** The platform table: API 37 = 3.50; API 36.1 = 3.50; API 35 = 3.44; API 34 = 3.42 then 3.39; API 33 = 3.32; releases not listed (such as API 36) use the next-lower listed version, so API 36 = 3.44 [31]. Manufacturers may differ [31]. Both family phones on Android 17 should have 3.50.

**FTS on the platform build.** AOSP `external/sqlite` `dist/Android.bp` (main branch, fetched today) sets `-DSQLITE_ENABLE_FTS3`, `-DSQLITE_ENABLE_FTS3_BACKWARDS` and `-DSQLITE_ENABLE_FTS4`, plus `-DSQLITE_ENABLE_ICU` on device targets, and `-DSQLITE_OMIT_LOAD_EXTENSION`. There is **no `SQLITE_ENABLE_FTS5`** [32]. Developers on the platform build report "no such module: fts5" (search summary, not a primary source). The Android 17 release branch was not checked separately; test with `CREATE VIRTUAL TABLE ... USING fts5` on the phones.

**Room and FTS5.** Room 3.0.0 (1 Jul 2026) added `@Fts5`; its documentation warns "The availability of FTS5 is based on the driver used... for Android specifically the `BundledSQLiteDriver` supports FTS5" [28][30]. Built-in FTS5 tokenizers in Room: unicode61 (default), porter, ascii, trigram [30].

**Bundled SQLite: measured.** I downloaded `androidx.sqlite:sqlite-bundled-android:2.7.1` from `dl.google.com/android/maven2`:
- AAR: 2,551,019 bytes (four ABIs).
- arm64-v8a `libsqliteJni.so`: 1,281,456 bytes; armeabi-v7a 1,254,892; x86 1,140,764.
- Strings show `fts5`, `fts5vocab`, `unicode61`, `trigram`, `porter`.
- ELF LOAD alignment 0x4000 on all four (16 KB-ready).
- Embedded SQLite source id dated 2025-06-06, consistent with SQLite 3.50.1 (my inference from the date).
- POM licence: Apache-2.0 (wrapper) [33].
- Lower-level facts: 2.6.2 (Nov 2025) added `@FastNative` JNI speed-ups; 2.6.0 raised minSdk to 23 and added `addExtension` for loadable extensions [29]. It runs on Linux JVM as well, so database tests can use the same SQLite on the laptop [29].
- Shipping arm64 only costs about 1.3 MB.

**Alternatives.** (a) Platform SQLite with FTS4: works today, no extra size, but needs a tokenizer story for Hindi. The ICU flag suggests the `icu` FTS tokenizer may exist on device; **not verified**, test on the phones. (b) requery/sqlite-android 3.50.4, Apache-2.0, vendor-stated 1.7 MB arm64 [34]: a pre-Room-3 solution; unnecessary now. (c) SQLCipher: not researched; only needed for at-rest encryption, which Android file-based encryption already provides.

**Devanagari tokenisation: measured by me.** Method: Python 3 `sqlite3` on the laptop, SQLite **3.45.1** (compile options include FTS3, FTS4, FTS5). Android's tokenizer code is upstream SQLite's, so behaviour should match, but I did not run it on a phone. Test script and results below.

| Tokenizer | Result |
|---|---|
| FTS5 `unicode61` | Splits Hindi at combining vowel signs and signs: indexing "चाबी कहाँ पासपोर्ट" produced tokens `कह, च, ट, प, ब, र, सप`. Queries still match because the query is cut the same way, but it **over-matches**: query "चाबी" also returned "चूबे" (a different word). It happens to treat "कहां" and "कहाँ" as the same, which is useful |
| FTS5 `unicode61 tokenchars '<all matras>'` | Keeps words whole; "चाबी" returned only "चाबी". But "कहां" no longer matches "कहाँ", and "दराज" no longer matches "दराज़" (nukta), so you must normalise those yourself |
| FTS5 `trigram` | Works for 3+ code points, substring match; "कहां" did not match "कहाँ"; queries shorter than 3 characters do not work |
| FTS5 `ascii` | Treats non-ASCII as token characters; whole words kept, exact variant needed |
| FTS4 `simple` and `unicode61` | Both matched whole words in my small test; the FTS3/4 `simple` tokenizer treats code points of 128 and above as token characters (SQLite docs, general knowledge) |

NFC and NFD are identical for the sample word, so Unicode normalisation was not the issue.

Recommendation (inference): store a normalised search key per item and place: NFC, lower-case, strip anusvara/chandrabindu differences, drop nukta, and add a **romanised key** (Hinglish: "chaabi", "chabi", "चाबी" must all find the same row). A transliteration step matters more than the FTS choice. For a few thousand rows a `LIKE` on the key column is probably enough (estimate); add FTS5 with `unicode61 tokenchars` over the normalised key if profiling shows a need.

### 3.5 Android 16 and 17 behaviour that matters

Android 17 (API 37) reached Pixel phones on 16 Jun 2026 [52]; other makers follow their own schedule. SDK table: API 37 and 36.1 use SQLite 3.50 [31].

| Change | Applies to | Impact on Homie | Source |
|---|---|---|---|
| **App memory limits** (cgroup v2, based on total RAM) | All apps on Android 17 | **High for on-device AI.** 6 GB tier (MemTotal 4800-6799 MiB): visible max 4096 MiB (high 3686), not visible max 2048 MiB (high 1843). 8 GB tier (6800-9215): 5120 / 3072. 4 GB tier: 2048 / 1024. Devices above or below the tiers have no default platform limit. `memory.high` is 90 percent of max. A kill shows as `REASON_OTHER` with "MemoryLimiter:AnonSwap". Test with `am memory-limiter status`, `... manual <pid> <MB>`, `... ignore`. A 6 GB phone often reports MemTotal around 5.5 GB, so it falls in the 6 GB tier (estimate). Whether memory-mapped, file-backed model weights count towards the hard limit is **not stated**; the kill reason suggests anonymous memory plus swap. Verify with a real model | [17][13] |
| App memory budgets (soft limits) | Android 17 QPR2 (API 37.2) | Optional tool to trim resident memory | [18] |
| **Edge-to-edge enforced, no opt-out** | Targeting API 36+ | Use Compose `Scaffold` and insets everywhere | [15] |
| Predictive back on by default | Targeting API 36+ | Use `BackHandler` and Navigation back APIs | [15] |
| Orientation and resizability restrictions ignored on screens at least 600 dp wide | API 36+; no opt-out at API 37 | Phones are unaffected; handle rotation state loss | [15][14] |
| **Local network permission** `ACCESS_LOCAL_NETWORK` mandatory | Targeting API 37 | Not relevant to a phone-only app, which uses no LAN | [14] |
| `usesCleartextTraffic` deprecation plan; certificate transparency on by default | API 37 | Use HTTPS only (GitHub); no cleartext needed | [13][14] |
| **Safer native DCL** | Targeting API 37 | `System.load()` of downloaded `.so` files must be read-only or `UnsatisfiedLinkError`. Ship native libraries inside the APK and download only data (models), not code | [14] |
| Static final fields unmodifiable, including via JNI `SetStatic*Field` | Targeting API 37 | JNI wrappers must not write static final fields | [14] |
| Background audio hardening | All apps, stricter at API 37 | Playback of spoken answers needs a valid foreground state; keep speech in the foreground | [13][14] |
| NPU access needs `FEATURE_NEURAL_PROCESSING_UNIT` declared | Targeting API 37 (from beta notes) | Only if using NPU delegates; not re-checked in the stable docs | [16] |
| Implicit URI grants for `ACTION_IMAGE_CAPTURE` and `ACTION_SEND` restricted | Starting Android 18 | Pass explicit `FLAG_GRANT_READ/WRITE_URI_PERMISSION` when launching the camera intent now | [13] |
| Photo picker | Android 17 adds grid customisation; Android 16: app-owned photos preselected under limited access | The system photo picker needs no storage permission; use it | [16][15] |
| **16 KB page size** | Android 15+ devices, 16 KB devices ship with 15+ | Every `.so` must be 16 KB aligned. Google Play blocks non-compliant updates from 1 Feb 2027, which does not apply to sideloading but 16 KB phones will run non-aligned libraries only in a back-compat mode with a warning. NDK r28+ aligns by default [19]. Bundled SQLite (measured) and ONNX Runtime 1.32.0 (measured) are aligned | [19] |
| **Exact alarms** | Apps targeting 13+ | `SCHEDULE_EXACT_ALARM` is not pre-granted on fresh installs; `USE_EXACT_ALARM` is auto-granted but limited to alarm-clock and calendar-style apps. Homie's reminders ("still here?", "expiring") are not time-critical: use WorkManager periodic work or an inexact alarm (`setAndAllowWhileIdle`, delivered within about an hour on Android 12+). Do not request exact alarms | [20] |
| `PackageInstaller` silent update conditions | Android 12+, tightening by target SDK | See section 3.3 | [21] |
| Sideloading | Android 17 phones | Verifier service delivered through Play services from Android 8 up; advanced flow in Developer options | [2][10] |

Not researched in this pass: JobScheduler quota changes in Android 16, microphone foreground-service rules for recording, `POST_NOTIFICATIONS` details. The earlier note mentions the Android 13 notification permission only in passing [53].

### 3.6 Voice, camera and notifications on each platform

- **`SpeechRecognizer`.** `createOnDeviceSpeechRecognizer` exists from API 31 and returns an on-device recogniser only if `isOnDeviceRecognitionAvailable()` is true; `checkRecognitionSupport` and `triggerModelDownload` exist from API 33, and the download "might trigger user interaction to approve" [22]. The class documentation warns that the implementation "is likely to stream audio to remote servers" [22]. For Homie, treat the default recogniser as **sends audio to Google** and only the explicit on-device path, with a downloaded language pack, as local. Whether a Hindi (hi-IN) pack is available offline on the two phones is a phone test.
- **ML Kit GenAI Speech Recognition.** Lists hi-IN in both modes, marked beta; Basic mode uses a traditional on-device model, Advanced uses Gemini Nano and is limited to certain chipsets such as Pixel 10 and 11 and selected Snapdragon, Dimensity and Exynos parts; it relies on the AICore app and needs a network for model download [23]. ML Kit's terms say input data is processed on the device and not sent to Google, but the APIs contact Google for updates and send performance and usage metrics, and models count as "related software" you may not extract [24]. It is proprietary, not shippable under the project's licence rule, and conflicts with "nothing leaves the phone" unless the metrics call is accepted. Use only as an optional, labelled extra, never the default.
- **Bundled engines (recommended default).** whisper.cpp (MIT) or sherpa-onnx (Apache-2.0) with model files downloaded once; fully offline. Model choice and Hindi accuracy belong to the speech research notes.
- **Camera.** The `TakePicture` contract or CameraX; photo picker for existing images. Passing explicit URI grant flags is required from Android 18 [13].
- **Local notifications.** Native: WorkManager or inexact alarms plus `NotificationManager`. PWA: the Notification Triggers API development has ended, so there is no scheduled local notification in a plain PWA [53].
- **PWA specifics (from the earlier note [53]).** Chrome on Android makes a WebAPK by asking a Google minting server, a cloud call at install time; a PWA gets no scheduled local notification; Web Push needs a vendor push service. Web Speech `processLocally` exists in the spec and MDN, but I found nothing confirming Android Chrome support or a Hindi pack [47]. A PWA also would not need developer verification registration if installed through Chrome (**unverified inference**, not found in any source).

### 3.7 Testability without a phone

| Layer | How | Notes |
|---|---|---|
| Domain, search normalisation, tree rules | Pure-Kotlin JVM tests | Fastest; where most logic should live |
| Room database and FTS5 | Room 3 with `BundledSQLiteDriver` on the laptop JVM (the 2.5.0 alpha notes list Linux JVM and Linux arm64 targets; I did not run it) [29] | Uses the same SQLite build as the phone |
| Android framework code | Robolectric on the JVM | The README claim of support up to API 37 comes from an undated mirror; check the official release notes before relying on it [54] |
| Compose UI | Compose tests under Robolectric, or an emulator | Not verified here |
| Emulator on Linux | Needs KVM; Android 17 and 16 KB emulator images exist [19][16] | I did not install the SDK or test KVM. Gradle Managed Devices not researched |
| Native AI code | llama.cpp and whisper.cpp run natively on the laptop for model checks. JNI glue is only tested on a device or an x86_64 emulator | Put engines behind a Kotlin interface; use a fake in all tests |
| Memory behaviour | Only on a real 6 GB phone, or emulator with the memory limiter commands [13] | |

### 3.8 Size and storage budget (2 GB per phone)

Measured: bundled SQLite 1.28 MB (arm64); ONNX Runtime Android full build 36.3 MB arm64 `.so` (a reduced-operator build would be smaller; not measured); sherpa-onnx brings its own runtime (size not measured). Estimates: Compose app 4-8 MB; whisper.cpp JNI 1-3 MB; llama.cpp JNI 3-8 MB; a release APK with arm64 only and one AI runtime is likely 20-60 MB. Models, photos and database are the real budget; photos are the largest unbounded item, so downscale on import (for example 1600 px, JPEG about 200-400 KB, estimate) and show storage use in settings. Android stores private data in app-private storage that counts as the app's own.

---

## 4. Traps

**Licence**
- Obtainium is GPL-3.0 [41]. Do not ship or link it; recommending it to users is fine.
- ML Kit, the Google speech service and Gemini Nano are proprietary and not shippable code [24]. Keep them behind an optional, clearly labelled toggle.
- LiteRT and LiteRT-LM code is Apache-2.0 [45], but the model weights typically used with them carry their own terms. Check each model separately (the model notes cover this). I did not verify Gemma's terms in this pass.
- The Android SDK licence forbids redistributing the SDK [26]; CI must download it.
- ONNX Runtime and bundled SQLite are permissive (MIT, Apache-2.0 wrapper, public-domain SQLite) [35][33].
- Check each native library with the full list of what it statically links; sherpa-onnx and llama.cpp prebuilts include third-party code I did not audit.

**Privacy**
- `SpeechRecognizer` default may stream audio to remote servers [22]. ML Kit sends usage metrics even for on-device APIs [24].
- The update check reveals IP address and version to GitHub [38]; keep it opt-in.
- Chrome WebAPK creation is a cloud call [53].
- Developer registration links the developer's legal identity to the package [3]; no user data is involved [2].
- Do not log item names, place names or transcripts at default log level (project rule).

**Android 17 restrictions**
- Memory limiter (section 3.5): background inference can hit 2 GiB on 6 GB phones.
- Native code loaded from downloaded files must be read-only [14]; ship libraries in the APK.
- 16 KB alignment for every native library [19].
- Exact alarms are unavailable by default [20].

**Size**
- Full ONNX Runtime is 36 MB per ABI [35]; do not ship multiple ABIs or multiple runtimes without need. Pick one speech runtime and one LLM runtime.
- `extractNativeLibs` and compressed libraries inflate installed size; AGP 8.5.1+ avoids this [19].

**Developer verification**
- Register before January 2027; the console is open now [6].
- The device limit is quoted as 20 or 50 in different places [2][3][4][6]; rely on 20.
- Package name and key fingerprint are permanent: create the final keystore first, back it up twice, never change it.
- Lost key means no registration of new keys and no updates [2][40].
- ADB is exempt but is not an updater; keep a laptop with ADB for emergencies.
- Do not rely on the F-Droid or IzzyOnDroid statements about verification; I could not confirm how either will handle it [12][43].
- Third-party summaries disagree on what the 30 Sep 2026 phase blocked; Google's own FAQ says direct sideloading is not yet covered [2].

**Build**
- AGP 9.x, Gradle 9.6 and Room 3 change APIs; verify any Claude Code suggestion against current release notes [25][28].
- Do not commit `keystore.properties` or the keystore [40].

---

## 5. Open questions that only testing on the two phones can answer

1. Does the platform SQLite on each phone accept `CREATE VIRTUAL TABLE ... USING fts5`? Does FTS4 `tokenize=icu` exist and split Hindi correctly? (Section 3.4.)
2. Does FTS5 `unicode61` on the phone behave like the laptop's 3.45.1 for Devanagari?
3. What are the real `am memory-limiter status` values on each phone, and what is MemTotal? Which tier applies?
4. Does a memory-mapped 0.5-1.5 GB model count towards the hard memory limit? What is the largest model that runs stably in the foreground with the camera and UI active?
5. Is on-device `SpeechRecognizer` available (`isOnDeviceRecognitionAvailable`), is a Hindi pack installable offline, and what is its quality on Hinglish? Does it work with Wi-Fi off?
6. Do the phones use 4 KB or 16 KB pages (`adb shell getconf PAGE_SIZE`)? Do native libraries load without the back-compat warning?
7. Do the phones' makers kill background work aggressively (battery optimisation) so that WorkManager reminders and update checks never run? (The earlier note flagged this as unresearched [53].)
8. Does a silent self-update (`USER_ACTION_NOT_REQUIRED`) actually skip the prompt on both phones? Which Android and security-patch level do they run?
9. Does the Limited Distribution handshake work in India (payments profile, 2-Step Verification, QR invitation) and on the mother's phone? Is "Install unknown apps" allowed by any parental or managed-device policy?
10. Once January 2027 arrives, does an installed but unregistered build still run, and do updates fail as documented? (Register first so this never matters.)
11. Realistic release APK size with arm64 only and the chosen runtime (measure with APK Analyzer or `apkanalyzer`).
12. Battery and heat during a 20-second speech or LLM run on a mid-range chip.
13. Does camera capture via `TakePicture` with explicit grant flags behave the same on both phones' cameras and gallery apps?

---

## 6. Sources

1. https://developer.android.com/developer-verification - Official overview: effective 30 Sep 2026, account paths, timeline table, limited distribution news.
2. https://developer.android.com/developer-verification/guides/faq.md.txt - Official FAQ: US$25 fee, Android 8+, ADB exemption, advanced flow steps, updates of unregistered apps, direct sideloading not yet covered, limited account details.
3. https://developer.android.com/developer-verification/guides/limited-distribution - Free limited distribution account: up to 50 devices, no government ID, requirements, QR/link handshake.
4. https://developer.android.com/developer-verification/guides.md.txt - Official guide: participating stores, four countries, comparison table (20 devices), key concepts, milestones.
5. https://developer.android.com/developer-verification/guides/open-source-app-registration.md.txt - Registering apps on open-source registries; key registration; repository re-signing.
6. https://developer.android.com/blog/posts/android-developer-verification-2027 - Google post of 19 Nov 2026: global rollout from January 2027, all installation sources over several months, limit raised from 20 to 50.
7. https://android-developers.googleblog.com/2026/06/android-developer-verification.html - June 2026 post: stores, countries, APIs, limited accounts.
8. https://9to5google.com/2026/08/18/google-gradually-rolling-out-androids-advanced-sideloading-ahead-of-developer-verification/ - Advanced flow rollout details (24-hour wait, seven days or indefinite, ADB unaffected).
9. https://www.androidauthority.com/android-developer-verification-rollout-sideloading-flow-3653395/ - Rollout timeline summary; India not mentioned.
10. https://support.google.com/android/answer/17588095 - Google Android help: steps to allow apps from unverified developers.
11. https://developer.android.com/developer-verification/guides/developer-console-api.md.txt - Android Developer Console API for registering packages (linked from [6], not read in full).
12. https://f-droid.org/en/2026/02/24/open-letter-opposing-developer-verification.html - F-Droid open letter opposing developer verification (seen via search result).
13. https://developer.android.com/about/versions/17/behavior-changes-all - Android 17 behaviour changes for all apps: memory limits, URI grants, audio hardening, cleartext.
14. https://developer.android.com/about/versions/17/behavior-changes-17 - Android 17 changes for apps targeting API 37: local network permission, safer native DCL, static final fields, CT.
15. https://developer.android.com/about/versions/16/behavior-changes-16 - Android 16 changes: edge-to-edge opt-out removed, predictive back, large-screen rules, app-owned photos.
16. https://developer.android.com/about/versions/17/release-notes - Android 17 release notes: betas, photo picker customisation, NPU feature, v3.2 signing.
17. https://source.android.com/docs/core/perf/memory-limiter - AOSP Memory Limiter: cgroup design, tier table of visible and non-visible limits.
18. https://developer.android.com/topic/performance/memory/app-memory-budgets.md.txt - App memory budgets (soft limits), Android 17 QPR2.
19. https://developer.android.com/guide/practices/page-sizes - 16 KB page size: alignment, NDK r28 default, checking tools, Play deadline 1 Feb 2027, back-compat mode.
20. https://developer.android.com/develop/background-work/services/alarms/schedule - Alarms: inexact vs exact, SCHEDULE_EXACT_ALARM vs USE_EXACT_ALARM, Doze.
21. https://developer.android.com/reference/android/content/pm/PackageInstaller.SessionParams - PackageInstaller: conditions for no-user-action updates, update ownership, verifier extension params.
22. https://developer.android.com/reference/android/speech/SpeechRecognizer - SpeechRecognizer API: on-device factory (API 31), model download (API 33/34), remote-streaming warning.
23. https://developers.google.com/ml-kit/genai/speech-recognition/android - ML Kit GenAI Speech Recognition: hi-IN beta, Basic vs Advanced, device list, AICore.
24. https://developers.google.com/ml-kit/terms - ML Kit terms: on-device processing, metrics sent to Google, models as related software.
25. https://developer.android.com/build/releases/gradle-plugin - AGP 9.5 compatibility: Gradle 9.6.0, Build-Tools 36.0.0, JDK 17, NDK 28.2, API 37 max.
26. https://developer.android.com/studio#command-line-tools-only - Command-line tools build 15859902 download (size, SHA-256) and SDK licence of 28 Apr 2026.
27. https://developer.android.com/jetpack/androidx/releases/compose - Compose 1.13.0 and Material 3 1.5.0 stable, dated 18 Nov 2026.
28. https://developer.android.com/jetpack/androidx/releases/room3 - Room 3.0.3 (9 Sep 2026): KMP, KSP-only, coroutine APIs, FTS5 via @Fts5.
29. https://developer.android.com/jetpack/androidx/releases/sqlite - androidx.sqlite 2.7.1 (9 Sep 2026), bundled driver history, Linux JVM support, minSdk 23.
30. https://developer.android.com/reference/androidx/room3/Fts5 - Room 3 @Fts5: requires BundledSQLiteDriver on Android; tokenizers.
31. https://developer.android.com/reference/android/database/sqlite/package-summary - Table of platform SQLite versions per API level (API 37 = 3.50).
32. https://android.googlesource.com/platform/external/sqlite/+/refs/heads/main/dist/Android.bp - AOSP SQLite build flags (FTS3/FTS4 and ICU enabled; no FTS5); fetched as text from the main branch.
33. https://dl.google.com/android/maven2/androidx/sqlite/sqlite-bundled-android/2.7.1/sqlite-bundled-android-2.7.1.aar - Artifact I downloaded and inspected (size, FTS5 strings, ELF alignment); POM next to it lists Apache-2.0.
34. https://github.com/requery/sqlite-android - Alternative bundled SQLite: Apache-2.0, 3.50.4, vendor-stated per-ABI sizes, FTS5.
35. https://repo1.maven.org/maven2/com/microsoft/onnxruntime/onnxruntime-android/1.32.0/onnxruntime-android-1.32.0.aar - ONNX Runtime Android 1.32.0 AAR I downloaded and measured; POM says MIT.
36. https://docs.github.com/en/billing/concepts/product-billing/github-actions - Standard runners free in public repositories; private Free plan US$12 compute.
37. https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases - Release limits: 1,000 assets, under 2 GiB each, no total or bandwidth cap.
38. https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api - Unauthenticated REST limit: 60 requests per hour per IP.
39. https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions - Secrets not passed to fork workflows; base64 for small binaries; 48 KB note.
40. https://developer.android.com/studio/publish/app-signing - App signing guidance: key loss, 25-year validity, keystore.properties, certificate must match for updates.
41. https://github.com/ImranR98/Obtainium - Obtainium: GPL-3.0, installs and updates from release pages, on GitHub, IzzyOnDroid and F-Droid.
42. https://www.f-droid.org/en/docs/Inclusion_Policy/ - F-Droid inclusion policy: FLOSS toolchain, proprietary libraries, anti-features (seen via search result).
43. https://izzyondroid.org/docs/general/AppInclusionPolicy/ - IzzyOnDroid inclusion policy: developer-signed APKs from GitHub or Codeberg (seen via search result).
44. https://github.com/ggml-org/llama.cpp/releases - llama.cpp releases (b12858, 30 Nov 2026) with Android arm64 assets.
45. https://api.github.com/repos/ggml-org/whisper.cpp/releases/latest - GitHub API queries run today for whisper.cpp v1.9.6, sherpa-onnx v2.0.3, LiteRT-LM v0.20.0, LiteRT v2.4.1, llama.cpp (MIT), with licence identifiers; same endpoint pattern for the other repositories.
46. https://www.npmjs.com/package/llama.rn - llama.rn (MIT; v0.10+ needs the New Architecture); whisper.rn README at https://unpkg.com/whisper.rn@0.6.0/README.md (MIT).
47. https://developer.mozilla.org/docs/Web/API/SpeechRecognition/processLocally - Web Speech `processLocally`; language packs; Android and Hindi support unconfirmed.
48. https://docs.flutter.dev/perf/app-size - Flutter app size measuring guide; no official hello-world number found.
49. https://kotlinlang.org/docs/whatsnew-eap.html - Kotlin 2.5.0-RC (11 Nov 2026); 2.4.20 stable noted as September 2026 (via search result; the main releases page is outdated).
50. https://reactnative.dev/blog/2026/10/19/react-native-0.88 - React Native 0.88 announcement.
51. https://docs.flutter.dev/release/whats-new.md - Flutter release entries (3.44 and a 3.47 listing; not verified).
52. https://9to5google.com/2026/06/16/google-android-17-pixel-launch/ - Android 17 stable reached Pixel phones on 16 Jun 2026.
53. research_notes/Homie free tools and Claude skills/pwa_https_deployment.md - Earlier PWA research: Notification Triggers ended, WebAPK minting is a cloud call, local push options.
54. https://github.com/robolectric/robolectric/releases - Robolectric releases page (a mirror README claims API 37 support; no 2026 release notes confirmed).
55. https://slack-chats.kotlinlang.org/t/468690/hey-i-was-wondering-why-is-a-basic-empty-project-for-jetpack - Anecdotal Compose minimal-app sizes (1.9 MB with R8; 504 KB without material).
