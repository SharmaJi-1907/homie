# 0003. Ordinary word search comes first; search by meaning is an optional layer

- **Status:** Accepted, 30 November 2026; search details updated by 0006
- **Affects:** [ARCHITECTURE.md](../ARCHITECTURE.md) section 5, [TECH_STACK.md](../TECH_STACK.md)

## Context

The original plan put an image-and-text embedding model and a vector index at the centre of search ("search photos by words"). Homie's users ask in English, Hindi written in Devanagari, and Hindi written in Latin letters, often mixed in one sentence.

## Decision

Search is built in layers, and each must be good on its own:

1. Word search inside SQLite: today a simple match, from v0.2 SQLite's full-text index with ranking, a second index of three-letter fragments, and a typo-tolerant matcher.
2. Aliases stored with each thing, so "chawal", "चावल" and "rice" all find it (v0.3).
3. Search by meaning and by similar photo, optional and switchable off (v0.5). Vectors are stored in SQLite and compared directly; there is no vector database.

## Evidence

- **No permissive model matches Hindi text to photos well.** English-only CLIP models score close to zero at finding images from Hindi queries. The best MIT or Apache-licensed model in OpenCLIP's multilingual table reaches 0.215. Models that do better are non-commercial.
- **The full-text index needs care with Devanagari.** With default settings, a search for दाल also matched दिल and दूल्हा, because words were split at vowel signs. A tested tokenizer setting fixes it.
- **Hinglish spellings vary, and rule-based transliteration is wrong.** Automatic conversion turned "chawal" into "चवल्". Storing the spellings people actually use, and matching with a typo-tolerant matcher, worked: 26 of 33 common Hinglish spellings matched.
- **A vector database is unnecessary at household scale.** Comparing a query with 20,000 stored vectors took about 13 to 23 milliseconds on an ordinary laptop.

Sources are in the [research report](../../reports/Homie%20free%20tools%20and%20Claude%20skills.md) and the embeddings research notes.

## Consequences

**Good**

- Search works with AI switched off, on a Raspberry Pi, and in Hindi.
- One database file. Nothing extra to install or back up.

**Costs**

- "Something warm to wear" will not find a jacket until v0.5, and only with the optional layer on.
- Aliases must be captured when things are saved, which the voice and tagging features have to do.

## Alternatives considered

- **Vector search first** (sqlite-vec or a separate vector database). Rejected: weak for Hindi, adds a dependency that is still before version 1.0, and solves a scale problem households do not have.
