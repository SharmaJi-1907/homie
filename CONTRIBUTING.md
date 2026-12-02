# Contributing to Homie

Thank you for helping. Homie is a free Android app that remembers where a household keeps its things. It runs entirely on the phone, and contributions need to keep it that way.

## Four rules that decide whether a change is accepted

1. **Nothing leaves the phone by default.** No feature may need a server, an API key or an account. Allowed network use is limited to what the user switches on: update checks and downloads from this project's GitHub Releases (app updates, model files), and the Hindi speech pack Android downloads during setup. Any other online feature must be off by default, clearly labelled, and send the minimum. No Google Play services SDKs and no ML Kit.
2. **AI is optional.** Every feature needs a manual path that works with no model. AI only suggests, and the person confirms.
3. **Permissive licences only.** New dependencies, model weights and bundled data must be MIT, BSD, Apache-2.0 or similar. CC-BY-4.0 is accepted only for separately downloaded model and data files, with credit on the in-app licences screen. GPL, AGPL, CC-BY-SA, non-commercial and custom licences are not accepted. List each addition in [docs/TECH_STACK.md](docs/TECH_STACK.md).
4. **Tests come with the change.** Rules and logic go in `:core` with fast JVM tests. Every bug fix starts with a test that fails.

## Set up

You need JDK 17 or newer (21 works) and the Android SDK. Android Studio installs the SDK for you.

```bash
git clone <this-repository-url> homie
cd homie
./gradlew :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

The Gradle project is created in week 0, so these commands do not work until then. The earlier Python prototype is frozen in `prototype/` and is not extended. The layout of the code is in [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md).

## Making a change

1. For anything larger than a small fix, open an issue first and say what you plan to do. It saves you from building something that will not be merged.
2. Branch from `main`. Name the branch after the change: `feat/place-rename`, `fix/photo-rotation`, `docs/backup-help`.
3. Keep the change small and about one thing.
4. Update the docs in the same pull request: [DATA_MODEL.md](docs/DATA_MODEL.md) for tables, [TECH_STACK.md](docs/TECH_STACK.md) for dependencies.
5. Run the checks. They run unit tests, Android lint and Spotless (ktlint):

   ```bash
   ./gradlew check
   ```

   To fix formatting, run `./gradlew spotlessApply`. To run one test: `./gradlew :core:test --tests "*PhoneticKeyTest*"`.

6. Write commit messages as short instructions: `Add place filter to item search`.
7. Open a pull request that says what changed, why, and how you tested it. For screen changes, add a phone screenshot, also at the largest font size.

## Reporting a bug

Open an issue with:

- what you did, step by step
- what you expected and what happened instead
- the Homie version, and the phone model and Android version

Please do not attach your real backup file or photos of your home.

## Reporting a security or privacy problem

Use GitHub's private vulnerability reporting on this repository instead of a public issue, so the problem can be fixed before it is widely known.

## Licence

Homie is released under the [MIT licence](LICENSE). By contributing, you agree that your contribution is released under the same licence.
