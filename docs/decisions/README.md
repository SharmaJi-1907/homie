# Decision records

Each file here records one decision that shaped Homie: the situation, what was decided, the evidence, and what it costs. They exist so that nobody has to guess, months later, why something is the way it is.

| No. | Decision | Status |
|---|---|---|
| [0001](0001-local-only-and-permissive-licences.md) | Everything runs at home, and only permissive licences are allowed | Accepted; amended by 0006 |
| [0002](0002-one-tree-for-places-boxes-and-items.md) | Rooms, boxes and belongings live in one tree | Accepted |
| [0003](0003-word-search-first.md) | Ordinary word search comes first; search by meaning is an optional layer | Accepted; search details updated by 0006 |
| [0004](0004-ai-suggests-in-the-background.md) | AI runs in the background and only ever suggests | Accepted; foreground only, one model job at a time, as updated by 0006 |
| [0005](0005-http-basic-mode-and-https-full-mode.md) | Plain HTTP always works; HTTPS is optional and unlocks more | Replaced by 0006 |
| [0006](0006-phone-only-android-app.md) | Homie is a phone-only Android app | Accepted |

## Writing a new one

Copy this outline into `NNNN-short-title.md`, using the next number:

```markdown
# NNNN. Title in plain words

- **Status:** Proposed | Accepted | Replaced by NNNN
- **Affects:** the docs this changes

## Context
What situation forced a choice.

## Decision
What we will do, in one or two sentences.

## Evidence
Links to sources and to the research report.

## Consequences
What gets easier, and what it costs.

## Alternatives considered
What else was possible, and why it lost.
```

A decision is never edited to say something new. If it changes, write a new record and mark the old one "Replaced by".
