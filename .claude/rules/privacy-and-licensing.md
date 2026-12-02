# Privacy and licensing rules

These apply to every file in the project. They follow decisions D0 to D3 in `docs/decisions/0006-phone-only-android-app.md`.

## Privacy

- Nothing leaves the phone by default. No analytics, crash reporting, remote fonts or third-party requests of any kind.
- Allowed network use (D0): update checks and downloads from this project's GitHub Releases (app updates, model files), which the person turns on, and the Hindi speech pack Android downloads during setup.
- Any other online feature is off by default, clearly labelled in the interface, and sends the minimum needed, never photos, names or locations. An update check may reveal only the phone's IP address and the app version.
- No online AI in v1.0 to v1.3 (D1). "Aaj kya pehnu?" is rule-based.
- No ML Kit and no Google Play services SDKs (D3). Platform APIs (`SpeechRecognizer`, `TextToSpeech`, Palette) are fine.
- Android cloud Auto Backup is off. Sharing a backup file is an opt-in action labelled "this leaves your home".
- Never log photo contents, transcripts, item names or place names at the default log level.
- A household's real inventory, photos and backups never go into git, tests or an issue. `data/` is the old prototype's data and stays off limits.

## Licensing

- Homie is MIT-licensed. Everything shipped with it must be compatible: MIT, BSD, Apache-2.0, ISC or similar.
- CC-BY-4.0 is accepted for separately downloaded model and data files only (D2), with attribution on the in-app licences screen and in `docs/TECH_STACK.md`.
- Not allowed in the app: GPL, AGPL, CC-BY-SA, non-commercial or research-only, OpenRAIL and custom licences, for code, model weights and data alike.
- Obtainium (GPL-3.0) may be recommended to users as a separate app, but never bundled.
- Data under a share-alike licence (such as ODbL) may be an optional download with attribution, and must not be bundled into the repository.
- Do not copy code from AGPL or GPL projects, even when borrowing their ideas.
- Every dependency, model and data source is listed with its licence in `docs/TECH_STACK.md`.
- The signing keystore is never committed. It lives as a protected CI secret plus offline encrypted copies.
