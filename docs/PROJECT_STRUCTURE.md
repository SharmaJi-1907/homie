# Project structure

Where everything lives, and where new code goes. Homie is a native Android app (Kotlin, Jetpack Compose) that runs entirely on the phone. Anything marked *planned* does not exist yet; the version beside it says when it arrives (see [ROADMAP.md](ROADMAP.md)).

> The Gradle skeleton was created in week 0 (2026-12-02). `:sync` does not exist yet. `.github/workflows/ci.yml` builds and checks every push. The package is `io.github.sharmaji1907.homie`, from the GitHub name SharmaJi-1907 (lower case, hyphen dropped).

## Layout

```
Homie/
├── README.md                  Project front page
├── CLAUDE.md                  Guide Claude Code reads at the start of every session
├── CONTRIBUTING.md            How to contribute
├── LICENSE                    MIT
├── settings.gradle.kts        Lists the modules (week 0)
├── build.gradle.kts           Root build file (week 0)
├── gradlew, gradlew.bat       Gradle wrapper scripts (week 0)
├── gradle/
│   ├── libs.versions.toml     Every library and plugin version, pinned in one place
│   └── wrapper/               Gradle wrapper files
├── app/                       :app  Android application
│   └── src/
│       ├── main/kotlin/       Compose screens, navigation, WorkManager jobs, the updater
│       ├── main/res/          Resources: strings, drawables, themes
│       ├── test/              JVM tests
│       └── androidTest/       Tests that need a phone (the owner's, over USB)
├── core/                      :core  Pure Kotlin, no Android imports
│   └── src/{main,test}/kotlin/   Tree rules, phonetic key, matcher, Hinglish slot parser,
│                                 HLC clock, change-log model, smart-question rules, storage maths
├── data/                      :data  Room 3 database, DAOs, migrations, photo store, backup
│   └── src/{main,test}/kotlin/
├── voice/                     :voice  SpeechEngine interface, engine A, engine B, Speaker
│   └── src/{main,test}/       Fakes for tests. Native code for engine B (whisper.cpp) sits here
├── ai/                        :ai  Optional tiers: Tagger interface, Palette, SigLIP 2, Qwen
│   └── src/{main,test}/       Model download manager. Fakes for tests. Native code sits here
├── sync/                      :sync  Pairing and sync (planned, v1.2)
├── spike/                     :spike  Week-0 test app, own application id. Throw-away: deleted after week 0
├── .github/
│   └── workflows/             CI: build and test on every push; signed release on a v* tag
├── .claude/
│   └── rules/                 Rules Claude Code loads when it touches matching files
├── docs/                      Product and engineering docs (index below)
│   └── decisions/             One short record per decision that changed direction
├── reports/                   Research reports that back the decisions in docs/
├── research_notes/            Raw notes and source links behind each report
└── prototype/                 The old Python FastAPI v0.1. Frozen reference. Do not extend
    ├── app/
    ├── tests/
    ├── pyproject.toml
    └── requirements*.txt
```

The package name and application id is `io.github.sharmaji1907.homie`: the GitHub name SharmaJi-1907, lower case, without the hyphen (package names allow neither hyphens nor, by the ktlint rule, underscores). It is permanent once registered with Google (D7). Modules use sub-packages: `io.github.sharmaji1907.homie.core`, `.data`, `.voice`, `.ai`.

A household's real data is never in the repository. On the phone it lives in the app's private storage. `data/` in this tree is the Kotlin module, not a data folder. The old runtime `data/` folder of the Python prototype held a real inventory; do not read, print, copy or commit it. Because the old `.gitignore` line `data/` would now hide the module, change it to an anchored name before the module is created, and tell the owner.

## Layers

Each module has one job. The import rules keep `:core` fast to test and keep AI optional. Dependencies point down the table.

| Module | Job | May import | Must not import |
|---|---|---|---|
| `:app` | Screens, navigation, WorkManager jobs, the updater, wiring everything together | `:core`, `:data`, `:voice`, `:ai`, `:sync` | nothing is above it |
| `:sync` (v1.2) | Pairing, discovery, the sync protocol | `:core`, `:data` | `:app`, `:voice`, `:ai` |
| `:ai` | Turn a photo into a suggestion. Download manager for model files | `:core` | `:app`, `:data`, `:voice`, `:sync` |
| `:voice` | Turn speech into a list of hypotheses, and text into speech | `:core` | `:app`, `:data`, `:ai`, `:sync` |
| `:data` | Room 3 tables, DAOs, migrations, photo files, backup export and import | `:core` | `:app`, `:voice`, `:ai`, `:sync` |
| `:core` | Rules and maths: tree, phonetic key, matcher, slot parser, clock, change-log model | the Kotlin standard library and a coroutines or serialisation library only | any Android import, and every other module |

Consequences worth knowing:

- **`:core` has no Android imports.** That is why it can be tested on the laptop in seconds. If code needs `Context`, a file path or a permission, it does not belong in `:core`.
- **AI code never touches the database.** `:ai` and `:voice` receive data and return a suggestion. `:app` decides what to store, and only after the person taps "हाँ". AI is optional: every feature has a manual path first.
- **Interfaces live with their users, fakes live with the interface.** `SpeechEngine`, `Speaker` and `Tagger` each have a fake, so tests never need a model or a microphone.
- **Everything is local.** No module opens a network connection except the update check and model downloads in `:app` and `:ai`, which are off until the owner turns them on.
- **Downloaded files are data only.** Native libraries ship inside the APK, 16 KB aligned.

## Where does it go?

| You are adding | Put it in | Also update |
|---|---|---|
| A rule about the tree, search, matching or parsing | `:core`, with a JVM test next to it | [DATA_MODEL.md](DATA_MODEL.md) or [ARCHITECTURE.md](ARCHITECTURE.md) if the rule changes |
| A table or column | `:data` entity, plus a Room migration and its exported schema | [DATA_MODEL.md](DATA_MODEL.md). From v1.0 every schema change needs a migration test |
| A DAO query | `:data` | a test on the laptop JVM |
| A screen or a Compose component | `:app` | strings in `res/values*/strings.xml`; [PRD.md](PRD.md) if the flow changes |
| A user-visible text | `strings.xml` (Hindi by default; Hinglish and English as alternates), never hard-coded | |
| A speech or read-aloud engine | `:voice`, behind `SpeechEngine` or `Speaker`, with a fake | [TECH_STACK.md](TECH_STACK.md) |
| Anything that calls a model (image tagging, a language model) | `:ai`, behind `Tagger` or a similar interface, with a fake | [TECH_STACK.md](TECH_STACK.md), with the model's licence |
| Native code (JNI, CMake) | The module that owns it (`:voice` or `:ai`) | [TECH_STACK.md](TECH_STACK.md); check 16 KB alignment |
| A background job (expiry, update check) | `:app`, as a WorkManager job | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Backup, export or import | `:data` | [DEVELOPMENT.md](DEVELOPMENT.md) |
| A setting the owner can change | The Settings screen in `:app`, stored on the phone | [DEVELOPMENT.md](DEVELOPMENT.md) |
| A new Gradle module | `settings.gradle.kts`, with import rules agreed first | this page |
| A library or plugin | `gradle/libs.versions.toml` | [TECH_STACK.md](TECH_STACK.md), with its licence |
| A CI step | `.github/workflows/` | [DEVELOPMENT.md](DEVELOPMENT.md) |
| A decision that changes direction | `docs/decisions/NNNN-short-title.md` | the doc it affects |
| A change to the Python prototype | Nowhere. It is frozen | |

## Naming

**Kotlin**

- Files: `PascalCase.kt`, named after the main class in them. A file of top-level functions uses a plural noun, for example `PhoneticKeys.kt`.
- Classes, interfaces, objects: `PascalCase`. Functions and properties: `camelCase`. Constants: `UPPER_SNAKE_CASE`.
- Composables: `PascalCase` nouns (`ConfirmCard`), because they describe what is on screen. Screens end in `Screen` (`AskScreen`). View models end in `ViewModel`.
- Interfaces have plain names (`SpeechEngine`), implementations say what they are (`OnDeviceSpeechEngine`), fakes start with `Fake` (`FakeSpeechEngine`).
- Packages: lower case, no underscores, under `io.github.sharmaji1907.homie`.
- Room tables: singular `snake_case` (`node`, `alias`, `history`, `change`, `device`), matching [DATA_MODEL.md](DATA_MODEL.md). Ids are UUIDs stored as text.

**Tests**

- Test class: the class under test plus `Test` (`PhoneticKeyTest`). It sits in the same package under `src/test`.
- Test name: what happens, in backticks, for example `` `moving a box moves what is inside` ``. Test names describe behaviour, not methods.
- Tests that need a phone go in `androidTest`. Prefer a JVM test whenever possible.
- Test data is made up. Never use a real household's names, photos or recordings.

**Resources and strings**

- Resource files: `lower_snake_case` (`ic_mic.xml`). Prefix by kind: `ic_` for icons, `img_` for images.
- String keys: `screen_element_purpose` in `lower_snake_case`, for example `home_put_away_button`. Shared words use `common_`, for example `common_yes`.
- Strings live in `res/values/strings.xml` (default, Hindi) and `res/values-<code>/strings.xml` for the others. Do not build a sentence by joining strings; use a format string with placeholders, because Hindi word order differs.
- Sizes: dp for layout, sp for text. Test at the largest font.

**Other**

- Gradle: module names are lower case (`:core`). Version catalogue keys are `kebab-case`.
- Decision records: four-digit number, then a short title, for example `0006-phone-only-android-app.md`.
- Git tags for releases: `v1.0.0`.

## Docs index

| File | Answers |
|---|---|
| [PRD.md](PRD.md) | What are we building, for whom, and why? |
| [ARCHITECTURE.md](ARCHITECTURE.md) | How do the parts fit together? |
| [TECH_STACK.md](TECH_STACK.md) | Which tools did we choose, under which licences, and why? |
| [DATA_MODEL.md](DATA_MODEL.md) | What do we store? |
| [API.md](API.md) | Interfaces: the Kotlin interfaces between modules, and the backup and sync formats (the file is still called API.md; there is no HTTP API) |
| [ROADMAP.md](ROADMAP.md) | What ships when? |
| [DEVELOPMENT.md](DEVELOPMENT.md) | How do I build, test, sign and release it? |
| [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) | Where does a file go? (this page) |
| [WEEK0_OWNER_GUIDE.md](WEEK0_OWNER_GUIDE.md) | What does the owner do in week 0, step by step? |
| [CLAUDE_CODE_SETUP.md](CLAUDE_CODE_SETUP.md) | Which Claude Code plugins and settings help on this project? |
| [decisions/](decisions/) | Why did we choose this over that? |
| [../reports/Homie phone-only.md](../reports/Homie%20phone-only.md) | The evidence behind the phone-only design |
