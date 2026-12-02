# 0006. Homie is a phone-only Android app

- **Status:** Accepted, 30 November 2026. Replaces [0005](0005-http-basic-mode-and-https-full-mode.md). Amends [0001](0001-local-only-and-permissive-licences.md) (the network rule). Updates details of [0003](0003-word-search-first.md) and [0004](0004-ai-suggests-in-the-background.md).
- **Affects:** every doc in `docs/`, [CLAUDE.md](../../CLAUDE.md), `.claude/rules/`, [TECH_STACK.md](../TECH_STACK.md)
- **Evidence:** [phone-only research report](../../reports/Homie%20phone-only.md) and its notes in `research_notes/Homie phone-only/`

## Context

The first design put Homie on a computer or Raspberry Pi that stays on at home, with phones using it over Wi-Fi. The owner then set the real constraints for their own home:

- no server, no home computer and no cost; a laptop is used only to build the app
- two phones: the owner's and their mother's, both recent Android with 6 GB RAM or more
- at most 2 GB of storage per phone for everything
- the mother is the main user: not technical, speaks Hindi and Hinglish, wants voice and photos, not forms
- updates should arrive from GitHub, like a Play Store update

A web app served from a home computer cannot meet these. With no home computer, there is nothing to serve it from.

## Decision

1. Homie is a native Android app (Kotlin, Jetpack Compose, arm64 only) that keeps all data on the phone in SQLite (Room 3 with the bundled driver).
2. Nothing leaves the phone by default. Allowed network use is limited to:
   - update checks and downloads from the project's GitHub Releases, which the person turns on
   - model files, which the person taps to download from the same place
   - the Hindi speech pack that Android downloads during setup

   Any other online feature is off by default, labelled, and sends the minimum. Online Gemini questions are not planned (owner decision D1).
3. The home screen has two buttons, put away and ask. Speech fills in the item and the place, and nothing is saved until she confirms.
4. Speech uses Android's on-device recogniser or whisper.cpp with a Hinglish Whisper model, chosen by a test on the two phones. Search uses a phonetic key in app code across Devanagari, Hinglish and English.
5. AI is optional and comes in tiers that fit the 2 GB budget. No generative model is in the default build. ML Kit and Google Play services SDKs are not used (D3).
6. v1.0 runs on one phone (the mother's), with a data model ready for sync: UUIDs, a per-device id, a hybrid logical clock, a change log, soft deletes and content-addressed photos. Phone-to-phone sync over home Wi-Fi arrives in v1.2.
7. CC-BY-4.0 is accepted for separately downloaded model and data files, with attribution (D2).
8. Releases are signed APKs on GitHub Releases, built by GitHub Actions. The package is registered in Google's free limited-distribution developer account before verification reaches sideloaded apps (D7).
9. The Python FastAPI v0.1 is kept, frozen, in `prototype/` as a reference for the tree rules, search behaviour and tests.

## Evidence

- A PWA cannot schedule local notifications, and the microphone and installing need HTTPS on a home network. A native app needs neither a certificate nor a server.
- Gemma 4 E2B, the best permissive phone model, is 2.59 GB, more than the whole budget. The default AI tier must therefore be small.
- Android's built-in SQLite has no FTS5, and SQLite tokenizers split Devanagari words at vowel signs (measured on a laptop). Hence the phonetic key in app code.
- No sync library fits a two-phone, no-server, permissive setup, so the sync is a small hand-written change log.
- Google's developer verification for sideloaded apps starts rolling out globally in January 2027. The free limited-distribution account (no fee, up to 50 devices) covers two phones.

Details and sources are in the [report](../../reports/Homie%20phone-only.md), sections 2 to 11.

## Consequences

**Good**

- No server to buy, run or keep on. Nothing to set up on the home network.
- Voice, camera, notifications and offline use work without certificates.
- Updates reach the mother without the owner visiting, once the updater is on.

**Costs**

- The Python v0.1 code is not reused. Its ideas and tests carry over; its code does not.
- Kotlin and the Android tools are newer than most of Claude's training data, so versions must be pinned and release notes read.
- Two phones must sync with no server, and both phones need the app open to sync until the v1.3 background listener.
- Losing the signing key ends updates for good. It must be backed up twice, offline.
- Hinglish speech accuracy, memory use and heat on the real phones are unmeasured until week 0.

## Alternatives considered

- **Keep the home-computer server.** Rejected: the owner has no computer that stays on and wants no cost.
- **A PWA hosted free on GitHub Pages.** Rejected: there are no local reminders, Hindi voice in the browser is unreliable or goes to Google's servers, and sharing between phones is harder.
- **Flutter or React Native.** Rejected: a second runtime and bridge for an Android-only app, with no gain.
- **One phone acting as a server for the other.** Rejected: the other phone breaks whenever that phone is off.
