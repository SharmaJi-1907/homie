# 0001. Everything runs at home, and only permissive licences are allowed

- **Status:** Accepted, 30 November 2026; amended by 0006 (network rule for a phone)
- **Affects:** [PRD.md](../PRD.md), [TECH_STACK.md](../TECH_STACK.md), [privacy and licensing rules](../../.claude/rules/privacy-and-licensing.md)

## Context

Homie holds photos of the inside of people's homes, where their documents are kept, and recordings of their voices. Commercial inventory apps keep this on company servers tied to an e-mail address, and some link it to location and advertising data. When people discussed such apps online, the objections were blunt: "It's neither open-source nor self-hosted. Pass."

Homie is also meant to be free to use, copy and build on, including by companies, so contributors and households never have to ask permission.

## Decision

1. Nothing leaves the home by default. No cloud services, API keys, accounts, analytics or remote assets. AI models run on the household's own computer.
2. Homie is released under the MIT licence. Every dependency, model and bundled data file must allow that: MIT, BSD, Apache-2.0, ISC or public domain. GPL, AGPL, non-commercial and research-only licences are not allowed, and this applies to model weights as well as code.
3. An online feature (such as looking up a barcode) may exist only if it is off by default, clearly labelled, and sends the minimum needed.

## Evidence

The research found that this rule removes a surprising number of well-known tools, and that each rejection has a permissive replacement. Details and links are in [TECH_STACK.md](../TECH_STACK.md) and the [research report](../../reports/Homie%20free%20tools%20and%20Claude%20skills.md). Examples:

| Rejected | Why | Used instead |
|---|---|---|
| Ultralytics YOLO | AGPL-3.0, which would require releasing the whole app under AGPL | Permissive open-vocabulary detectors |
| Apple MobileCLIP | Research use only | CLIP ViT-B/32 |
| PyMuPDF | AGPL-3.0 or a paid licence | pdfplumber |
| Piper text-to-speech | GPL-3.0 engine; some Hindi voices non-commercial | The browser's own speech synthesis |
| Meta MMS speech models | Non-commercial | A Whisper model fine-tuned for Hinglish, Apache-2.0 |

Most mature open-source home inventory projects (Homebox, Kept, OpenBin) are AGPL or GPL. Homie can learn from their ideas but cannot copy their code.

## Consequences

**Good**

- The privacy promise is simple and testable: run the tests with the network blocked.
- Anyone can use, change and ship Homie without legal review.

**Costs**

- Some of the best-known models are off limits, and some permissive replacements are less accurate.
- Every new dependency needs a licence check of its code and, separately, its weights. That check is a step in [CONTRIBUTING.md](../../CONTRIBUTING.md).
- Local AI is slower than cloud AI on an ordinary laptop, which shapes the whole design (see [decision 0004](0004-ai-suggests-in-the-background.md)).

## Alternatives considered

- **Optional cloud AI with the user's own key.** Rejected for the default. It is the most common pattern among similar projects, and it is exactly what Homie is meant to be the alternative to.
- **AGPL licence for Homie.** Rejected. It would allow AGPL dependencies, but would discourage the reuse Homie wants.
