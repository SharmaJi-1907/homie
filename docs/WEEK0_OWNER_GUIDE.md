# Week 0: steps for the owner

The week-0 steps that only the owner can do, in order. Each step says what to send back to Claude. The reasons behind them are in [ROADMAP.md](ROADMAP.md) (week 0) and [reports/Homie phone-only.md](../reports/Homie%20phone-only.md) (sections 7 and 13).

| Step | Time | Needs |
|---|---|---|
| 1. Run the test app on your own phone | 20 minutes | USB cable |
| 2. Create the signing key and two backups | 15 minutes | Two USB drives |
| 3. Register the free developer account (D7) | 30 minutes | The key's SHA-256 from step 2 |
| 4. Try Find Hub's "Remembered" (D8) | 30 minutes | Mummy's phone, dummy items |
| 5. The session with Mummy | 30 to 60 minutes | Both phones, a quiet room and the kitchen |

---

## 1. Run the test app on your own phone

The test app ("Homie test") is a throw-away app that measures what v1.0 is built on. It has no internet permission, so it cannot send anything anywhere.

1. On your phone, open **Settings > About phone** and tap **Build number** 7 times. This turns on Developer options.
2. Open **Settings > System > Developer options** and turn on **USB debugging**.
3. Connect the phone to the laptop with USB. Tap **Allow** on the phone when it asks about this computer.
4. On the laptop, in the Homie folder:

   ```bash
   ~/Android/Sdk/platform-tools/adb devices          # the phone should be listed as "device"
   ./gradlew :spike:installDebug                     # installs "Homie test"
   ```

5. Open **Homie test** and tap, in this order:
   - **1. Quick tests**: phone facts, both SQLite versions, search speed.
   - **2. Engine A**: whether the phone's own speech recogniser works offline for Hindi and English.
   - **Get hi-IN pack**, if step 2 says hi-IN is not installed. Android may download its Hindi speech pack. This download is allowed by our rules.
   - **Listen hi-IN**, **Listen en-IN**, **hi-IN + switch** and **hi-IN + names**: say a few made-up sentences, such as "charger almirah ke upar wale khane mein rakha" or "where is the blue umbrella".
   - **3. Hindi voice**, then **Speak**: whether the phone can read Hindi aloud without the internet.
6. **Airplane-mode test:** turn on airplane mode and do **Listen hi-IN** again. If it still works, the recogniser is truly on the phone.
7. Copy the report to the laptop. The `spike-results/` folder is never committed:

   ```bash
   mkdir -p spike-results
   ~/Android/Sdk/platform-tools/adb pull /sdcard/Android/data/io.github.sharmaji1907.homie.spike/files/spike-report.txt spike-results/my-phone.txt
   ~/Android/Sdk/platform-tools/adb shell am memory-limiter status > spike-results/my-phone-memory.txt
   ```

**Send Claude:** "report is in spike-results". Claude fills the measurements table in [TECH_STACK.md](TECH_STACK.md).

Only your own phone is connected while Claude works. **Never connect Mummy's phone during a Claude session**, because it will hold the household's real inventory.

## 2. Create the signing key and two backups

Every Homie update must be signed with this one key. **If the key is lost, the app can never be updated again**: each phone would need to uninstall it, which deletes its data. Create the key yourself, so that the password is known only to you, not to Claude.

1. Create it outside the project folder:

   ```bash
   mkdir -p ~/keys
   keytool -genkeypair -v -keystore ~/keys/homie-release.jks -alias homie \
     -keyalg RSA -keysize 4096 -validity 10000
   ```

   Choose a long password and write it in your password manager. `-validity 10000` is about 27 years. For the name questions, your own name is fine. These details are inside the key, but the app does not show them.

2. Print the key's fingerprint. Registration in step 3 needs it, and it is safe to share:

   ```bash
   keytool -list -v -keystore ~/keys/homie-release.jks -alias homie | grep SHA256
   ```

3. Make two encrypted copies on two different USB drives, kept in two different places:

   ```bash
   gpg --symmetric --cipher-algo AES256 -o homie-release.jks.gpg ~/keys/homie-release.jks
   cp homie-release.jks.gpg /media/$USER/<usb-drive-1>/
   cp homie-release.jks.gpg /media/$USER/<usb-drive-2>/
   ```

   The `gpg` password can be the same as the key password. It must be written down in the same safe place.

4. Later, when release builds are set up, the key is added to GitHub as a protected secret. Claude will guide that step. Never commit the key: `.gitignore` already blocks `*.jks`.

**Send Claude:** the SHA256 line, which is public. Never send the password or the `.jks` file.

## 3. Register the free developer account (D7)

From 2027, Android phones in many countries will only install apps from verified developers. The free **limited-distribution** account covers up to 50 phones, which is plenty for the family. Registration is open now, and enforcement starts in January 2027.

You need:
- a Google account with **2-Step Verification** turned on
- a Google payments profile with your **legal name and address**
- a contact e-mail
- the package name **`io.github.sharmaji1907.homie`**
- the key fingerprint from step 2

Steps:
1. Open the [limited distribution guide](https://developer.android.com/developer-verification/guides/limited-distribution) and follow its link to register. No fee and no government ID are needed.
2. Register the package `io.github.sharmaji1907.homie` with the SHA-256 from step 2.
3. Each phone joins through a QR code or link that the person on that phone accepts. Try it on Mummy's phone, and check whether "Install unknown apps" is allowed there.

The account can be upgraded to a full Play account later, but never downgraded. Registration ties your legal name to the package. It sends no user data.

**Send Claude:** "registered" (or the error message), and whether the QR handshake worked on Mummy's phone.

## 4. Try Find Hub's "Remembered" (D8)

Since September 2026, Gemini on Android 16 and later can "remember where you put" things, in Find Hub's **Remembered** tab. If it already works well for Mummy in Hindi, Homie should focus on what it lacks: boxes inside cupboards, history, expiry dates, clothes, and keeping everything on the phone.

Use **dummy items only**. The notes are probably stored in the Google account, which has not been confirmed.

1. On Mummy's phone, ask Gemini (in Hindi, the way she speaks): "Yaad rakhna, neeli chhatri almirah ke upar wale khane mein hai."
2. Open **Find Hub > Remembered** and check that it saved the note.
3. A few minutes later, ask: "Neeli chhatri kahan hai?"
4. Let Mummy try one item herself, without help.
5. Delete the dummy notes afterwards.

**Send Claude:**
- Did it understand her Hindi?
- Did it answer correctly?
- Did she like it?
- How many taps did it take?

## 5. The session with Mummy

Plan for 30 to 60 minutes. Details are in [ROADMAP.md](ROADMAP.md), week 0, and the items to record are listed there. Claude will prepare the sentence cards and a small recording helper before this session. The recordings stay in `recordings/` on the laptop (git-ignored) and are deleted after v1.0 is measured.
