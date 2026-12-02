# Development guide

How to build, test and release Homie, the Android app. Evidence for the tool and version choices is in [reports/Homie phone-only.md](../reports/Homie%20phone-only.md), section 2, and in `research_notes/Homie phone-only/app_platform_build_updates.md`.

> **The Gradle project does not exist yet.** It is created in week 0 (the test spike; see [ROADMAP.md](ROADMAP.md)). Until then the `./gradlew` and `adb install` commands below do not work. This page says what will work, so that the setup steps can be done first. Sections 1, 2, 5 and 6 can be done today. The frozen Python prototype (section 10) runs today.

The laptop is used only to build. Nothing runs as a server. The app runs on the phone.

## 1. What you need

| Tool | Version | Why |
|---|---|---|
| JDK | 17 or newer (21 is installed on the laptop) | The Android Gradle Plugin (AGP) 9.5.1 needs JDK 17 as a minimum |
| Android command-line tools | the current download | Gives `sdkmanager`, which installs everything else |
| `adb` | from the `platform-tools` package | Install the app on a phone, read logs |
| git | any recent | Source control |
| Android Studio | not installed | About 3 GB more. The build never needs it |

Gradle itself is not installed by hand. The project carries a Gradle wrapper (`./gradlew`), and AGP 9.5.1 needs Gradle 9.6.0.

Node 20 is also installed on the laptop but is not needed to build the app.

## 2. Install the Android SDK on Linux without Android Studio

The SDK licence says it must not be redistributed, so it is never committed to the repository. CI downloads it each time, and you download it once.

1. Download the Linux command-line tools zip from <https://developer.android.com/studio#command-line-tools-only>. On 30 Nov 2026 the file was `commandlinetools-linux-15859902_latest.zip`, 181.8 MB, SHA-256 `4e4c464f145a7512b57d088ac6c278c03c9eea610886b35a5e0804e74eedf583`. Check the hash with `sha256sum`. A newer file will have a different name and hash; use the one on the page.
2. Unzip it so that `sdkmanager` ends up at `$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager`. The zip contains a folder called `cmdline-tools`; move its contents into a folder called `latest`, because `sdkmanager` refuses to run from any other place.

   ```bash
   export ANDROID_HOME="$HOME/Android/Sdk"
   mkdir -p "$ANDROID_HOME/cmdline-tools"
   unzip commandlinetools-linux-*_latest.zip -d "$ANDROID_HOME/cmdline-tools"
   mv "$ANDROID_HOME/cmdline-tools/cmdline-tools" "$ANDROID_HOME/cmdline-tools/latest"
   ```

3. Put the tools on your PATH, for example in `~/.zshrc`:

   ```bash
   export ANDROID_HOME="$HOME/Android/Sdk"
   export PATH="$PATH:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools"
   ```

4. Accept the licences, then list what exists:

   ```bash
   sdkmanager --licenses
   sdkmanager --list
   ```

5. Install the packages. **Check every package name with `sdkmanager --list` first.** The command below is the one used in week 0 (2026-12-02).

   | Package | Name to try | Note |
   |---|---|---|
   | Platform tools (`adb`) | `platform-tools` | |
   | Platform to compile against | `platforms;android-37.1` | Compose 1.13 needs compileSdk 37.1. The id has a minor number; `android-37` does not exist |
   | Build-Tools | `build-tools;37.0.0` | AGP 9.5.3 accepts 36.0.0 or newer. Gives `apksigner` and `zipalign` |
   | NDK, needed from the `:voice` and `:ai` modules | `ndk;28.2.13676358` | The default NDK for AGP 9.5. NDK r28 and later produce 16 KB aligned libraries by default |
   | CMake | `cmake;<version>` | check with `sdkmanager --list`; the version was not verified |

   ```bash
   sdkmanager "platform-tools" "platforms;android-37.1" "build-tools;37.0.0"
   ```

6. Tell Gradle where the SDK is. Gradle reads `ANDROID_HOME`, or a `local.properties` file in the repository root containing `sdk.dir=/home/<you>/Android/Sdk`. `local.properties` is git-ignored. Never commit it.

7. Do not install the emulator, system images, Android Studio or older platforms. targetSdk 36 does not need `platforms;android-36`; only the compile platform is used.

### Laptop disk budget

The laptop has little free disk, so Homie is built here and tested on the owner's phone over USB. Measured on 2026-12-02, with estimates for what is still to come:

| Item | Size | Note |
|---|---|---|
| Android SDK: cmdline-tools, platform 37.1, build-tools, platform-tools | 0.66 GB | Measured |
| Gradle cache (`~/.gradle`) | 1.3 GB, expected 2 to 3 GB | Cleaned after 14 days unused by `~/.gradle/init.d/homie-cache-cleanup.gradle.kts` |
| Repository with build output | about 0.2 GB | `./gradlew clean` frees the build folders |
| NDK and CMake, when `:voice` native code starts | about 2.5 GB (estimate) | Install exactly one NDK version |
| Speech and AI models under test | 0.5 to 2 GB (estimate) | Keep one model on the laptop at a time; push it to the phone with `adb push` and delete the laptop copy after the test |
| **Total** | **about 5 to 8 GB** | |

Before any large download, check `df -h ~` and keep at least 3 GB free.

Claude Code note: these AGP, Compose and Room versions are newer than most training data. Before writing or changing a build file, Claude must read the current release notes (AGP, Compose, Room 3) and pin the result in `gradle/libs.versions.toml`.

## 3. Build, test, lint, install

All commands run from the repository root. They work once week 0 has created the Gradle project.

| Task | Command |
|---|---|
| Build the debug APK | `./gradlew :app:assembleDebug` |
| All checks (unit tests, Android lint, Spotless with ktlint) | `./gradlew check` |
| All unit tests | `./gradlew test` |
| One test | `./gradlew :core:test --tests "*PhoneticKeyTest*"` |
| Format | `./gradlew spotlessApply` |
| Build the release APK (needs signing, section 5) | `./gradlew :app:assembleRelease` |

The debug APK is written to `app/build/outputs/apk/debug/app-debug.apk`.

Most logic lives in `:core`, which is pure Kotlin, so `./gradlew :core:test` is fast and needs no phone. The database tests in `:data` run on the laptop JVM with the same bundled SQLite as the phone. See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md).

### Install on a phone with adb

1. On the phone: Settings, About phone, tap Build number seven times. Then Settings, System, Developer options, turn on USB debugging.
2. Connect with a USB cable and accept the "Allow USB debugging" prompt on the phone.
3. Check that the phone is seen, then install:

   ```bash
   adb devices
   adb install -r app/build/outputs/apk/debug/app-debug.apk
   ```

   `-r` replaces an installed copy and keeps its data. Installing with `adb` is exempt from Google's developer verification, so it is also the emergency route if an update ever fails.
4. Read the app's log while you use it: `adb logcat`. Logs must never contain photo contents, transcripts, item names or place names (see the privacy rule).
5. A debug build and a release build are signed with different keys, so Android will not install one over the other. Uninstall first (`adb uninstall io.github.sharmaji1907.homie`), which deletes that phone's data. Export a backup first if the data matters.

### Screen checks without an emulator

There is no emulator, to save about 10 GB of laptop disk. Screens are checked on the owner's test phone over USB:

- Largest font: `adb shell settings put system font_scale 2.0`, and back with `1.0`.
- Hindi for the app only: `adb shell cmd locale set-app-locales io.github.sharmaji1907.homie --locales hi`.
- Screenshot: `adb exec-out screencap -p > shot.png`. Screenshots stay out of git if they show anything real.
- Never connect the mother's phone while Claude works.

## 4. Testing on the two real phones

The two phones are the owner's and the mother's. Both are Android 17 class with 6 GB of RAM or more.

- **The owner's phone** is the test device. Install every build there first with `adb`.
- **The mother's phone** holds the v1 inventory. The owner installs and sets up in person. Do not test experimental builds on it. Her phone gets signed release builds only.
- Before relying on any estimate, record the facts of each phone: Android version and patch level, chip, memory, page size, and whether Play services are present. The report (section 13) gives the commands: `adb shell getprop`, `adb shell getconf PAGE_SIZE`, `adb shell cat /proc/meminfo`.
- **The week-0 test plan** is [reports/Homie phone-only.md](../reports/Homie%20phone-only.md), section 13: 23 questions that only the two phones can answer, including the speech engine (D4), the Hinglish model (D5), the free developer account handshake (D7) and whether a silent self-update works. Use a throw-away spike app, keep recordings on the phones, delete them after, and never commit them.
- Check the app at the largest font size and the largest display size. The mother's phone will probably use them.
- Models and memory: run them in the foreground only. Measure on the real phone, not the emulator.

## 5. Release signing

A signing key proves that an update comes from you. **Android replaces an installed app only when the new APK has the same key. If the key is lost, updates stop and the mother must uninstall and reinstall, losing her data unless she has exported a backup.** A different key also means a different app.

Create the final keystore before registering with Google (section 6), because registration needs its SHA-256 fingerprint.

1. Create the keystore once, on the laptop, outside the repository:

   ```bash
   keytool -genkeypair -v -keystore homie-release.jks -alias homie \
     -keyalg RSA -keysize 4096 -validity 10000
   ```

   `-validity 10000` is about 27 years; the requirement is 25 years or more. Use a strong password for the keystore and a different strong password for the key. Write both in a password manager.
2. Print the fingerprint and save the SHA-256 line somewhere safe. It goes into [TECH_STACK.md](TECH_STACK.md) or the release notes, and Google asks for it:

   ```bash
   keytool -list -v -keystore homie-release.jks -alias homie
   ```

3. **Make two offline copies**, each encrypted (for example `gpg -c homie-release.jks`), on two different media in two different places, such as a USB stick at home and one with a relative. Also store the passwords, separately from the keystore.
4. **Add it to GitHub as a secret**, so CI can sign tagged releases. A `.jks` file is a few KB, so base64 is acceptable:

   ```bash
   base64 -w0 homie-release.jks
   ```

   Create these secrets in a GitHub Environment called `release` (Settings, Environments), with a required reviewer: `KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`. Check the exact settings screens in the GitHub UI. Secrets are not passed to workflows triggered from forks. Never use `pull_request_target` with a checkout of fork code. Restrict release tags with a ruleset.
5. For a local release build, Gradle reads a `keystore.properties` file in the repository root. It is git-ignored and must never be committed.
6. **Never commit** a `.jks`, `.keystore`, `keystore.properties` or any password. Before each commit, check `git status`.

A release is made by pushing a tag that starts with `v`. CI then builds the signed APK, checks it with `apksigner verify`, computes its SHA-256, and attaches the APK and a `version.json` to a GitHub Release. Pin third-party actions by commit hash. Budget 10 to 20 minutes per release build (estimate, not measured). The CI workflow files live in `.github/workflows/` and are created in week 0.

To check 16 KB alignment of a build: `zipalign -c -P 16 -v 4 app.apk`.

## 6. Register the app with Google (decision D7)

From January 2027 Google starts requiring that apps installed on certified Android phones belong to a registered developer. Direct sideloading is not covered yet and India has no official date. If the app is not registered, an install or update needs `adb` or a 24-hour "advanced flow", which the mother cannot reasonably do. Registering costs nothing, so do it now. The **owner** does this, in person, because it uses his legal name.

Steps, in this order (the report, section 8, has the evidence):

1. Create the final keystore and note its SHA-256 (section 5).
2. Have a Google account with 2-Step Verification, a Google payments profile (legal name and address) and a contact e-mail.
3. Open the Android Developer Console and choose the **limited distribution** account: no fee, no government ID, up to 50 devices (some Google pages still say 20; treat 20 as the safe floor; two phones fit either way).
4. Pick the package name: `io.github.sharmaji1907.homie`, with the owner's GitHub name. A distinctive name avoids an extra review if a name is already claimed. Write the final name into the docs where `io.github.sharmaji1907.homie` appears now.
5. Register the package with the keystore's SHA-256.
6. Do the QR or link handshake on each phone and accept on each one. Confirm it works on the mother's phone in India (week-0 test 4).
7. Check that "Install unknown apps" can be turned on on her phone (no managed policy).

Registration ties the owner's legal name to the package. It sends no user data. A limited account can be upgraded to a full one later (US$25 and a government ID, needed only to give the app to strangers), but not the reverse.

## 7. Configuration

**Build variants.**

| Variant | Use | Signed with |
|---|---|---|
| `debug` | Development on the owner's phone | The automatic debug key |
| `release` | The signed build for the mother's phone and GitHub Releases | The release keystore |

Only one variant of the app is planned. A separate, labelled, off-by-default build that uses Google's on-device AI is a fallback that exists only if SigLIP 2 fails on real photos (D3). It is not created now.

Version numbers and library versions live in `gradle/libs.versions.toml` and the module build files. There are no environment variables to set.

**Owner settings in the app.** Settings is for the owner and sits behind a long-press or a hidden entry, with no PIN. The mother normally never sees it. It will hold the language (Hindi by default, Hinglish or English), the speech engine, the optional update check, model downloads, the storage cap (photos default to 500 MB), backup export and import, and the licences screen. Everything that goes online is off by default and labelled in the interface. Settings are stored on the phone. The settings screens are specified in [PRD.md](PRD.md) and [ARCHITECTURE.md](ARCHITECTURE.md).

## 8. Data on the phone

All of Homie's data is on the phone. The inventory is a Room database plus photo files, in the app's private storage:

| What | Where |
|---|---|
| Database | The app's private `databases` folder |
| Photos | `files/photos/<hash>.webp` |
| Thumbnails | `files/thumbs/<hash>.webp` |
| Downloaded model files | In `files/`, only when the owner taps "download" |

Private storage cannot be read by other apps and is removed when the app is uninstalled. Android cloud Auto Backup is turned off on purpose, so nothing is copied to Google. Device-to-device transfer to a new phone is left on.

- **Back up:** in the app, Settings, "Export backup". It writes `homie-backup-YYYY-MM-DD.zip` (a database snapshot and the photos) to a place the person picks with the system file picker. The app reminds her if 30 days pass without an export.
- **Restore:** "Import backup" restores the zip. The restored data gets a new `device_id`.
- **Start fresh:** Settings, Apps, Homie, Storage, Clear data, or uninstall.
- **Look inside:** do not copy a real phone's database to the laptop to experiment. If you must, copy only a test phone's export, and keep it in a temporary folder, not in the repository.

**Never commit backups.** A backup zip is a household's real inventory and photos. Never put one in the repository, in a test, in an issue or in a chat. Test data is made up in code or in the test's own temporary folder. `.gitignore` must exclude `*.zip` backups and any folder used for them.

The old `data/` folder from the Python prototype holds a household's real inventory. Do not read, print, copy or commit it. (The Kotlin module named `data` is different: it holds code. See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md).)

## 9. Troubleshooting

| Problem | Likely cause and fix |
|---|---|
| `./gradlew: No such file or directory` | The Gradle project is not created yet. It is made in week 0 |
| `SDK location not found` | Set `ANDROID_HOME`, or create `local.properties` with `sdk.dir=...` |
| `sdkmanager` says it cannot find its tools | It is not in `cmdline-tools/latest/bin`. Move the folder (section 2, step 2) |
| `Failed to install the following SDK components` or licence errors | Run `sdkmanager --licenses` and accept all |
| Gradle says it needs a newer JDK | AGP 9.5.1 needs JDK 17 or newer. Check `java -version` and `JAVA_HOME` |
| Gradle or AGP errors on a version | A version in `gradle/libs.versions.toml` is wrong or the build file uses an old API. Read the current release notes. These versions are newer than most documentation |
| `adb devices` shows nothing or `unauthorized` | Cable is charge-only, USB debugging is off, or the prompt on the phone was not accepted. Unplug, replug, accept. Try `adb kill-server` then `adb start-server` |
| `adb: failed to install ... INSTALL_FAILED_UPDATE_INCOMPATIBLE` | The installed copy is signed with a different key (debug against release). Export a backup, `adb uninstall`, then install |
| App says it cannot load a native library, or Android warns about 16 KB pages | A native library is not 16 KB aligned. Check with `zipalign -c -P 16 -v 4 app.apk`. NDK r28 and later do this by default |
| Speech recogniser is not available | The Hindi on-device pack is not downloaded. Download it during setup while online. Voice must always fall back to typing |
| Camera photo comes back empty | The camera intent needs an explicit URI grant. Do not request the CAMERA permission; use the system camera |
| Tests pass on the laptop, fail on the phone | Check the SQLite driver and Android version differences. Phone behaviour needs a phone test |
| Update from GitHub is refused | Signed with a different key, or the SHA-256 does not match `version.json` |
| Python prototype tests fail with errors from other packages | Another Python environment is leaking in. Use `PYTHONPATH=` as shown in section 10 |

## 10. The frozen Python prototype

The first version of Homie was a Python FastAPI server for a home computer. It is now in `prototype/` and is frozen. It is kept as reference: the tree rules, the search tests and the Hinglish stop words came from it. **Do not extend it.** All new work is in the Kotlin app.

To run its tests:

```bash
cd prototype && PYTHONPATH= ../.venv/bin/pytest -q
```

The `PYTHONPATH=` stops another Python environment from leaking in. If the virtual environment does not exist, create it from `prototype/requirements-dev.txt`. Linting the prototype is not required.
