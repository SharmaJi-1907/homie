# Roadmap

What ships in which release, and what has to be true before each one is called done. Homie is a phone-only Android app ([decision 0006](decisions/0006-phone-only-android-app.md)). The reasons behind the order are in the [PRD](PRD.md) and the [phone-only report](../reports/Homie%20phone-only.md), section 10. Tools and versions are in [TECH_STACK.md](TECH_STACK.md).

## How releases are planned

- **One theme per release.** A release finishes its theme before the next starts.
- **Every release keeps the whole loop working:** put away, ask, keep it true. A release that makes adding richer but makes the mother's loop slower is a step backwards.
- **The mother's phone holds the inventory in v1 (D9).** The owner's phone is for testing and the one-time setup (Hindi pack, microphone and notification permission, the updater). Two separate inventories before sync would confuse her.
- **Measure before building on voice or AI.** A feature that depends on a model starts only after the model is tested on the two phones and the numbers are in [TECH_STACK.md](TECH_STACK.md).
- **AI is optional.** Every feature has a manual path that works with no model and no network. Build that path first.
- **Nothing leaves the phone by default (D0).** The only allowed network calls are user-enabled update checks and downloads from the project's GitHub Releases, and the Hindi speech pack Android downloads during setup.
- **Docs first.** The matching doc is updated in the same change as the feature.
- **Times are estimates, not promises.** They are for one developer working with Claude Code. A release ships when its "Done when" list is true.

## Status

| Release | Theme | Rough time (estimate) | Status |
|---|---|---|---|
| Python prototype v0.1 | The old home-computer server | Not applicable | Frozen in `prototype/` |
| Week 0 | Test spike (not a release) | 1 week | Planned |
| v1.0 | Put away and ask | 4 to 6 weeks | Planned |
| v1.1 | Keeps itself true | 2 to 3 weeks | Planned |
| v1.2 | Two phones | 4 to 5 weeks | Planned |
| v1.3 | Quiet sync and smart help | 3 to 4 weeks | Planned |
| v1.4 and later | Extras, each only if wanted | Not estimated | Not planned yet |

---

## Week 0: test spike

Not a release. A throw-away app and a set of tests that decide what v1.0 is built on. Nothing from the spike ships. Recordings stay on the phones, are deleted afterwards, and are never committed.

**Scope**

- Android SDK on the laptop (JDK 21 and Node 20 are already there); Gradle skeleton at the repository root with `:app`, `:core`, `:data`, `:voice`, `:ai`; versions pinned in `gradle/libs.versions.toml`
- Move the Python prototype to `prototype/`
- Create the final signing keystore (valid 25 years or more, two offline encrypted copies)
- The owner registers the package in Google's free limited-distribution account (D7)
- The owner tries Gemini's "remember where you put" (Find Hub, "Remembered" tab) with dummy items on the mother's phone (D8)
- The tests in report section 13: phone facts, memory limiter, platform SQLite and `VACUUM INTO`, scan speed with the phonetic key, engine A availability and an airplane-mode run, engine A output script, engine B latency and heat, the three Hinglish models on identical recordings, local Hindi voice, silent self-update, 16 KB alignment, largest font
- One session with the mother (30 to 60 minutes): her language and script, her words for places (almirah, patti, khana, dabba, peti, tijori, pooja ghar), 60 short recorded sentences (20 "where did you put it", 20 "where is it", 20 read from cards; 40 in a quiet room, 20 in the kitchen; about 15 English, 15 Hindi, 30 mixed). The recordings stay on the laptop in `recordings/` (git-ignored) and are deleted after v1.0 is measured. Also: Yes and No buttons at 56, 72 and 96 dp, whether she likes read-aloud, photo first or voice first (D10)

Owner steps, in order: [WEEK0_OWNER_GUIDE.md](WEEK0_OWNER_GUIDE.md). The test app is the `:spike` module.

**Before starting**

- Read the current release notes for AGP, Compose, Room 3 and androidx.sqlite. These versions are newer than most training data
- Check the exact phones: Android and patch level, chip, memory, page size, whether "Install unknown apps" is allowed

**Done when**

- [ ] Speech engine default is chosen per phone and recorded in [ARCHITECTURE.md](ARCHITECTURE.md): item and place found first, latency second (D4)
- [ ] Hinglish model is chosen and its licence line, with "training data undisclosed" if it is Swift, is in [TECH_STACK.md](TECH_STACK.md) (D5). The SLURP-trained model is confirmed as private-testing only
- [ ] Photo first or voice first is recorded (D10)
- [ ] The Find Hub check is written up and the owner has confirmed the v1.0 scope (D8)
- [ ] The limited-distribution handshake worked on the mother's phone (D7)
- [ ] The measurements table in [TECH_STACK.md](TECH_STACK.md) has real numbers for every row the tests cover
- [ ] The scan of 3,000 rows is fast enough, or FTS5 over the Latin key is chosen
- [x] `./gradlew check` runs on the skeleton, and the prototype's tests still pass from `prototype/` (2026-12-02)

**What the mother can do afterwards**

Nothing yet. She reads labels and says 60 short sentences.

---

## v1.0: Put away and ask

The core loop on one phone, with a data model that is already ready for sync (D6).

**Scope**

- Home with two giant buttons, "रख दिया / Rakh diya" and "कहाँ है? / Kahan hai?"
- Voice put-away and ask with the engine chosen in week 0, and a typed fallback that always works
- Photo from the system camera, optional, then voice (or the order chosen in D10)
- One confirm card with the photo, the item and the place, read aloud once if a local voice exists; big "हाँ, ठीक है" and "नहीं" buttons; up to three photo tiles when unsure; nothing saved before Yes; 10-second undo
- Place picker, and a new place without leaving the screen
- Item detail with the full history; "मिल गया" (found), "यहाँ नहीं है" (not here) and "still here"; move; Trash for 30 days
- Answers show the photo, the full place and how long ago ("3 din pehle")
- Phonetic key search across English, Devanagari and Roman spellings; a correction adds an alias
- Export and import backup; a storage screen ("Homie is using N MB of 2 GB") with a photo cap in megabytes
- Hindi by default, with Hinglish and English selectable; all text in `res/values*/strings.xml`
- Sync-ready data model: random UUIDs, `device` table, `alias`, `history`, and the append-only `change` log with a hybrid logical clock
- Settings only for the owner, behind a hidden entry

**Before starting**

- Week 0 is done
- The data model in [DATA_MODEL.md](DATA_MODEL.md) and the architecture in [ARCHITECTURE.md](ARCHITECTURE.md) are rewritten for the phone, and decisions 0001 to 0006 are consistent
- 100 of the family's own sentences are recorded as the test set

**Done when**

- [ ] `./gradlew check` passes (unit tests, Android lint, Spotless with ktlint), including a new test for every change
- [ ] `:core` tests cover tree rules (no loops, only places and containers hold things), the phonetic key, the matcher thresholds and the slot parser
- [ ] On the family's 120 recorded sentences, the right item and place are on the first card at least 8 in 10 times, and the right item is in the top three at least 9 in 10 times
- [ ] An airplane-mode run works end to end, and per-app network accounting shows no traffic from Homie
- [ ] The app works with no model files and no network
- [ ] Voice failure always ends in "Phir se boliye" or "Likh kar batao", and typing works for every action
- [ ] Tried at the largest font and display size on both phones, with the main buttons at 72 dp or the size chosen in week 0
- [ ] An export restores into a fresh install, and the restored copy has a new `device_id`
- [ ] Native libraries load without the 16 KB warning; the real APK size is recorded
- [ ] A tagged release builds the signed APK on GitHub Actions and publishes it with its SHA-256 and `version.json`
- [ ] The mother has used it for two weeks and the owner has not had to fix her data by hand
- [ ] PRD, architecture, data model and tech stack match the code

**What the mother can do afterwards**

Say where she put something, with a photo. Ask where something is. Correct a wrong guess. See the place and how long ago. Type if voice fails.

---

## v1.1: Keeps itself true

The record stays believable without the owner visiting.

**Scope**

- Expiry dates, the "ध्यान दें" list as the source of truth, and one daily WorkManager notification (no exact alarms)
- Undo across more actions; stale records marked
- Colour tag from Palette for clothes, with Hindi colour names (tier 0)
- Opt-in updater: off by default, labelled, daily on Wi-Fi, SHA-256 checked, installed through `PackageInstaller`
- Read-aloud for answers when a local Hindi voice exists; otherwise text only
- Optional `indic-tiny-tts-hindi` download if no local voice exists and she wants it

**Before starting**

- The silent self-update test from week 0 is recorded, so the updater matches what these phones do
- The local Hindi voice test is recorded

**Done when**

- [ ] An update from v1.0 to v1.1 installs on the mother's phone and keeps every record and photo
- [ ] The updater is off by default, says what it contacts, and sends only the IP address and app version to GitHub
- [ ] The daily job fires on both phones and the "ध्यान दें" list matches the notification
- [ ] Every feature still works with no network and no model
- [ ] Database migration from v1.0 is tested (every schema change needs one)
- [ ] The licences screen lists every downloaded file with its licence and attribution

**What the mother can do afterwards**

Be told what expires soon. Mark things used up. Hear answers read aloud. Get fixes without the owner visiting.

---

## v1.2: Two phones

Both phones see the same list, and each is the other's backup.

**Scope**

- QR pairing, mutual TLS 1.3 with pinned keys, NSD discovery on the home Wi-Fi
- "Sync now" while both apps are open, and a last-synced label
- Per-field last-writer-wins by hybrid logical clock; tombstones; loop-making moves skipped; a box deleted on one phone while something was put in it on the other is kept with a plain note; photos sync by hash after metadata
- Clock clamp for phones more than about 24 hours apart, with "check the date on Mummy's phone"
- Conflict notes in plain words
- Target API 37 with `ACCESS_LOCAL_NETWORK`

**Before starting**

- NSD test on the home router (client isolation, mesh, 2.4 or 5 GHz)
- Target-37 spike: does advertising need `ACCESS_LOCAL_NETWORK`, and is a custom trust manager accepted
- Test whether device-to-device phone transfer carries the database and photos
- The owner's phone gets real data from the mother's phone through a backup import, not by typing again

**Done when**

- [ ] Two simulated phones converge in `:core` and `:sync` tests, including renames against moves, deletes against puts and loop-making moves
- [ ] On the real phones, an item added on one appears on the other after "Sync now"
- [ ] Sync works with no internet and nothing but the home network is touched
- [ ] Losing a phone does not lose the list: a restore on a spare phone gets a new `device_id` and syncs cleanly
- [ ] Database migration from v1.1 is tested
- [ ] Docs describe pairing and the merge rules

**What the mother can do afterwards**

See what the owner added, and the reverse. Lose a phone without losing the list.

---

## v1.3: Quiet sync and smart help

Sync without thinking about it, and help choosing what to wear.

**Scope**

- Optional foreground-service listener (`connectedDevice`), off unless battery tests pass
- Rule-based "Aaj kya pehnu?" over the wardrobe: last worn, occasion, clean or dirty, four weather buttons, no repeat of yesterday's colour; two or three garments with a templated Hindi or Hinglish reason
- Wear tracking (a `wear` table, with a migration)
- Tier 1 name suggestions (SigLIP 2 on LiteRT) as an optional download, always confirmed by the person

**Before starting**

- The foreground service survives overnight on both phones, and battery per day is recorded
- SigLIP 2 is tested on 50 real photos (kurtas, sarees, steel containers, packets) against plain Palette, with accuracy and int8 size recorded

**Done when**

- [ ] Sync works without opening both apps, and the notification is clear to the mother
- [ ] The foreground listener can be switched off, and sync still works through "Sync now"
- [ ] Tier 1 is an optional download with a SHA-256 check and resume, runs only in the foreground, and the app works without it
- [ ] If SigLIP 2 fails on real photos, the decision is written down (D3: a separate, labelled, off-by-default build, or no tier 1)
- [ ] "Aaj kya pehnu?" gives the same answer for the same inputs and needs no network
- [ ] Database migration from v1.2 is tested

**What the mother can do afterwards**

Sync without opening both apps. Ask which dress to wear. Get name and colour suggestions from a photo.

---

## v1.4 and later

Each item only if the household wants it. None is needed for daily use.

**Scope**

- Tier 2 vision model: Qwen3.5-0.8B on llama.cpp, optional 738 MB download, one photo at a time, foreground only. Go or no-go from the week-0 style test on both phones
- Barcode scan with zxing-cpp 3.2.0 (Apache-2.0)
- Home-screen widget
- Devanagari OCR for packet labels, once a permissive phone option is tested
- Grocery lots (separate packs with their own expiry dates)
- Bills and warranties kept with the thing
- F-Droid and IzzyOnDroid listings

**Before starting**

- Qwen3.5-0.8B: seconds per photo, peak memory and heat on both phones; whether memory-mapped weights count against the Android 17 limit
- A fresh storage check: tier 2 leaves about 327 MB of headroom in the 2 GB budget

**Done when**

- [ ] Each extra is optional, off by default if it is large or online, and the core loop is no slower
- [ ] Storage stays inside 2 GB with the extra installed
- [ ] The matching docs and the licences screen are updated

---

## Not planned

These are non-goals, explained in the [PRD](PRD.md): a server, a cloud service or accounts, a version for iOS, insurance valuations, meal planning and recipes, tracker hardware, always-on cameras, and business inventory. A third phone with 4 GB of memory is also out of scope.
