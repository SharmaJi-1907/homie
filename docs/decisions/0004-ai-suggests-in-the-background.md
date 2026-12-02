# 0004. AI runs in the background and only ever suggests

- **Status:** Accepted, 30 November 2026; foreground only, one model job at a time, as updated by 0006
- **Affects:** [ARCHITECTURE.md](../ARCHITECTURE.md) sections 3, 4 and 6, [AI rules](../../.claude/rules/ai.md)

## Context

Homie runs its models on the household's own computer, usually a laptop without a graphics card. The first plan had the phone send a photo and wait for the model's answer.

## Decision

1. **A request never waits for a model.** The photo or clip is saved at once. Model work goes into a queue in SQLite and is done by one background worker inside the same process.
2. **Model output is a suggestion.** It is stored apart from the record and becomes part of it only when a person accepts or edits it. Each field remembers whether a person or a model supplied it.
3. **Asking does not need a language model.** A spoken question goes from speech recognition straight into search.

## Evidence

- **Local vision is slow without a graphics card.** Reports for tagging one photo on a CPU-only machine range from about 10 seconds to over a minute, with outliers of several minutes. With an 8 GB graphics card it is 0.6 to 3 seconds.
- **Small models make mistakes people notice.** In a study in real homes, a memory aid built on a leading cloud model gave the right location 72% of the time, and participants judged that not accurate enough. Small local models are weaker still at listing every object in a cluttered shelf.
- **Similar projects reached the same design.** Ferret processes room scans in the background, "a few minutes a photo", and applies nothing a model suggests until someone taps to confirm.

Sources are in the [research report](../../reports/Homie%20free%20tools%20and%20Claude%20skills.md).

## Consequences

**Good**

- Adding a thing takes about a second whether or not AI is on.
- A wrong guess never reaches the record unseen, which protects trust.
- The app keeps working when the model server is off; drafts wait to be named by hand.

**Costs**

- Suggestions arrive later, so the app needs a review list and a way to show progress.
- One worker means jobs queue up after a burst of photos. That is accepted: the models use every processor core anyway.
- Suggestions need their own storage and a "who supplied this" field.

## Alternatives considered

- **Wait for the model in the request.** Rejected: phones time out, and people will not stand in front of a cupboard for a minute.
- **Celery, Redis or another queue service.** Rejected: one more service for a household to install and keep running.
