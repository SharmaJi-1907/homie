# Homie

**Where did I put it?** A household memory that lives on your phone.

Homie is a free Android app that remembers where your family keeps things: clothes, groceries, accessories, papers, gadgets. Tap "रख दिया / Rakh diya" and say what you put where. Later, tap "कहाँ है? / Kahan hai?" and ask. Homie shows the photo, the full place and how long ago the thing was put there.

It runs entirely on the phone. There is no server, no account and no cost. It speaks Hindi and Hinglish, works offline, and saves nothing until you tap "हाँ".

> **Status: planning. Week 0 is next.** Nothing is released yet. Week 0 is a test spike: set up the build, then try speech on real phones. The earlier Python web prototype (v0.1) is frozen in `prototype/` as reference. See the [roadmap](docs/ROADMAP.md).

## What v1.0 will do

- 🎙️ Say where you put something. Homie shows one confirm card with the photo, the item and the place, reads it aloud, and saves only after you tap "हाँ"
- 🔍 Ask "kahan hai?" and see the photo, the full place (`Bedroom > Cupboard > Blue trunk`) and the age ("3 din pehle")
- ✍️ Type instead whenever voice fails. Every voice step has a typed way out
- 📸 Take a photo with the system camera. It is optional
- 🗂️ Nest places as deep as your home is, and move a box with everything inside it
- ✅ Tap "मिल गया" (found), "यहाँ नहीं है" (not here) or "still here" to keep answers true
- 🗑️ Trash keeps deleted things for 30 days
- 💾 Export and import a backup file, and see how much space Homie uses
- 📴 Works with no internet and no AI

Everything is built to be used by one non-technical person: two giant buttons, big text, Hindi by default.

## Planned releases

| Release | Adds | Rough time (estimate) |
|---|---|---|
| Week 0 | Test spike, not a release: build setup, speech tests on real phones | 1 week |
| v1.0 | Put away and ask, by voice or typing, with photos, backup and Trash | 4 to 6 weeks |
| v1.1 | Expiry dates and one daily notification, undo, colour tag for clothes, optional app updates | 2 to 3 weeks |
| v1.2 | Two phones that sync directly over home Wi-Fi, with no server | 4 to 5 weeks |
| v1.3 | Quiet sync, "aaj kya pehnu?" (what to wear), optional AI name suggestions | 3 to 4 weeks |
| v1.4 and later | Only if wanted: bigger AI model, barcode scan, widget, OCR | not estimated |

## Why another inventory app

Most home inventory apps fail the same way: the list and the house drift apart, and nobody has time to keep them in step. Homie is designed around that problem. Recording a move takes seconds, a labelled box counts as tracked, and every answer shows how old it is so you know when to doubt it.

Homie also aims at what similar projects do not cover yet: speaking as the main way in, Hindi and Hinglish, and AI that is optional and runs on the phone. The evidence is in the [product requirements](docs/PRD.md) and in [the phone-only report](reports/Homie%20phone-only.md).

If you want a mature inventory today, look at [Homebox](https://github.com/sysadminsmedia/homebox), [Grocy](https://github.com/grocy/grocy) for groceries, or the newer [Ferret](https://github.com/ferret-project/ferret).

## Install

Not yet. When v1.0 is out, download the APK from this repository's GitHub Releases page, check its SHA-256 and open it on the phone. Android will ask you to allow "Install unknown apps" once. Homie needs Android 12 or newer.

To build it yourself later:

```bash
git clone <this-repository-url> homie
cd homie
./gradlew :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

The Gradle project is created in week 0, so these commands do not work yet. [DEVELOPMENT.md](docs/DEVELOPMENT.md) will say when they do.

Your inventory is stored inside the app on the phone. Use "Export backup" to save it as a zip file.

## Privacy

- Nothing leaves the phone by default. No analytics, no crash reports, no fonts or scripts from other sites, no accounts.
- Speech is recognised on the phone. Homie uses only Android's on-device recogniser, never the one that may stream audio to a server.
- The only allowed network use is what you switch on: update checks and model downloads from this project's GitHub Releases, and the Hindi speech pack Android downloads during setup. Any other online feature is off by default, labelled, and sends the minimum.
- No Google Play services SDKs and no ML Kit.
- AI is optional and only suggests. You confirm before anything is saved.
- Android's cloud Auto Backup is turned off. Sharing a backup through WhatsApp or e-mail is your own action, labelled "this leaves your home".

## How it is built

Native Kotlin and Jetpack Compose, Android only. A Room 3 database on the phone, with photos kept as files. The code is split into modules: `:app` (screens), `:core` (pure Kotlin rules, fast tests), `:data` (database and photos), `:voice` (speech) and `:ai` (optional tiers). Releases are built by GitHub Actions.

| Read | To learn |
|---|---|
| [PRD](docs/PRD.md) | What Homie is for, who it is for, and the evidence behind it |
| [Architecture](docs/ARCHITECTURE.md) | How the parts fit together |
| [Tech stack](docs/TECH_STACK.md) | Every tool and model, with its licence and why it was chosen |
| [Data model](docs/DATA_MODEL.md) | What is stored |
| [Roadmap](docs/ROADMAP.md) | What ships when |
| [Decisions](docs/decisions/) | Why things are the way they are |
| [Phone-only report](reports/Homie%20phone-only.md) | The research behind the switch to a phone app |

The earlier Python and FastAPI prototype is in `prototype/`. Docs that describe it, such as the API reference, are historical.

## Contributing

Contributions are welcome. Four rules decide whether a change is accepted: nothing leaves the phone by default, AI is optional, only permissive licences are used, and every change comes with tests. [CONTRIBUTING.md](CONTRIBUTING.md) has the details.

If you use Claude Code, the repository includes a [CLAUDE.md](CLAUDE.md) and rule files in `.claude/rules/`, and [CLAUDE_CODE_SETUP.md](docs/CLAUDE_CODE_SETUP.md) lists the plugins worth installing.

## Licence

[MIT](LICENSE). Every dependency and model Homie uses is under a licence that allows this. Separately downloaded model and data files may be CC-BY-4.0, with credit shown in the app.
