# Homie on Android only: a voice-first UX for a Hindi-speaking parent, and the phone features (state as of 30 November 2026)

How to read this: version numbers, licences, sizes and API levels were read from primary pages, Maven POMs and LICENSE files on 30 Nov 2026 and are linked in section 8 as [n]. "Measured" means I measured it for these notes (file sizes from Maven Central, bytes per pixel from a small image test). "Estimate" means my arithmetic or judgement, not a published number. Where I only saw a search-result summary of a paper and not the paper itself, the table says "abstract/summary only". Hindi button labels and the Hindi seed vocabulary are my own proposals, written from general knowledge, and must be tested with the mother (section 7).

---

## 1. Bottom line

1. **The screen decides the intent, the grammar only fills slots.** Home has two giant buttons, "रख दिया / Rakh diya" (put away) and "कहाँ है? / Kahan hai?" (ask). Because she picks the mode with a tap, Homie never has to guess put-away versus ask from speech, which removes the hardest part of Hinglish understanding. A rule parser then only has to find an item and a place chain inside one sentence.
2. **No LLM is needed for v1.** A small rule parser (about 60 closed-class words and 8 to 10 sentence shapes) plus fuzzy matching against the household's own items and places is enough, because the vocabulary is small and known. I found no permissively licensed Hinglish intent parser or dataset to reuse (section 4), so write one in Kotlin and build a test set from the family's own sentences.
3. **Confirm with one card, not a form.** After speaking, show one card: photo, item, place as a path, read aloud once, with two huge buttons "हाँ, ठीक है" and "नहीं". Lab work found that a single final confirmation is preferred when recognition is right and explicit confirmation when it is wrong [8]; so use one card normally and show 2 to 3 alternative tiles when confidence is low. Never write to the database before she taps Yes. Add a 10-second "Galat? Wapas" undo.
4. **Speech recognition: use the phone's own on-device recogniser, and never the default one.** `SpeechRecognizer.createSpeechRecognizer()` "is likely to stream audio to remote servers" [10]. To keep "nothing leaves the phone", call `createOnDeviceSpeechRecognizer()` (API 31+) with `EXTRA_PREFER_OFFLINE`, check `isOnDeviceRecognitionAvailable()` first and fall back to typing if it is false [10][11]. Feed the household's own item and place names as `EXTRA_BIASING_STRINGS` (API 33) [11]. Treat the transcript as a suggestion: one test of this exact setup with a Hindi-speaking mother produced a confident wrong word ("dizzy" came out as "डीसी") [12].
5. **Do not use ML Kit in the shipped app.** Even the on-device ML Kit APIs contact Google servers for metrics and the bundled barcode artifact is under "ML Kit Terms of Service", not an open licence [17][18][33]. Use **zxing-cpp Android 3.2.0 (Apache-2.0)** if barcodes are wanted; I measured it at 1.9 MB as an AAR, 833 KB for the arm64 library, and 16 KB page aligned [19].
6. **Photos: WebP lossy at 1024 px on the long side, plus a small thumbnail.** Estimate: about 125 KB per photo, so 3,000 items fit in about 400 MB, half of the 800 MB budget (section 5). `Bitmap.compress(WEBP_LOSSY)` needs no library (API 30+) [31]. Skip AVIF in v1.
7. **Use the system camera app for photos** (an `ACTION_IMAGE_CAPTURE` intent). Android's own guidance is to omit the CAMERA permission in that case [21]. It gives her the camera she already knows, saves a permission prompt, and avoids shipping CameraX (Apache-2.0, 1.7.0, released 18 Nov 2026 [20]) until live barcode scanning is added.
8. **Expiry alerts: one daily WorkManager job plus an in-app list as the source of truth.** WorkManager survives reboots and respects Doze [23]; exact alarms are not needed and a fresh install does not get `SCHEDULE_EXACT_ALARM` [22]. Phone makers' battery managers can still kill background work [25], so never rely on the notification alone.
9. **Do not depend on Google Assistant, Gemini or App Actions to launch Homie.** Assistant is being replaced by Gemini on Android phones from September 2026 [29]; App Actions shortcut files are ingested via a Google Play upload [29]; AppFunctions (Android 16+) was still in private preview with trusted testers as of May 2026 [28]. Use a plain home-screen icon and, later, a home-screen widget. Skip Quick Settings tiles: Google's own guidance says not to use tiles to launch an app [26].
10. **Keep out of v1:** AI photo recognition, barcode scanning, expiry notifications, widgets, syncing between the two phones, accounts, search by meaning, and any settings screen she can reach by accident. The v1 core loop is: put away (photo + voice), ask (voice), keep it true (still here / moved).
11. **Two things outside the UX that will hurt more than any UX mistake:** Android's Auto Backup saves only 25 MB per app, so photos are not backed up [44]; and from 2027 (September 2026 in four other countries) Android will require developer registration to install apps on certified devices, with a free "limited distribution" account for up to 20 devices [45].

---

## 2. Evidence on designing for older and low-literacy Hindi speakers

Strength key: **High** = peer-reviewed or official documentation, directly applicable. **Medium** = peer-reviewed but small, old, or from a different language/country. **Low** = preprint, vendor-run, anecdote, or only a summary seen. Most research on older people and voice assistants is not Indian, and most Indian research is not about older people, so no row is a complete match. Nothing found was a study of a household-inventory app.

| # | Finding | Source | Strength and caveats |
|---|---|---|---|
| E1 | Text interfaces were unusable by first-time low-literacy users: in mobile banking "not a single low-literacy user was able to complete tasks in existing text-based UIs". Task completion was highest with a graphical interface; people who understood the spoken dialog system used it faster. Design recommendations: graphical cues, voice annotation, local language support in text and audio, minimise hierarchy, avoid non-numeric text input, avoid menus that need scrolling, avoid soft keys | Medhi et al., ACM ToCHI 2011 [1] | Medium. Ethnography of 90 low-literacy subjects in India, Kenya, the Philippines and South Africa; quantitative tests with 58 low-literacy users in southern India and 13 literate novices in northern India. Partly funded by the MIT Public Service Center. 2011, feature phones, not smartphones, not older adults. The principles still match Android's current guidance |
| E2 | Voice-first conversational prototype vs a government form app, 15 low-income participants: average 49 s vs 118 s for the first task; 6 of 15 could not use the form app at all (no Telugu support); only 2 of 9 who could finished it unaided. Problems in the voice app: users were unsure whether it was listening (no clear feedback), and the offline text-to-speech lacked Indian prosody. Users liked a text transcript shown beside the spoken answer | Chaitra et al., HCI-NLP workshop 2025 [3] | Low to Medium. I read the paper. Telugu speakers, two different apps (so the comparison is confounded), 15 people, workshop paper. The two practical lessons (show a clear "listening" state; show text with speech) are specific and cheap |
| E3 | When a Hindi voice agent received real-speech transcripts instead of reference ones, form completion dropped by up to about 41 points; deterministic, rule-based validation and flow control recovered many extraction errors | FormBharo, arXiv 2608.06027, Aug 2026 [4] | Low. Preprint, abstract read. A phone-call agent for Hindi-speaking mothers (pilot with an NGO), uses cloud LLMs. Supports "rules plus validation beat free-form" and "never trust a raw transcript" |
| E4 | Older adults with low technology use found a voice interface (Amazon Echo Dot, 3 weeks, 7 homes) easier than traditional computing devices; reminders turned out to be hard | Pradhan, Lazar, Findlater, ACM ToCHI 2020 [5] | Medium. Peer-reviewed, award-winning, but 7 US participants; abstract/summary only |
| E5 | Month-long in-home study of 15 older adults' voice assistant errors: conversation breakdowns were mainly about understanding intent and taking the right action; speech recognition errors were less frequent than other error types | Situated Understanding of Errors..., arXiv 2403.02421, 2024 [6] | Low to Medium. Preprint, abstract read, the "less frequent" detail is from a search summary. US homes, English, smart speakers |
| E6 | Explicit confirmation is preferred when an error has occurred; a final (single) confirmation with fewer turns is preferred when there is no error. Confirmation strategy is often chosen from recogniser confidence | Sagawa, Mitamura, Nyberg, Interspeech 2004 [8] | Low to Medium. Summary only; a dialog-system lab study, not India. Used here for one design rule: one confirmation card normally, alternatives when confidence is low |
| E7 | A "memory aid" that answers "where is my phone?" by voice was right 72% of the time and participants called that not accurate enough | MemPal, IUI 2025, as cited in PRD.md and the earlier research note [48] | Medium. 15 older adults aged 62 to 96. Reason to show photo and age on every answer and to let her say "not here" in one tap |
| E8 | Google's Bolo / Read Along: a Hindi (and English) reading tutor whose speech analysis runs on the device so it works offline and sends no voice to Google servers. In a pilot in 200 villages of Unnao, UP, 920 children had the app and 600 were controls; Google reports 64% of the app group improved in reading in 3 months | Google pilot findings PDF and blog [7] | Low to Medium for the learning claim (Google ran it, ASER Centre assessed, Google itself calls it a limited pilot and invites third-party tests). It is good evidence that on-device Hindi speech on ordinary Android phones can work offline. It tells us nothing about older adults |
| E9 | On-device Hindi recognition from a real mother: English words inside Hindi sentences came back transliterated into Devanagari ("walk" correct); "dizzy" came back as "डीसी" (reads as the letters D-C, plausible but wrong); turning on language switching with hi-IN and en-IN allowed fixed it; the app crashed on a OnePlus 9R until it checked whether on-device recognition was available | Hackernoon write-up of the CareVocal project, 2 Oct 2026 [12] | Low. One builder, one speaker (the builder's mother), no counts. It is the same setup as ours, so treat it as a warning list, not as a measurement |
| E10 | Spelling variation after transliteration inflates word error rate for code-switched Indic speech and makes models harder to compare; their transliteration-based method improved results by up to 10% relative on Google Voice Search data | Emond, Ramabhadran, Moreno, IEEE SLT 2018 [37] | Medium. Google Research, abstract only. Reason to compare words after normalisation, not as exact strings |
| E11 | Code-switched Hinglish speech is hard for general recognisers: a 2025 corpus paper reports Whisper and Google multilingual models struggle with spontaneous code-switching; the PRD already cites a 30 to 50% relative rise in error rate | HiACC corpus paper [39]; PRD.md [48] | Low to Medium. The HiACC data is CC BY-NC, so it cannot be used in Homie |
| E12 | Vosk's small Hindi model (42 MB, Apache-2.0) scores 20.89% and 24.72% word error rate on two Hindi challenge sets (IITM, MUCS); the big model scores 13 to 15% but is 1.5 GB | Vosk model list [15] | Medium. Published by the Vosk author, read speech, not Hinglish, not household nouns. Real conversational speech will be worse |
| E13 | Android's accessibility guidance: touch targets at least 48 x 48 dp (about 9 mm physical size), separated by at least 8 dp; text sizes in sp so the phone's font-size setting applies; do not fix heights that clip scaled text | Google Accessibility Help and Android developer guide [9] | High as guidance. Not specific to older users; for a 70-year-old with larger fingers or a tremor, 48 dp is a minimum, so I propose 72 dp or more for the main buttons (estimate, to be tested) |
| E14 | On Android 13+ notifications are off for a new install until the app asks at runtime; the system recommends asking in context, for example after the user taps an "alert bell"; if she taps "Don't allow", no notifications at all | Android notification-permission guide [24] | High. Reason to ask for it only when she first sets an expiry date |
| E15 | Android 17 adds a strict memory limit for bitmaps in widget updates (apps targeting API 37); no new alarm or notification restrictions that affect expiry reminders were found on the Android 17 behaviour pages | Android 17 behaviour changes [27] | High for what it says. I searched the page text for alarm, notification and job terms; absence is not proof |

What the evidence does not tell us: whether an older Hindi speaker prefers hearing a read-back or reading it, whether ✔/✘ icons or the words "हाँ/नहीं" are understood faster, and how well an on-device recogniser handles her particular voice and house vocabulary. Those go to section 7.

---

## 3. Recommended screens and flows for v1

### 3.1 Principles taken from the evidence

- Words, icons and voice together on every control (E1): an icon, the label in Devanagari under it, and the label spoken when long-pressed. Colour is never the only signal.
- No typing, no scrolling lists as the main path, no deep menus (E1). Typing exists only as a small "likh kar batao" fallback.
- Big targets: main buttons 72 dp or taller and the full width of the screen; all other targets at least 56 dp with 16 dp gaps (E13, estimate). Text in sp, layouts that grow with the font setting (E13).
- Show clearly when the phone is listening: large animated mic, a short beep at start and stop, and the live transcript on screen (E2).
- Always show the text of what is spoken aloud (E2).
- Every answer shows photo, place and age ("3 din pehle"), because one wrong answer in four destroys trust (E7).
- Nothing is saved until she taps the Yes button; undo for 10 seconds afterwards (E3, E6).
- Speech engine failure is never a dead end: the same screen offers "Phir se boliye" and "Likh kar batao" (E9).

### 3.2 Screens (wireframe-level)

There are seven screens. She normally sees three: Home, Put away, Ask.

**S1 Home** (two halves, no scrolling, no menu bar)
```
+------------------------------------------+
|                                          |
|   [camera+mic icon]                      |
|        रख दिया                           |   top half, green-tinted, 50% of height
|     (Rakh diya)                          |
|------------------------------------------|
|   [magnifier+mic icon]                   |
|        कहाँ है?                          |   bottom half, blue-tinted, 40% of height
|     (Kahan hai?)                         |
|------------------------------------------|
|  [bell icon] ध्यान दें  (3)               |   thin strip, 10%: only shown if something needs attention
+------------------------------------------+
```
- A long press on the title area (3 seconds) opens Settings (owner only). Nothing else.
- Tapping a half starts the flow immediately; the mic is armed as soon as the next screen appears.

**S2 Put away (3 steps on one screen that changes in place)**
1. *Photo (optional, but offered first)*: opens the phone's own camera. After the shot, a thumbnail and the prompt "अब बोलिए: क्या रखा, कहाँ रखा?" ("Ab boliye: kya rakha, kahan rakha?"). A grey "बिना फोटो" ("Bina photo") skip button, 56 dp.
2. *Speak*: big pulsing mic, live transcript text, "रुकिए" ("Rukiye"/Stop). Silence ends the recording; a "फिर से बोलिए" button is always visible. Example she may say: "maine charger bedroom ki drawer mein rakha hai".
3. *Confirm card* (S3).

**S3 Confirm card** (shared by put-away and moves)
```
+------------------------------------------+
| [photo thumbnail 96dp]  चार्जर           |   item name, 28sp bold
|                                          |
|  बेडरूम  >  दराज़                        |   place as chips; tap a chip to change it
|                                          |
|  (spoken once: "चार्जर, बेडरूम की दराज़")  |
|                                          |
| [ ✔ हाँ, ठीक है ]      [ ✘ नहीं ]        |   each 72dp tall, 48% width, green and red + icon + word
+------------------------------------------+
```
- If she taps "नहीं": the card turns into "क्या गलत है?" with two buttons, "नाम" and "जगह" ("Naam" / "Jagah"), each opening a voice re-take ("phir se boliye") with the other slot kept. Tapping a place chip opens the place picker (S6).
- If recognition confidence is low or two places match: replace the single path by 2 to 3 tiles ("Bedroom > Drawer", "Bedroom > Almirah > Drawer") plus "कोई और" ("Koi aur"); she taps one.
- If a place was not known: show "नई जगह: बेडरूम > दराज़ बनाएं?" with a "हाँ, बनाओ" button. New places are never created silently.
- After "हाँ": a toast with "रख दिया ✔  [गलत? वापस]" for 10 seconds.

**S4 Ask**
1. Big mic, "बोलिए: क्या ढूँढना है?" ("Boliye: kya dhundhna hai?"). Examples she may say: "mera blue jacket kaha hai", "चावल कहाँ रखा है".
2. *Answer card*:
```
+------------------------------------------+
| [photo of the item or its box, large]    |
| नीला जैकेट                               |
| बेडरूम  >  अलमारी  >  ऊपर वाला खाना        |
| 3 दिन पहले रखा                            |   or "पक्का नहीं - पुरानी जानकारी" when stale
|                                          |
| [ ✔ मिल गया ]      [ ✘ यहाँ नहीं है ]    |
+------------------------------------------+
```
- "मिल गया" counts as "still here" (refreshes the date). "यहाँ नहीं है" goes straight to S2 step 2 with the item pre-filled ("अब कहाँ रखा है?").
- Several matches: show up to 3 compact cards with photos; she taps one. No match: "नहीं मिला. फिर से बोलिए या नज़दीकी चीज़ें देखिए" and show the 3 nearest items with photos.
- The answer is read aloud once, and the text is always on screen (E2).

**S5 Needs attention ("ध्यान दें")** (only a list; no notifications in v1)
- One item per row: photo, name, place, reason ("जल्दी खराब होगा: 5 दिन" or "30 दिन से देखा नहीं"), and two buttons: "अभी भी यहीं है" and "खत्म हो गया". Groceries with expiry first.

**S6 Place picker** (used when a chip is tapped or a place is new)
- A grid of big tiles, each with an icon (room, cupboard, shelf, box, bag) and the name, one level at a time, a "पीछे" ("Peeche") back button, "नई जगह" tile, and a mic button "बोलकर चुनिए". No more than 6 tiles visible at once with larger text; the 7th tile onwards scrolls (the only scrolling in the app).

**S7 Settings (owner only, hidden)**: backup/export to a file, "read aloud" on/off, language of labels (Hindi, Hinglish, English), download Hindi speech pack check, storage used out of 2 GB, add the home screen icon. She never needs this.

### 3.3 Keep it true (without a new screen)

- Every answer has "मिल गया" (still here) and "यहाँ नहीं है" (not here).
- Moving = another put-away; Homie recognises that "charger" already exists and updates its place instead of creating a duplicate, shown on the confirm card as "चार्जर: बेडरूम दराज़ से रसोई की दराज़ में" ("from ... to ...").
- Items not seen or confirmed for a long time are marked "पुरानी जानकारी" in answers and listed in S5. Suggested thresholds are in the PRD (six months for stored things, one month for things in daily use) [48]; adjust after use.

### 3.4 Button labels in three languages (all proposals, to be read aloud to the mother and revised)

| Function | Hindi (Devanagari) | Hinglish (Roman) | English |
|---|---|---|---|
| Put away (home button) | रख दिया | Rakh diya | I put it away |
| Ask (home button) | कहाँ है? | Kahan hai? | Where is it? |
| Needs attention strip | ध्यान दें | Dhyan dein | Needs attention |
| Speak prompt | बोलिए | Boliye | Speak |
| Listening state | सुन रहे हैं... | Sun rahe hain... | Listening... |
| Stop | रुकिए | Rukiye | Stop |
| Take photo | फोटो खींचिए | Photo kheenchiye | Take a photo |
| Skip photo | बिना फोटो | Bina photo | No photo |
| Yes, correct | हाँ, ठीक है | Haan, theek hai | Yes, correct |
| No | नहीं | Nahi | No |
| What is wrong? | क्या गलत है? | Kya galat hai? | What is wrong? |
| Name / place | नाम / जगह | Naam / Jagah | Name / Place |
| Say again | फिर से बोलिए | Phir se boliye | Say it again |
| Type instead | लिखकर बताइए | Likh kar bataiye | Type instead |
| New place | नई जगह | Nayi jagah | New place |
| Create this place? | यह जगह बनाएं? | Yeh jagah banayen? | Create this place? |
| Back | पीछे | Peeche | Back |
| Found it (still here) | मिल गया | Mil gaya | Found it |
| Not here | यहाँ नहीं है | Yahan nahi hai | Not here |
| Still here | अभी भी यहीं है | Abhi bhi yahin hai | Still here |
| Used up / finished | खत्म हो गया | Khatam ho gaya | Finished |
| Put there 3 days ago | 3 दिन पहले रखा | 3 din pehle rakha | Put there 3 days ago |
| Old information | पक्का नहीं, पुरानी जानकारी | Pakka nahi, purani jaankari | Not sure, old information |
| Undo | गलत? वापस | Galat? Wapas | Wrong? Undo |
| Not found | नहीं मिला | Nahi mila | Not found |
| Nearest items | मिलती-जुलती चीज़ें | Milti-julti cheezein | Similar items |
| Expires soon (n days) | जल्दी खराब होगा: n दिन | Jaldi kharab hoga: n din | Expires in n days |
| Settings | सेटिंग | Setting | Settings |
| Backup | बैकअप | Backup | Backup |

Notes: (1) the two home buttons deliberately copy the phrases she already says ("rakh diya", "kahan hai") rather than describing features. (2) Gender: avoid first-person phrases such as "मैं सुन रहा/रही हूँ"; the plural-polite "सुन रहे हैं" avoids choosing. (3) Show one language at a time (Hindi default); never three at once.

### 3.5 Error recovery rules

| Situation | What she sees and hears |
|---|---|
| Microphone permission denied | Big text "बोलने के लिए माइक की अनुमति चाहिए" with one button that opens the system dialog again; a "लिखकर बताइए" fallback works immediately |
| `isOnDeviceRecognitionAvailable()` is false, or Hindi pack missing (`ERROR_LANGUAGE_UNAVAILABLE`) | Hide the mic; show the typing field plus place tiles; owner sees a settings hint to download the offline Hindi pack [10] |
| No speech heard (`ERROR_SPEECH_TIMEOUT`) | "कुछ सुनाई नहीं दिया. फिर से बोलिए" with the mic ready |
| Nothing matched (`ERROR_NO_MATCH`) or the parser found no item | Show the transcript and ask "क्या यह सही है?"; offer to type; never loop more than twice, then show the typing field |
| Two or more places match | Tiles, not a question |
| She taps "नहीं" three times in a row | Switch to the place picker with tiles and typing; stop using voice for this item |

---

## 4. Hinglish intent rules and matching

### 4.1 What I found about tools

I found no library or dataset that does Hinglish intent parsing for a household-inventory task and is permissively licensed. What exists:

| Resource | What it is | Licence | Use in Homie |
|---|---|---|---|
| Own Kotlin rules (this section) | About 60 closed-class words, 8 to 10 sentence shapes, a phonetic key and a weighted edit distance | MIT (ours) | **Use.** Small enough to write, test and review by hand |
| dhvani 0.2.5 (PyPI; repo Kkoundinyaa/dhwani) [35] | Python package that maps romanised-Hindi spelling variants ("bahut/bohot/boht") to one form through IPA; 1,072,153 lexicon entries; wheel 10.1 MB measured | MIT (PyPI metadata and repo LICENSE file) | **Do not ship.** Python only, no accuracy benchmark, 0 stars, one maintainer. Its lexicon was built from sources (Hindi Wikipedia, parallel corpora) whose own licences I did not check and which may be share-alike or non-commercial; do not bundle the data without checking. Useful only as an idea, or at build time to propose spelling-variant lists |
| IndicXlit (AI4Bharat) [36] | Transliteration models and tools | Code: MIT (LICENSE file read). Models and data: licences not checked | Too heavy for v1 on a phone; model size not checked |
| Aksharantar (AI4Bharat) [36] | Transliteration pairs for 20+ Indic languages | Dataset card says manually collected data is CC-BY, mined data CC0 (summary seen, not the card itself) | Possible build-time source for spelling-variant lists with attribution. Check the card before use |
| Android ICU `Transliterator` [41] | Platform transliteration (Devanagari-Latin IDs exist in ICU) | ICU licence (permissive) | API 29+; available IDs "unstable across Android releases and devices". It follows a fixed romanisation scheme, not the loose way people type Hinglish, so it is for display at best, not matching. Not tested by me |
| Apache Commons Text [43] | Levenshtein and Jaro-Winkler | Apache-2.0 | Optional; the algorithms are about 40 lines to write yourself and avoid a dependency |
| Vosk small Hindi model (Vosk API Apache-2.0, model Apache-2.0) [15] | Offline recogniser, 42 MB, 20.9% and 24.7% WER on read Hindi | Apache-2.0 | Fallback only if the phone's own recogniser lacks offline Hindi. Hindi, not Hinglish. Android integration size not measured |
| sherpa-onnx [47] | Runtime for offline speech models | Apache-2.0 (LICENSE file read); individual model licences vary | Not evaluated; flagged as the alternative runtime |
| HiACC corpus [39] | Hinglish speech corpus | CC BY-NC 4.0 | **Not allowed** (non-commercial) |
| Hinglish-TOP (about 10k human-annotated code-switched utterances; seen in a search summary only) | Semantic parsing benchmark | Not checked | Not usable until licence is checked; also not about household items |

So the test set must be built from the family's own sentences (section 7).

### 4.2 Design: two steps, rules first

1. **Normalise** the transcript: Unicode NFC, lower case, strip punctuation, collapse whitespace. Recognisers can return Devanagari, Roman or a mix in one sentence, including English words written in Devanagari [12]. Convert Devanagari to a Roman phonetic key with a lookup table (one row per consonant, matras and nukta dropped, "ज़/फ़/ड़" mapped to j/p/r) so that "चार्जर" and "charger" land near each other.
2. **Fill slots** with sentence shapes and a known vocabulary, then **match** to existing items and places with a weighted edit distance.

Because the button decides the intent (bottom line 1), the parser has two small jobs: PUT (needs item, place chain) and ASK (needs item, optional place hint).

### 4.3 Closed-class words (explicit alias lists; this is where spelling variants are handled)

Roman variants are written with the usual loose spellings; also include the Devanagari forms. These lists are my authored proposals for testing, not taken from a source.

| Role | Variants to accept |
|---|---|
| WHERE | kaha, kahan, kahaan, kahaa, kahā, kidhar, kidar, kidhr, kis jagah, kis taraf, कहाँ, कहां, कहा (only inside an ASK sentence), किधर, किस जगह, where, whr |
| PUT (verb) | rakha, rakhaa, rakhi, rakhe, rakh diya, rakh di, rakh diye, rakh dia, rakhdiya, rakh dena, rakh do, daal diya, dal diya, daal di, dala, rakhta/rakhti/rakhte (habit), padi hai, pada hai, padhi hai, रखा, रखी, रखे, रख दिया, रख दी, डाल दिया, डाल दी, पड़ा है, पड़ी है, put, kept, keep, placed |
| IN or ON (postposition) | mein, me, men, main (only as postposition after a place word), mai, andar, ke andar, ke ander, में, अंदर, के अंदर; par, pe, upar, ऊपर, पर; neeche, niche, नीचे; ke paas, पास; in, on, inside, under |
| Object marker | ko, को |
| Possessive chain between places | ka, ki, ke, का, की, के, "wali", "wala", "wale", वाली, वाला, वाले ("upar wali shelf") |
| Owner and filler words (drop) | mera, meri, mere, apna, apni, hamara, maine, humne, maine, main (as "I"), mai, ne, mujhe, zara, please, plz, hai, hain, hu, hoon, tha, thi, kya, ye, yeh, woh, wo, the, a, my, is, are, of, मैंने, मेरा, मेरी, मेरे, है, हैं, था, थी, क्या, यह, वह |
| ASK frames | "X kahan hai", "X kidhar hai", "X kahan rakha hai", "X kahan gaya/gayi", "mera X kahan hai", "where is X", "where did I put X", "find X", "X dhundo / dhoondo / khojo / dhoondh do", "X nahi mil raha / rahi", "X कहाँ रखा है", "X ढूँढो" |
| YES | haan, han, haa, ha ji, haanji, ji, ji haan, theek, theek hai, sahi, bilkul, ok, okay, yes, हाँ, जी, ठीक है, सही, बिल्कुल |
| NO | nahi, nahin, nahi hai, na, galat, no, नहीं, ना, गलत |

Ordering rule for confirmation words: if any NO word is present, answer is NO ("theek nahi hai" contains both), otherwise YES. Do not rely on voice for Yes/No in v1; buttons are the main path and voice is a convenience.

Adjective endings follow gender and number: neela/neeli/neele, kala/kali/kale, hara/hari/hare, lal, peela/peeli/peele. Strip the final a/i/e from colour and size words before comparing.

### 4.4 Sentence shapes for PUT (Rakh diya screen)

Notation: `ITEM` = 1 to 4 words, `P1 P2 P3` = place words, `ka|ki|ke` = possessive link, `POST` = mein/par/andar/upar and their variants, `V` = a PUT verb or empty.

| # | Shape | Example (from the brief and common variants) |
|---|---|---|
| P1 | [maine] ITEM [ko] P1 [ka/ki/ke P2 ...] POST V | "maine charger bedroom ki drawer mein rakha hai" |
| P2 | ITEM [ko] PLACE-CHAIN POST V | "blue jacket ko almirah mein rakh diya" |
| P3 | ITEM PLACE-CHAIN POST hai | "charger drawer mein hai" |
| P4 | PLACE-CHAIN POST ITEM hai/rakha hai | "almirah ke upar wale khane mein jacket rakhi hai" (place first; decide which side of POST is the place by vocabulary lookup) |
| P5 | ITEM V [PLACE-CHAIN POST] | "charger rakh diya bedroom ki drawer mein" |
| P6 | English: put/keep/kept ITEM in/on PLACE | "put my charger in the bedroom drawer", "charger is in the kitchen drawer" |
| P7 | Devanagari | "मैंने चावल रसोई के डिब्बे में रखा है" |
| P8 | Bare item and place without words | "charger bedroom drawer" |

Place-chain order: Hindi puts the outer place first and uses ka/ki/ke ("bedroom ki drawer"); English puts the inner first ("drawer in the bedroom"). Accept both; resolve by looking up each place word in the existing tree (outer to inner) and reordering if the tree says the inner place is a parent.

Algorithm (design, not tested):
1. Tokenise, drop filler words, tag closed-class words.
2. If a POST word occurs: tokens to its left and right are the two candidate groups. The group containing a known place word (existing places, or the seed list: kamra/room, bedroom, rasoi/kitchen, almirah/alamari/cupboard, drawer/daraz, shelf/patti/rack/khana, box/dabba/peti/trunk, bag/thaila/jhola, fridge, table/mez, bed/palang, pooja ghar, storeroom) is the place chain; the other is the item. If both or neither contain place words, prefer the shape "ITEM [ko] PLACE POST".
3. Split the place group on ka/ki/ke into a chain.
4. Everything left of the object marker or before the first place word is the item; strip colour words into a `colour` attribute (kept as a tag for search).
5. Output `{item, colour?, place_chain[], confidence}`.

### 4.5 Sentence shapes for ASK (Kahan hai screen)

| # | Shape | Example |
|---|---|---|
| A1 | [mera] ITEM WHERE [hai] | "mera blue jacket kaha hai", "charger kahan hai" |
| A2 | WHERE [hai] [mera] ITEM | "kahan hai mera charger" |
| A3 | ITEM kahan rakha hai / gaya / gayi | "chawal kahan rakha hai", "चावल कहाँ रखा है" |
| A4 | where (is / did I put) ITEM | "where is my charger", "where did I keep the rice" |
| A5 | ITEM nahi mil raha/rahi | "charger nahi mil raha" |
| A6 | dhundo / find / dhoondo ITEM | "charger dhundo" |
| A7 | bare noun | "charger" (the screen already says ask) |

Algorithm: drop all closed-class words, keep the rest as the item query (colour words become an attribute). No place needed; if a place word is present ("kitchen mein salt kahan hai"), use it only as a ranking hint.

### 4.6 Matching items and places

Both items and places are matched on a phonetic key plus a weighted edit distance. This is my design, not a published method; its parameters need tuning on the family's recordings.

1. **Key**: lower case; "aa/ee/oo/ii/uu" to single vowels; "ai/au/ei" to "e/o/e"; aspirates unaspirated (bh→b, dh→d, kh→k, gh→g, th→t, ph→p, ch stays); "w"→"v"; "z"→"j"; "q/c(k)"→"k"; "x"→"ks"; "y"→"i"; drop vowels after the first letter; Devanagari goes through the lookup table into the same key space.
2. **Distance**: Levenshtein on keys where confusable pairs cost 0.5 instead of 1 (j~g, s~sh, t~d, k~g, b~v, n~m). Example: "charger" gives key crgr, "चार्जर" gives crjr, distance 0.5.
3. **Item score** per candidate = best token-set similarity of the query tokens against the item's name, its aliases (Roman and Devanagari spellings she has used before) and its colour tags, plus a small bonus for recently touched items. Accept automatically only if score is at least 0.85 and the margin over the second candidate is at least 0.10; otherwise show up to three tiles with photos.
4. **Place chain resolution**: match each word to children of the previous node; accept partial paths ("drawer" alone) if exactly one place has that name; if several (drawers in bedroom and kitchen) show tiles. A new word creates nothing until she taps "हाँ, बनाओ".
5. **Bias the recogniser** with the household's current names: pass item and place names (Roman and Devanagari) as `EXTRA_BIASING_STRINGS` (API 33) [11]. Whether the recogniser honours it depends on the implementation [11]; test.
6. **Use all recogniser hypotheses**: `RESULTS_RECOGNITION` returns an ordered list and optional `CONFIDENCE_SCORES` [10]. Run the parser on each and choose the hypothesis whose slots match the household vocabulary best, rather than only the first string.
7. **Language switching**: on Android 14+ the recogniser can switch between listed languages with `EXTRA_ENABLE_LANGUAGE_SWITCH` and `EXTRA_LANGUAGE_SWITCH_ALLOWED_LANGUAGES` [10][11]. The one real-world write-up I found says hi-IN plus en-IN switching fixed an English word inside Hindi speech [12]. Make the language setting hi-IN with en-IN allowed, and test against plain hi-IN.
8. **Search index**: for 1,000 to 3,000 items a linear scan over normalised keys is fast enough; SQLite FTS is optional. If FTS5 is wanted, note that a library bundling a newer SQLite exists (requery/sqlite-android, Apache-2.0) but I could not confirm its build includes FTS5 [42]; check before choosing it.

Success measure (proposal): on at least 100 recorded family sentences, the correct item and place appear in the first confirm card at least 8 times in 10, and the correct item is in the top 3 at least 9 times in 10, matching the PRD target for search [48]. Write these as automated tests on transcripts, separate from the recogniser tests.

### 4.7 Words she says that have two meanings

"kaha" is both "where" (short for kahan) and "said"; "main/mai/me" is "I", "in", or English "me"; "mein" and "men" are both "in". Resolve by position: after a place word, it is a postposition; before a verb, it is the subject. Having the screen decide the intent removes the worst clash (a PUT sentence containing "kaha").

---

## 5. Phone features compared

Sizes marked "measured" are from files I downloaded on 30 Nov 2026; "doc" means the figure is from the vendor page; "estimate" is mine.

| Feature | Option | Version | Licence | Size | Works offline | Sends data |
|---|---|---|---|---|---|---|
| Photo capture | System camera via `ACTION_IMAGE_CAPTURE` [21] | Platform | Platform | 0 | Yes | No. No CAMERA permission needed if the app does not use the camera itself [21]. Result quality and orientation vary by camera app |
| Photo capture | CameraX [20] | 1.7.0 (18 Nov 2026); minSdk 23 | Apache-2.0 (POM read) | Not measured | Yes | No. Needed only for in-app live preview or barcode scanning |
| Barcode | zxing-cpp Android wrapper [19] | 3.2.0 on Maven Central | Apache-2.0 (POM and repo) | AAR 1.93 MB; arm64 .so 833 KB; armeabi-v7a 637 KB; x86 937 KB; x86_64 903 KB (measured). All four libraries are aligned to 16 KB pages (0x4000, measured) | Yes | No. Accepts a CameraX `ImageProxy` directly (README example) |
| Barcode | ZXing core + ZXing Android Embedded [19] | 4.3.0 (last release 25 Oct 2021); core 3.5.4 (Nov 2025) | Apache-2.0 (POM and repo LICENSE) | AAR 152 KB (measured) | Yes | No. Embedded wrapper has not had a release for five years |
| Barcode | ML Kit bundled (`com.google.mlkit:barcode-scanning`) [16][33] | 17.3.0 | "ML Kit Terms of Service" (POM) | Doc says about 2.4 MB added; the AAR I downloaded is 9.9 MB (all ABIs, before app-bundle splitting) | Yes, no download | ML Kit "sends performance and utilization metrics" and contacts Google servers for bug fixes and updated models, even though images are processed on device [17][18] |
| Barcode | ML Kit unbundled (`play-services-mlkit-barcode-scanning`) [16] | 18.3.1 | ML Kit terms plus Play services terms | About 200 KB (doc) | Only after Play services downloads the model on first use; "requests made before the download has completed produce no results" [16] | Same telemetry as above, plus Play services |
| Speech to text | System `SpeechRecognizer` on-device [10] | `createOnDeviceSpeechRecognizer` API 31+; `checkRecognitionSupport` and `triggerModelDownload` API 33; language detection and switching API 34 | Platform; the recogniser itself is a system app, not shipped by us | 0 in our APK; offline language packs are downloaded by the phone | Yes, if the Hindi pack is installed; otherwise `ERROR_LANGUAGE_UNAVAILABLE` [10] | The default `createSpeechRecognizer()` "is likely to stream audio to remote servers" [10]; the on-device factory does not |
| Speech to text | ML Kit GenAI Speech Recognition [13] | 1.0.0-alpha2; "offered in alpha, no SLA or deprecation policy" | ML Kit terms | Basic: platform models; Advanced: Gemini Nano | Basic: on-device; hi-IN is "beta" in both modes ("slightly higher word error rate"). Advanced needs Pixel 10/11, Galaxy S26-class and some Snapdragon/Dimensity chips only | ML Kit telemetry [17] |
| Speech to text | Vosk small Hindi [15] | model 0.22 | Apache-2.0 | 42 MB model; Android library not measured | Yes | No |
| Text to speech | Android platform `TextToSpeech` with the phone's Google engine | Platform | Platform | 0 in our APK; voice data may need a download per locale (reported on a Qt forum; not official) | Yes if the hi-IN voice is installed | Not shipped by us; voice quality of offline engines lacked Indian prosody in one study [3] |
| Text to speech | ML Kit GenAI Text to Speech [14] | 1.0.0-alpha1 (alpha); lists hi-IN | ML Kit terms | Voice model downloaded | Yes after download | Restricted device list (Pixel 8 and later and similar); alpha |
| Expiry reminders | WorkManager, daily periodic job [23] | androidx.work 2.12.0 | Apache-2.0 (POM read) | Small | Yes | No |
| Expiry reminders | AlarmManager inexact (`setAndAllowWhileIdle`) [22] | Platform | Platform | 0 | Yes | No. Alarms are cleared at reboot unless re-set from `BOOT_COMPLETED` [22] |
| Expiry reminders | Exact alarms (`SCHEDULE_EXACT_ALARM` / `USE_EXACT_ALARM`) [22] | Android 12+ | Platform | 0 | Yes | No. Not needed for "your milk expires tomorrow"; not pre-granted on fresh installs for Android 13+ targets; revoking cancels future alarms |
| Notification permission | `POST_NOTIFICATIONS` [24] | Android 13+ | Platform | 0 | n/a | n/a. Off by default; ask in context |
| One-tap ask | App icon on home screen with two big buttons (this design) | n/a | n/a | 0 | Yes | No |
| One-tap ask | Home-screen widget (AppWidget or Glance) [27] | Platform | Platform (Glance Apache-2.0, not checked) | Small | Yes | No. Android 17 limits bitmap memory in widget updates for apps targeting API 37 |
| One-tap ask | Quick Settings tile [26] | `TileService`; add-prompt API 33 | Platform | 0 | Yes | No. Google advises against tiles that only launch an app |
| Launch by voice | Gemini / "Hey Google" opening Homie by name [29] | Gemini replaced Assistant on Android phones from 4 Sep 2026 | Google service | n/a | Offline behaviour not verified | Voice goes to Google. Not a Homie feature; do not depend on it |
| Launch by voice | App Actions (shortcuts.xml capabilities) [29] | n/a | Google | n/a | n/a | Static shortcuts are ingested when a release is uploaded to Google Play, so not available to a sideloaded app |
| Launch by voice | AppFunctions (Jetpack, Android 16+) [28] | 1.0.0-rc01 library; Gemini integration private preview as of May 2026 | Apache-2.0 library (not checked) | n/a | n/a | Not usable yet |
| Photo storage | JPEG q75, 1024 px long side | Platform | Platform | About 157 KB per photo (estimate from measured 0.200 bytes/pixel) | Yes | No |
| Photo storage | **WebP lossy q75, 1024 px (recommended)** [30][31] | `Bitmap.CompressFormat.WEBP_LOSSY` API 30+ | Platform | About 124 KB (estimate from measured 0.158 bytes/pixel) | Yes | No |
| Photo storage | WebP lossy q75, 1280 px | same | same | About 190 KB (estimate) | Yes | No |
| Photo storage | AVIF | No AVIF in `Bitmap.CompressFormat` [31]; `HeifWriter` 1.1.0-alpha02 release notes mention AVIF encoding [32] | AndroidX Apache-2.0 | Smaller files, not measured | Yes | No. Adds a library and slower encoding; not recommended for v1 |
| Colour extraction | AndroidX Palette [33] | 1.0.0 | Apache-2.0 (POM read) | Small | Yes | No. Designed for theming UI from an image, returns Vibrant/Muted/Dominant swatches; not designed to name the colour of an object |
| Backup | Android Auto Backup [44] | Platform | Platform | 25 MB per app limit; only the latest backup kept | Needs Google account and network | Goes to the user's Google Drive. Too small for photos |
| Distribution | Sideloaded APK from GitHub with a free "limited distribution" account [45] | Account launched globally Aug 2026; enforcement from 30 Sep 2026 in Brazil, Indonesia, Singapore, Thailand; global in 2027 | n/a | Up to 20 devices; no government ID; email account | n/a | Registration is with Google |

### 5.1 Photo budget (measured test, then estimate)

I took 8 Kodak lossless test photographs (768 x 512 pixels; the same image family used in Google's WebP study [30]; downloaded from the Kodak page [34]) and encoded them with Pillow 10.2 at quality 75 and 85.

| Encoding (measured, mean of 8 images) | Bytes per pixel | 1024 x 768 | 1280 x 960 | 256 x 192 thumbnail |
|---|---|---|---|---|
| JPEG q75 | 0.200 | 157 KB | 240 KB | 9.8 KB |
| JPEG q85 | 0.269 | 211 KB | 322 KB | 13.2 KB |
| WebP q75 | 0.158 | 124 KB | 190 KB | 7.8 KB |
| WebP q85 | 0.230 | 181 KB | 276 KB | 11.3 KB |

Scaling bytes per pixel to other sizes is my extrapolation. Kodak scenes are detailed outdoor pictures; a typical photo of a cupboard or a charger on a bed has less fine detail, so real files are probably smaller (estimate, not tested). Google's study found lossy WebP 25 to 34% smaller than JPEG at the same SSIM across about 11,000 images [30]; my 21% saving is inside the same direction but at fixed quality number, not equal SSIM.

Budget for 3,000 items, one photo each (estimate):

| Plan | Photos | Thumbnails | Total | Within 800 MB |
|---|---|---|---|---|
| WebP q75, 1024 px + 256 px thumbnail | 372 MB | 23 MB | about 395 MB | Yes, with room for a second photo on one third of items |
| WebP q75, 1280 px + thumbnail | 570 MB | 23 MB | about 593 MB | Yes |
| JPEG q75, 1280 px + thumbnail | 720 MB | 29 MB | about 749 MB | Barely |
| JPEG q85, 1280 px | 966 MB | 40 MB | about 1,006 MB | No |

Add the app (a few tens of MB), the database (1,000 to 3,000 rows with history is a few MB, estimate), and optionally 42 MB for Vosk. The total stays far under 2 GB. Recommended rule: resize on capture so the long side is at most 1024 px, store WebP lossy q75 in app-private storage, and keep thumbnails for lists. Do not keep the original camera file (a modern phone photo is commonly several MB, estimate), or the budget breaks after a few hundred items.

### 5.2 Clothes colour: how I would do it

AndroidX Palette extracts prominent colours for UI theming [33]; it returns swatches and a population count, and the documentation says to run it off the main thread. It does not know which pixels are the jacket and which are the bed. Proposed approach (a design, untested):
1. Crop the central 50% of the photo, downscale to about 100 px, run Palette, take the dominant swatch (largest population) after discarding near-white and near-grey swatches when a more saturated one is more than 15% of pixels.
2. Convert the RGB to HSL and map to about 12 named colours with hue ranges and lightness/saturation rules; do not use nearest-neighbour against a large colour-name list.
3. Show the result as a suggestion chip she can tap away; the colour she says ("blue jacket") always wins over the guess.
4. Store the colour as a tag with both spellings so search finds "blue", "neela", "नीला" and "neeli".

Hindi colour names (my list from general knowledge; confirm with the mother, many speakers use the English word for blue, black and pink):

| English | Devanagari | Roman variants |
|---|---|---|
| red | लाल | laal, lal |
| blue | नीला / नीली | neela, neeli, nila, blue |
| sky blue | आसमानी | aasmani, asmani |
| green | हरा / हरी | hara, hari |
| yellow | पीला / पीली | peela, peeli, pila |
| black | काला / काली | kaala, kala, kali, black |
| white | सफ़ेद | safed, safaid, white |
| grey | स्लेटी / ग्रे | sleti, grey, gray |
| pink | गुलाबी | gulabi |
| orange | नारंगी | narangi, orange |
| purple | बैंगनी / जामुनी | baingani, jamuni |
| brown | भूरा / भूरी | bhoora, bhura, bhuri |
| maroon | मरून / कत्थई | maroon, katthai |
| cream or beige | क्रीम | cream |
| gold | सुनहरा | sunahra, golden |

### 5.3 Expiry reminders: recommended design

- One unique periodic WorkManager job, once a day (interval 24 h, flex window 1 h or more). `WorkManager` persists and reschedules across reboots and follows Doze rules [23]; periodic work cannot be exact (flex interval minimum 15 minutes [22]).
- The job posts at most one notification a day, only if something is expiring in the next 3 days, with wording like "2 चीज़ें जल्दी खराब होंगी: दूध, पनीर" and a tap that opens the "ध्यान दें" list.
- Ask for `POST_NOTIFICATIONS` the first time she sets an expiry date, with a one-line explanation, and never again if she says no [24].
- The "ध्यान दें" strip on Home is the real mechanism. Battery managers in several Android skins (Xiaomi, Vivo, Oppo, Samsung) can stop background work regardless of correct code [25], so the notification is a convenience.
- Do not request exact-alarm permission. `SCHEDULE_EXACT_ALARM` is not granted on a fresh install for apps targeting Android 13+, and Android's documentation says most apps should use inexact alarms [22].

### 5.4 Barcodes

Not in v1. When added (v1.1): zxing-cpp [19] with the system camera replaced by CameraX live preview, bundled, no network. Indian packaging barcodes carry the product code but not the expiry date, so a scan helps fill the name, not the expiry (this is from general knowledge, not a source; check before relying on it). Online lookups stay off by default per project rules. The earlier note on barcodes [48] covers data sources.

---

## 6. Traps

1. **Audio quietly leaves the phone.** The default `SpeechRecognizer` may stream audio to a server [10]. Only the on-device factory plus the offline preference respects the "nothing leaves the phone" rule; verify with the phone offline in aeroplane mode on both phones. One blog post claims that on Android 15 and earlier the on-device recogniser often reports a network error when offline, and that Android 16 added a built-in on-device engine (secondary source, summary only; verify on the actual phones) [49].
2. **The Hindi offline pack may not be installed.** `ERROR_LANGUAGE_UNAVAILABLE` means "supported, but not available currently (e.g. not downloaded yet)" [10]. `triggerModelDownload` needs a network once [10]. The owner must do this at set-up on both phones; the app checks `checkRecognitionSupport` on first run and shows a clear message.
3. **Calling the on-device factory without checking availability crashes** (`UnsupportedOperationException`) [10]; a real app did exactly that on a OnePlus 9R [12]. Always check `isOnDeviceRecognitionAvailable()`.
4. **Confident wrong words.** A plausible wrong transcript ("डीसी" for "dizzy") [12] will look right on screen. That is why the confirm card and photo exist; do not auto-save on high confidence in v1.
5. **Script mixing.** The same word can arrive as "charger", "चार्जर" or "चारजर" (a different spelling of the same sound); compare through the key (section 4.6), and store aliases when she corrects a name.
6. **ML Kit is not "just a library".** Its on-device APIs still contact Google for metrics [17][18], and the bundled artifact is a proprietary binary in our APK. That conflicts with the project's licence rule and the "nothing leaves" rule. If it is ever used for a feature with no open alternative, make it optional, off by default and disclosed.
7. **Alpha APIs.** ML Kit GenAI speech recognition and text to speech are alpha with no SLA or deprecation policy, and Advanced speech recognition runs only on a short list of new chips [13][14]. Do not build the core loop on them.
8. **Backup gap.** Auto Backup saves 25 MB per app [44]. A reset or lost phone loses the photos. Ship a one-button "बैकअप" in Settings from the first release (export a single file with database and photos to the phone's storage or a USB/other app via the system file picker) and show "last backup: N days ago" in Settings. Android's device-to-device transfer is not a backup.
9. **Distribution and updates.** A sideloaded app has no automatic updates. From 30 Sep 2026 (Brazil, Indonesia, Singapore, Thailand) and in 2027 globally, apps must be registered by a verified developer to install on certified devices; a free limited distribution account (no government ID, up to 20 devices) exists for hobbyists, and ADB or the "advanced flow" remain available [45]. Check the current India date before releasing; register the package name and sign with a stable key so updates always install over the old version. This is research on policy, not legal advice.
10. **Notification permission and battery killers.** A "Don't allow" tap disables all notifications [24]; battery managers can stop scheduled work [25]. Always keep the in-app list.
11. **"Hey Google" is not a launcher you control.** Google Assistant was phased out on Android phones from 4 Sep 2026 in favour of Gemini [29]; Homie cannot define spoken commands there unless it becomes a Gemini/AppFunctions integration, which is a private preview [28].
12. **Listening state.** Users in a Telugu voice-app study were unsure whether the app was listening [3]. Use animation, a beep, and the live transcript.
13. **Offline voice output can sound poor.** Offline text to speech lacked Indian prosody in one study [3] and the phone's Hindi voice may need a download. Always show the text and make "read aloud" optional in Settings.
14. **Gendered and formal Hindi.** First-person phrases force a gender and "tum/aap" forms signal respect; use the polite plural and avoid first-person verbs.
15. **Look-alike items.** She may own three chargers; do not use numbers; use photo, place and colour. When the same name matches several items, show tiles with photos.
16. **Large font and display size.** Older users often raise font and display size; test at the largest setting so the two Home buttons and the confirm card do not clip (E13).
17. **Widgets and photos.** Do not put photos in widgets; Android 17 limits widget bitmap memory for apps targeting API 37 [27].
18. **16 KB page size devices.** Native libraries must be 16 KB aligned; zxing-cpp 3.2.0 is (measured) [19][46]. Re-check each native library you add (Vosk, others).
19. **Two phones, one inventory?** If the owner and mother should see the same items, that needs peer-to-peer sync, which is a large piece of work and was not researched here. Treat it as out of scope until decided (section 7).
20. **Storing photos in public folders.** Keep photos in app-private storage so other apps and the gallery cannot see them, and count only that folder towards the 2 GB budget.

---

## 7. Open questions to test with the mother

Do these before building screens; each needs only a phone, 30 minutes and her real objects. Do not record or keep her voice beyond the session unless she agrees (project privacy rules).

1. **Language and script**: Does she speak Hindi, Hinglish or both when talking about things at home? Does she read Devanagari comfortably, or Roman Hindi? Show the Hindi/Hinglish/English label sets and see which she reads fastest.
2. **Her own sentences**: Ask her to say, as she would to a family member, where 20 of her real things are, and 20 "where is X?" questions. Write them down by hand (or record on a test phone and delete). These become the parser test set (section 4.6).
3. **Her words for places**: almirah/alamari, patti, khana, dabba, peti, thaila, tijori, pooja ghar, rasoi, store room, "upar wali shelf"? Which does she use for which thing? These fill the seed vocabulary.
4. **Which phones, which recogniser**: model, Android version, whether the Google app and offline Hindi pack are present, and the recognition result for 20 spoken sentences with the phone in aeroplane mode on both phones. This decides whether Vosk is needed.
5. **Confirm card**: Is "✔ हाँ, ठीक है / ✘ नहीं" clear, or does she prefer words only, or colours only? Does she want to hear the read-back or just read it? Is read-aloud pleasant or annoying (offline Hindi voice quality)?
6. **Photo first or voice first**: Does she want to photograph first and speak second, or speak only and add the photo later? How many things would she photograph in a day?
7. **Tap size**: Compare 56, 72 and 96 dp buttons at her usual font setting. Does she mis-tap the "नहीं" next to "हाँ"?
8. **Interruptions**: Does she use the phone with the TV on or in the kitchen? How noisy is the room? Does she let the phone listen for 3 seconds, or does she stop speaking mid-sentence?
9. **Names for the app and the two buttons**: Does she say "Homie" easily? Would "कहाँ रखा" or "याद" be better under the icon? Do "रख दिया" and "कहाँ है?" feel natural, or would "रखना" and "ढूँढना" be better?
10. **Sharing**: Should the two phones show the same inventory? Who adds things; who only asks? If yes, a sync design is needed (not covered here).
11. **Expiry**: Which groceries matter (milk, paneer, medicines, spices, pickles)? What time of day would she notice a reminder? Does the phone go on silent or do-not-disturb at night? Do reminders feel helpful or nagging? Does she prefer "1 week / 1 month / 3 months" presets over a calendar date?
12. **Colour words**: Which colours does she name in Hindi and which in English? Does she describe clothes by colour, by person ("Papa ki shirt") or by occasion?
13. **Trust**: When Homie says "3 din pehle rakha", does she believe it? What would she want it to say when the record is old?
14. **Backup habit**: Will the owner reliably make a backup file? Where should it go, and how often?
15. **Setup**: Can the owner install and register the app, pin the icon, grant the microphone and download the Hindi pack on both phones in under 15 minutes?

---

## 8. Sources

Links read live on 30 Nov 2026 unless marked "summary only" (I saw a search-result summary but not the page). Maven files were downloaded and inspected.

1. https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/ToCHI2711_Medhi.pdf , Medhi et al., "Designing Mobile Interfaces for Novice and Low-Literacy Users", ACM ToCHI 2011 (read: abstract, recommendations, results).
2. (not used) Patel et al., CHI 2009 speech vs touch-tone study in Gujarat; seen only in a search summary, so excluded from the evidence table.
3. https://aclanthology.org/2025.hcinlp-1.6.pdf , Chaitra et al., "First Impressions from Comparing Form-Based and Conversational Interfaces for Public Service Access in India", HCI-NLP 2025 (read: abstract, results, listening-state and TTS findings).
4. https://arxiv.org/abs/2608.06027 , FormBharo: voice agent for conversational form filling in rural India, Aug 2026 (abstract read).
5. https://thatlab.umd.edu/papers/2020_UseOf.pdf , Pradhan, Lazar, Findlater, "Use of Intelligent Voice Assistants by Older Adults with Low Technology Use", ACM ToCHI 2020 (summary only).
6. https://arxiv.org/abs/2403.02421 , "Situated Understanding of Errors in Older Adults' Interactions with Voice Assistants: A Month-Long, In-Home Study" (abstract read).
7. https://services.google.com/fh/files/misc/read_along_pilot_findings.pdf and https://blog.google/technology/ai/bolo-literacy , Google's Read Along (Bolo) pilot in Unnao and the on-device, offline design.
8. https://www.isca-archive.org/interspeech_2004/sagawa04_interspeech.html , Sagawa, Mitamura, Nyberg, confirmation strategies in dialog systems, Interspeech 2004 (summary only).
9. https://support.google.com/accessibility/android/answer/7101858 and https://developer.android.com/guide/topics/ui/accessibility/apps , Android touch target size (48 dp, about 9 mm, 8 dp spacing) and text size in sp (summary only for the second).
10. https://developer.android.com/reference/android/speech/SpeechRecognizer , SpeechRecognizer reference (on-device factory API 31, `isOnDeviceRecognitionAvailable`, `checkRecognitionSupport` and `triggerModelDownload` API 33, language switching API 34, error codes, "likely to stream audio to remote servers").
11. https://developer.android.com/reference/android/speech/RecognizerIntent , RecognizerIntent reference (`EXTRA_BIASING_STRINGS` API 33, `EXTRA_PREFER_OFFLINE`, language switch extras).
12. https://hackernoon.com/testing-androids-on-device-speech-recognition-with-hindi-english-code-switching , CareVocal write-up, 2 Oct 2026: Hindi/English on-device recognition with the builder's mother (anecdotal).
13. https://developers.google.com/ml-kit/genai/speech-recognition/android , ML Kit GenAI Speech Recognition: alpha, hi-IN beta, Basic mode API 31+, Advanced on select devices.
14. https://developers.google.com/ml-kit/genai/text-to-speech/android , ML Kit GenAI Text to Speech: alpha, hi-IN listed, device list.
15. https://alphacephei.com/vosk/models , Vosk model list: small Hindi 42 MB, Apache 2.0, error rates.
16. https://developers.google.com/ml-kit/vision/barcode-scanning/android , ML Kit barcode scanning: bundled 17.3.0 about 2.4 MB, unbundled 18.3.1 about 200 KB, model download on first use.
17. https://developers.google.com/ml-kit/terms , ML Kit terms: on-device inputs not sent to Google; metrics and updates contact Google servers.
18. https://developers.google.com/ml-kit/android-data-disclosure , ML Kit data disclosure: diagnostics and usage data collected for barcode scanning.
19. https://github.com/zxing-cpp/zxing-cpp , https://github.com/zxing-cpp/zxing-cpp/blob/master/wrappers/android/README.md , https://repo1.maven.org/maven2/io/github/zxing-cpp/android/3.2.0/ , zxing-cpp (Apache-2.0), Android wrapper, Maven AAR I measured; also https://repo1.maven.org/maven2/com/journeyapps/zxing-android-embedded/4.3.0/ (AAR and POM) and https://github.com/zxing/zxing (Apache-2.0).
20. https://developer.android.com/jetpack/androidx/releases/camera and https://dl.google.com/dl/android/maven2/androidx/camera/camera-core/1.7.0/camera-core-1.7.0.pom , CameraX 1.7.0 release (18 Nov 2026) and Apache-2.0 licence in the POM.
21. https://developer.android.com/training/permissions/evaluating , Android guidance to omit the CAMERA permission and invoke `ACTION_IMAGE_CAPTURE` when using the system camera app (summary only).
22. https://developer.android.com/develop/background-work/services/alarms/schedule , alarms: inexact vs exact, `SCHEDULE_EXACT_ALARM`, `USE_EXACT_ALARM`, reboot behaviour.
23. https://developer.android.com/develop/background-work/background-tasks/persistent , WorkManager: persists across reboots, follows Doze; AlarmManager only for precise alarms.
24. https://developer.android.com/develop/ui/views/notifications/notification-permission , `POST_NOTIFICATIONS` runtime permission on Android 13+.
25. https://dontkillmyapp.com/ , community reference for manufacturer battery managers that stop background work (summary only; I did not open the site).
26. https://developer.android.com/develop/ui/views/quicksettings-tiles , Quick Settings tiles: "avoid using tiles to launch an app"; `requestAddTileService()` API 33.
27. https://developer.android.com/about/versions/17/behavior-changes-17 and https://developer.android.com/about/versions/17/summary , Android 17 behaviour changes (widget bitmap memory limit, local network permission).
28. https://developer.android.com/ai/appfunctions , AppFunctions: Android 16+, Gemini integration in private preview as of May 2026 (summary only).
29. https://developer.android.com/guide/app-actions/get-started , App Actions (shortcuts uploaded via Google Play; summary only); https://www.9to5google.com/2026/09/28/google-assistant-gemini-android/ , Assistant replaced by Gemini on Android (summary only); https://androidauthority.com/gemini-app-mic-voice-input-new-languages-3678300 , Gemini voice input mixing languages (summary only).
30. https://developers.google.com/speed/webp/docs/webp_study , Google WebP study: lossy WebP 25 to 34% smaller than JPEG at equal SSIM over about 11,000 images.
31. https://developer.android.com/reference/kotlin/android/graphics/Bitmap.CompressFormat , `WEBP_LOSSY` API 30; no AVIF constant (summary only).
32. https://developer.android.com/jetpack/androidx/releases/heifwriter , HeifWriter release notes mentioning AVIF encoding (summary only).
33. https://developer.android.com/reference/androidx/palette/graphics/Palette and https://dl.google.com/dl/android/maven2/com/google/mlkit/barcode-scanning/17.3.0/barcode-scanning-17.3.0.pom , Palette API (swatches); ML Kit bundled barcode POM naming "ML Kit Terms of Service" and its 9.9 MB AAR (measured); Palette 1.0.0 and WorkManager 2.12.0 POMs show Apache-2.0.
34. http://r0k.us/graphics/kodak/ , Kodak lossless test images (used as the sample for the photo-size test; fetched over HTTPS from the same host).
35. https://pypi.org/project/dhvani/ and https://github.com/Kkoundinyaa/dhwani , dhvani Hinglish phonetic normaliser: MIT, v0.2.5, wheel 10.1 MB (PyPI JSON read), 1,072,153 lexicon entries (repo README).
36. https://github.com/AI4Bharat/IndicXlit (LICENSE file: MIT) and https://huggingface.co/datasets/ai4bharat/Aksharantar , IndicXlit transliteration and the Aksharantar dataset (licence mix per dataset card; summary only).
37. https://research.google/pubs/transliteration-based-approaches-to-improve-code-switched-speech-recognition-performance/ , Emond, Ramabhadran, Moreno, SLT 2018 (abstract only).
38. https://aclanthology.org/2021.calcs-1.15 , Parikh and Solorio, normalising and back-transliterating code-switched Hindi-English text (summary only; not used for any number).
39. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12329218/ , HiACC Hinglish adult and children code-switched corpus (CC BY-NC 4.0, so not usable; summary only).
40. (not used) Hinglish-TOP and Mendeley Hinglish corpus, seen in search results only; licences not checked.
41. https://developer.android.com/guide/topics/resources/icu4j-framework , Android ICU: `Transliterator` from API 29, IDs unstable across releases (summary only).
42. https://github.com/requery/sqlite-android , Android-specific bundled SQLite, Apache-2.0 (FTS5 status not confirmed; summary only).
43. https://github.com/apache/commons-text , Apache Commons Text, Apache-2.0 (LICENSE file read).
44. https://developer.android.com/identity/data/autobackup , Auto Backup: 25 MB per app, Google Drive, latest backup only (summary only).
45. https://developer.android.com/developer-verification/guides and https://android-developers.googleblog.com/2026/03/android-developer-verification-rolling-out-to-all-developers.html , Android developer verification: limited distribution account for up to 20 devices, 30 Sep 2026 start in four countries, global in 2027.
46. https://developer.android.com/guide/practices/page-sizes , 16 KB page size support (summary only).
47. https://github.com/alphacep/vosk-api and https://github.com/k2-fsa/sherpa-onnx , Vosk API and sherpa-onnx (both Apache-2.0, LICENSE files read).
49. https://xckevin.github.io/en/blog/android-on-device-speech-recognition/ , blog post on Android on-device speech recognition from SpeechRecognizer to Android 16 (secondary source, summary only).
48. Earlier notes and PRD in this project: `docs/PRD.md`, `research_notes/Homie free tools and Claude skills/problem_and_market.md` (MemPal 72%, Hinglish usage figures, 30 to 50% worse recognition on code-switching), `research_notes/Homie free tools and Claude skills/barcodes_labels_product_data.md` (barcode data sources).
