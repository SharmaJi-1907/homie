# Homie: product requirements

| | |
|---|---|
| **Status** | Draft 2, 30 November 2026: phone-only |
| **Product stage** | Week 0 (test spike) not started. The Python server v0.1 is frozen in `prototype/` |
| **Evidence** | [Phone-only research report](../reports/Homie%20phone-only.md) for the new plan. [Earlier research report](../reports/Homie%20free%20tools%20and%20Claude%20skills.md) for the problem, the users and the competition |
| **Replaces** | Draft 1 (a home-computer server used from phones over Wi-Fi). See `docs/decisions/0006-phone-only-android-app.md` |

## 1. Summary

Homie is a free, open-source (MIT) Android app that remembers where a household keeps its things: clothes, groceries, accessories, papers, gadgets. It runs entirely on the phone. There is no server, no account and no cost.

The main user is a non-technical mother who speaks Hindi and Hinglish. She taps one of two giant buttons, "रख दिया / Rakh diya" (put away) or "कहाँ है? / Kahan hai?" (ask), and speaks. Homie shows one confirm card with the photo, the item and the place, reads it aloud, and saves only after she taps "हाँ". Answers always show the photo, the full place and how long ago the thing was put there. Everything works offline. AI is optional and only suggests.

Why the switch: the first plan needed a computer that stays on at home, and only about 9% of Indian households own a computer. A phone is already in every hand. It also removes the server, the Wi-Fi limits on camera and microphone, and the set-up that only a technical person could do.

The research behind Draft 1 still holds. Home inventory apps are not abandoned because adding things is hard. They are abandoned because the record and the house drift apart and nobody has the patience to keep them in step. So Homie is built around three steps of equal weight: **put away, ask, and keep it true.**

## 2. The problem

### What the evidence supports

| Claim | What we found | How far to trust it |
|---|---|---|
| People often cannot find things at home | A 2026 IKEA/YouGov survey of 31,488 people in 31 countries reports Indians spending 80 minutes a day looking for misplaced items, against 15 in the UK ([source](https://www.ingka.com/?p=166014)) | Weak. Paid for by a furniture seller, self-estimated, and not believable as a literal figure. Other vendor surveys range from 3 to 15 minutes a day. Use it only as a sign that Indian respondents feel this problem strongly |
| Clothes go unused because people forget what they own | About a quarter of the clothes a UK adult owns have not been worn for a year: 26%, or 31 of 118 items ([WRAP, 2022](https://www.circularonline.co.uk/?p=57037)) | Good for the UK. No figure exists for India |
| Households waste food | Indian households throw away about 78 million tonnes of food a year ([UNEP 2024, via WRI India](https://wri-india.org/perspectives/india-must-reduce-food-waste-source)) | The total is fair. But the Indian studies we found blame cooking too much and buying in bulk, not forgotten or expired groceries ([study, 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10746588/)) |
| Bills, warranties and papers get lost | Government document lockers hold documents that come from an issuing authority. Shop bills, warranty cards and rent agreements do not come through one | Weak. The gap is described by a start-up selling a fix for it |
| A spoken "where is it?" helps people find things | In a study in 15 older adults' homes, a camera-and-voice memory aid reduced searching when it was right, but it was right only 72% of the time and participants called that not accurate enough ([MemPal, 2025](https://arxiv.org/abs/2502.01801)) | Good, small sample |

Two honest conclusions follow. The problem is real but nobody has measured it well, so Homie should not quote "hours lost per year" anywhere. And expiry reminders are a convenience for Indian households, not a reason to build the product.

### Why inventory apps get abandoned

Users, vendors and researchers give the same reason: upkeep.

- "It's difficult to keep reality and the log in sync," wrote one person about a shared pantry list. The founder of the pantry app under discussion said his own family now uses it "mainly as a shared shopping list and to track key items" ([Hacker News, 2025](https://news.ycombinator.com/item?id=44568541)).
- Setting up takes hours. One wardrobe app estimates two minutes per item, or five and a half hours for 166 items ([source](https://stacker.com/stories/home-garden/can-you-really-organize-your-closet-app-how-tell-if-its-worth-your-time-set-one)).
- People fear wasted effort and lock-in: "I'm scared to use it right now, put all my items in, and then the pricing is obscene later" ([Hacker News, 2022](https://news.ycombinator.com/item?id=30919445)).
- Research on finding objects calls registering each object in advance "a major bottleneck" ([GO-Finder, 2021](https://arxiv.org/pdf/2101.07314)).

We found no published figure for how long people keep using any inventory, pantry or wardrobe app.

### What this means for Homie

| Finding | Consequence for the product |
|---|---|
| Records go stale with every move nobody logs | Moving an item and confirming "still here" must each take seconds. Every answer shows how old it is |
| Setting up costs hours | A labelled box with one photo and one line counts as tracked. Nobody has to list everything |
| One wrong answer in four destroys trust | Answers always show a photo and a date. AI output is a suggestion the person confirms. "यहाँ नहीं है" is always one tap away |
| People fear lock-in | Export and import of a backup file is in v1.0, not later |
| Expiry is not why Indian homes waste food | Expiry comes in v1.1. Groceries lead with "do we already have it?" |
| Speech recognition is 30 to 50% worse on mixed Hindi and English | The button decides the intent. The parser only fills slots. Typing is always one tap away |

## 3. Who it is for

### One household, two phones

Homie is for one household with two Android phones: the mother's and the owner's. Both are Android 17 class, with 6 GB of RAM or more and mid-range processors. A third phone with 4 GB is out of scope. The households we cannot serve without a computer in Draft 1 are now reachable, because the phone is the whole system.

| | The mother | The owner |
|---|---|---|
| **Role** | The main user. Puts things away and asks every day. Keeps the inventory on her phone in v1 | The installer. Sets Homie up once, in person, and tests new versions on his phone |
| **Who** | Non-technical. Speaks Hindi and Hinglish. Uses voice notes. Reads Hindi labels better than English ones | Works in technology. Builds, signs and releases the app |
| **Wants** | "When I put something away, let me say where in my own words, in seconds, so anyone can find it without asking me" | "A private way for my family to know where things are, so I stop being asked and stop buying what we already own" |
| **Will give up if** | It asks for typing, forms or corrections, gives a wrong answer twice, or needs the owner to fix it | It needs constant care, or she does not use it |

These profiles are assumptions about one family. Nobody has researched who manages storage in Indian homes. Week 0 includes a session with the mother (section 11), and the labels and test sentences come from it.

### Who it is not for

- iPhone users. There is no iOS app (section 5).
- People who want a hosted service with a login. Homie offers none.
- Shops, offices and warehouses. Stock control is a different product.
- Phones with less than 6 GB of RAM. They may work without AI, but we do not test them.

## 4. Product principles

These settle arguments. When two requirements conflict, the principle higher in the list wins.

1. **Nothing leaves the phone by default.** No cloud, no account, no analytics. The only allowed network use is what the person turns on: update checks and model downloads from the project's GitHub Releases, plus the Hindi speech pack Android downloads during set-up. Any other online feature is off by default, labelled, and sends the minimum.
2. **It works without AI and without internet.** AI makes capture faster; it is never required.
3. **Fits in 2 GB.** Homie, its models, its photos and its updates stay within 2 GB on each phone, and the app says how much it is using.
4. **The button decides the intent.** She taps "Rakh diya" or "Kahan hai?" before speaking. The parser fills slots (item, place). It never guesses whether she is storing or asking, and no language model is involved.
5. **Seconds, not minutes.** Putting away takes under 15 seconds. Moving takes under 5. A feature that adds a form field has to justify it.
6. **Answers show their proof and their age.** Place, photo, and "put there 3 days ago". An old answer says it is old.
7. **Track the container first.** "Blue trunk: winter clothes" is a good record. Listing every sweater is optional.
8. **AI suggests, people decide.** Nothing a model or a speech engine produced is saved until she has seen it and tapped "हाँ".
9. **The installer is not the daily user.** The mother never sees settings, accounts, updates or errors she cannot act on.

## 5. Goals and non-goals

### Goals

- The mother can record where something is in under 15 seconds, and find it later in under 10, by speaking.
- The record stays believable for months, because keeping it current costs almost nothing.
- Everything works in Hindi, Hinglish and English.
- The whole system is one app on a phone, with no paid service and no server.
- Homie uses at most 2 GB on each phone.
- A contributor can build the app and run its unit tests from a clean checkout.

### Non-goals

- **A server, a computer at home, or a cloud service.** The product is the Android app. The old FastAPI server is frozen reference code.
- **Accounts and logins.** Not now, not as an option.
- **iOS.** No iPhone app, and no web client.
- **Other Android CPUs and old phones.** `arm64-v8a` only, Android 12 (API 31) and later, tested on Android 17.
- **Online AI in v1.0 to v1.3.** No Gemini or other online "smart questions". "Aaj kya pehnu?" is rule-based.
- **Google ML Kit and Google Play services SDKs.** A separate, labelled, off-by-default build is allowed only if SigLIP 2 fails on real photos.
- **Valuing belongings for insurance.** About 1% of Indian homes are insured.
- **Meal planning, recipes and shopping automation.** Grocy and Mealie already do these well.
- **Always-on cameras or wearables** that watch the home to record things automatically.
- **Tracker hardware.** AirTag and JioTag find a handful of tagged things; Homie remembers the untagged thousands.
- **Business inventory.** No suppliers, purchase orders or multi-site stock.

## 6. Competition and positioning

### Commercial apps

| Product | What it is | Price | Where it falls short for our users |
|---|---|---|---|
| Sortly | Inventory app, now aimed at businesses | Free up to 100 items and one user, then from $49 a month ([pricing](https://www.sortly.com/pricing)) | Item cap, cloud account, no Hindi or voice |
| Nest Egg | Home inventory that keeps data on the phone | $6.99 once ([listing](https://apps.apple.com/app/id431188993)) | iPhone only, in a country that is 95% Android. No AI or voice |
| Itemtopia, HomeZada, Encircle | Home inventory for insurance and maintenance | Free tiers, then roughly $80 to $190 a year | Built around insurance, which Indian homes rarely have. Account data includes location and advertising identifiers |
| Cooklist, NoWaste | Pantry and expiry trackers | Free, then up to $65 a year | English only. Purchase import depends on US supermarkets |
| Stylebook, Acloset, Indyx | Wardrobe apps | $5 once, up to $148 a year | One category only. Cataloguing takes hours |

We found no inventory or pantry app built in India, and no usage figures for any of the above in India.

### The phone itself: Gemini and Find Hub

Since the September 2026 Android Drop, Gemini can "remember where you put" an item and save it, with an optional photo, in Find Hub's "Remembered" tab on Android 16 and later ([Google](https://blog.google/products-and-platforms/platforms/android/android-drop-september-2026/)). This is the closest competitor, and it is already on the family's phones.

| What we know | What we do not know |
|---|---|
| It is a flat list: no nested places, no history, no expiry, no clothes ([similar-apps note](../research_notes/Homie%20phone-only/similar_phone_apps.md), section 5) | Whether it understands Hindi or Hinglish |
| It is tied to Google's apps and account | Whether the data stays on the phone or goes to the Google account |

The owner tries it with dummy items before v1.0 scope is frozen. If it understands the mother's Hindi and she likes it, Homie narrows to what it lacks: nested places, history, expiry, clothes and local-only storage. See risk 1 and open question 1.

### Open-source Android apps

Checked in the phone-only research on 30 November 2026. No open-source Android app combines nested places, photos, history, expiry, Hindi voice and clothes. The closest are weeks-old single-developer projects.

| Project | Licence | Use for Homie |
|---|---|---|
| Hob, Onde Guardei? | MIT | Best design references |
| FoodRecords | Apache-2.0 | Reference for expiry |
| Dispensa | GPL-3.0 | Ideas only. No code |
| Formica | AGPL-3.0 | Ideas only. No code |
| FreshMate | Not recorded | Ideas only |

### Open-source servers (Draft 1 evidence)

These need a computer at home, so they are not substitutes for a phone-only app. They still show what users want.

| Project | Licence | What it is | What Homie takes from it |
|---|---|---|---|
| [Homebox](https://github.com/sysadminsmedia/homebox) | AGPL-3.0 | The established home inventory, about 8,000 stars. Nested locations, labels, warranties | Its CSV format is the one to import and export later. In 2026 it merged items and locations into one tree because users asked for it |
| [Grocy](https://github.com/grocy/grocy) | MIT | The established grocery and household manager, about 9,700 stars | The model for groceries: product, stock lot, and a journal with undo (v1.4 and later) |
| [Ferret](https://github.com/ferret-project/ferret) | MIT | New in October 2026. Photo, barcode and room-scan capture, QR labels, "seen 3 days ago by Sam" with a "Still here" button | The closest server project. English-first. Its voice input only dictates a name |
| [Kept](https://github.com/keptinventory/kept) | AGPL-3.0 | New in September 2026, 652 stars in two months | Evidence of demand. Ideas only |
| [Home Organizer](https://github.com/GuyAzria/home-organizer) | GPL-3.0 | A voice inventory inside Home Assistant | Ideas only. Speech recognition is a cloud service |
| [OpenBin](https://github.com/akifbayram/openbin) | AGPL-3.0 | QR-labelled storage bins | Ideas only |

Pantry Raider is under a non-commercial licence. Most mature projects are AGPL or GPL, so Homie can borrow their ideas but none of their code.

### Substitutes people use today

| Substitute | What it does | Why it does not replace Homie |
|---|---|---|
| Apple AirTag, JioTag | Finds a tagged object | One tag per object. Fine for keys, hopeless for a cupboard |
| Gemini and Find Hub "Remembered" | Remembers where you put one thing | Flat list, Hindi and cloud storage unconfirmed (see above) |
| DigiLocker | Holds official documents | Does not hold shop bills, warranty cards or rent agreements |
| A notebook, a family chat group | Free and familiar | Not searchable; lives in one person's head or phone |

### Positioning

For Indian households that keep losing track of stored clothes, gadgets, papers and supplies, Homie is a free, open-source Android app that runs entirely on the phone. People tell it where things go and ask where they are by speaking Hindi, Hinglish or English, and it shows where each thing was last seen and when. There is no server, no account and no cost.

**Against commercial apps.** They cap free use at about 100 items, offer no Hindi or Hinglish voice, and keep photos of a family's belongings on company servers. Homie has no cap and nothing leaves the phone.

**Against the phone's own assistant.** Find Hub's "Remembered" is a flat list. Homie keeps nested places, history with proof and age, expiry, and clothes, all stored only on the phone and exportable.

**Against open-source projects.** Server projects need a computer at home. The Android projects are weeks old and single-purpose. Homie competes on:

1. Speaking Hindi and Hinglish as the main way to record and to ask, with speech recognition on the phone.
2. One giant button for each intent, built for a non-technical user.
3. Nested places, photos, history, expiry and clothes in one record.
4. Staying inside 2 GB, with optional AI as a download.

This position holds only if capture takes seconds and answers are honest about their age. It also depends on the Find Hub check in week 0.

## 7. Requirements

### The core loop

```
   PUT AWAY                 ASK                    KEEP IT TRUE
   tap "Rakh diya",   →     tap "Kahan hai?",  →   move it, or tap
   speak, confirm           speak, see photo       "still here"
        ▲                                                │
        └────────────────────────────────────────────────┘
```

Every release must leave all three steps working. A release that makes capture richer but upkeep slower is a step backwards.

### Releases

Rough times are estimates for one developer working with Claude Code. Detail and status are in [ROADMAP.md](ROADMAP.md).

| Release | Theme | The mother can do afterwards | Rough time |
|---|---|---|---|
| Week 0 | Test spike (not a release). SDK on the laptop, Gradle skeleton, keystore, free developer account, throw-away test app, the Find Hub check | Nothing yet. She reads labels and says 60 short sentences | 1 week |
| v1.0 | Put away and ask | Say where she put something, with a photo; ask where it is; correct a wrong guess; see place and age; type if voice fails | 4 to 6 weeks |
| v1.1 | Keeps itself true | Be told what expires soon; hear answers; get fixes without the owner visiting | 2 to 3 weeks |
| v1.2 | Two phones | See what the owner added and the reverse; lose a phone without losing the list | 4 to 5 weeks |
| v1.3 | Quiet sync and smart help | Sync without opening both apps; ask what to wear; get name and colour suggestions | 3 to 4 weeks |
| v1.4 and later | Extras, each only if wanted | Tier 2 model, barcode scan, widget, Devanagari OCR, grocery lots, bills and warranties | Not estimated |

Priority: **Must** (the release fails without it), **Should** (expected, can slip one release), **Could** (only if cheap). Planned parts are marked with their release.

### Put away

| ID | Requirement | Priority | Release |
|---|---|---|---|
| PUT-1 | The Home screen has two halves: "रख दिया / Rakh diya" and "कहाँ है? / Kahan hai?" | Must | v1.0 |
| PUT-2 | Say one sentence ("charger bedroom ki drawer mein rakha hai"). Homie shows one confirm card with the item, the place and the photo, reads it aloud once, and saves only after "हाँ, ठीक है" | Must | v1.0 |
| PUT-3 | Every voice step has a typed path. A failure ends in "Phir se boliye" or "Likh kar batao", never a dead end | Must | v1.0 |
| PUT-4 | Take a photo with the system camera (no camera permission). Photo is optional. Put-away with a photo takes at most 15 seconds | Must | v1.0 |
| PUT-5 | When unsure, show up to three photo tiles to pick from instead of guessing | Must | v1.0 |
| PUT-6 | Create a new place or box from inside the put-away flow | Must | v1.0 |
| PUT-7 | A 10-second undo after saving | Must | v1.0 |
| PUT-8 | Expiry date on an item (one date, no lots) | Should | v1.1 |
| PUT-9 | Colour tag from the photo, with Hindi colour names, suggested and confirmed | Should | v1.1 |
| PUT-10 | Name suggestion from a photo with the tier 1 model (optional download), confirmed before saving | Could | v1.3 |
| PUT-11 | Barcode scan for groceries | Could | v1.4 |

### Places and containers

| ID | Requirement | Priority | Release |
|---|---|---|---|
| PLC-1 | Rooms, shelves, boxes and items are one tree. Places nest to any depth: `Bedroom > Cupboard > Top shelf` | Must | v1.0 |
| PLC-2 | Only places and containers can hold things. A node cannot be moved inside itself | Must | v1.0 |
| PLC-3 | A node holding live things cannot be deleted | Must | v1.0 |
| PLC-4 | A box can have its own photo and a line about its contents ("winter clothes, blankets"), which search covers. A box recorded this way counts as tracked | Must | v1.0 |
| PLC-5 | A place picker with the full path, usable with one hand | Must | v1.0 |
| PLC-6 | Rename a place or box, and move it with everything inside it | Should | v1.0 |
| PLC-7 | Every name keeps its spellings (English, Devanagari, Roman). A correction adds a spelling | Must | v1.0 |

### Ask

| ID | Requirement | Priority | Release |
|---|---|---|---|
| ASK-1 | Tap "Kahan hai?", speak or type, see the answer: photo, full place, and age ("3 din pehle") | Must | v1.0 |
| ASK-2 | Search works across Devanagari, Hinglish and English with one phonetic key ("charger" and "चार्जर" match) | Must | v1.0 |
| ASK-3 | Accept a match automatically only at score 0.85 or more with a margin of 0.10 over the runner-up. Otherwise show up to three photo tiles | Must | v1.0 |
| ASK-4 | Run the matcher on every hypothesis the speech engine returns | Must | v1.0 |
| ASK-5 | When nothing matches, show the nearest things instead of an empty screen | Should | v1.0 |
| ASK-6 | Search ignores filler words in Hindi, Hinglish and English ("kahan", "mein", "where is my") | Must | v1.0 |
| ASK-7 | Read the answer aloud with a local Hindi voice, if one exists. Text is always on screen | Should | v1.1 |
| ASK-8 | Rule-based "Aaj kya pehnu?" over the clothes record. No online model | Could | v1.3 |

### Keep it true

| ID | Requirement | Priority | Release |
|---|---|---|---|
| KEEP-1 | Move a thing to another place in at most three taps. Each move is recorded with its time and a text snapshot of the location | Must | v1.0 |
| KEEP-2 | Every thing shows its history: where it was and when | Must | v1.0 |
| KEEP-3 | On an answer, one tap on "मिल गया" (found) or "यहाँ नहीं है" (not here) | Must | v1.0 |
| KEEP-4 | One tap on "still here" refreshes the date without moving the thing | Must | v1.0 |
| KEEP-5 | Deleted things go to Trash and can be restored for 30 days. History is kept | Must | v1.0 |
| KEEP-6 | Things nobody has moved or confirmed for a long time are marked as possibly out of date, in answers and on the thing | Should | v1.1 |
| KEEP-7 | A "ध्यान दें" (attention) list: things that expire soon, things reported not found, and stale things. One daily notification points to it. The list is the source of truth | Should | v1.1 |
| KEEP-8 | Wear tracking for clothes and a list of what has not been worn for six months | Could | v1.3 |

### Voice

| ID | Requirement | Priority | Release |
|---|---|---|---|
| VOI-1 | One `SpeechEngine` interface returns a list of hypotheses, each tagged with its script | Must | v1.0 |
| VOI-2 | Engine A uses only the on-device recogniser. It never uses the network recogniser or the keyboard's voice button | Must | v1.0 |
| VOI-3 | Engine B is whisper.cpp with a Hinglish Whisper model and a voice-activity filter, used if the week-0 test says so | Must | v1.0 |
| VOI-4 | The default engine is chosen by the week-0 test, per phone. Item-and-place accuracy decides first, speed second | Must | v1.0 |
| VOI-5 | Push-to-talk, foreground only. A big animated mic, a beep and live text | Must | v1.0 |
| VOI-6 | Read aloud only with a Hindi voice that works offline. Optional download of a small Hindi voice as fallback | Should | v1.1 |
| VOI-7 | Household names can be given to the engine as hints, if the engine honours them | Could | v1.0 |

### Data, backup and install

| ID | Requirement | Priority | Release |
|---|---|---|---|
| DATA-1 | All data is in the app's private storage: one database and a folder of photos | Must | v1.0 |
| DATA-2 | The data model is sync-ready from v1.0: random UUID ids, a `device` row, soft deletes, a clock on every change and an append-only change log (see [DATA_MODEL.md](DATA_MODEL.md)) | Must | v1.0 |
| DATA-3 | "Export backup" writes one zip (database and photos) to a place she picks. "Import backup" restores it and gives the phone a new device id | Must | v1.0 |
| DATA-4 | Remind her to export if she has not for 30 days | Should | v1.0 |
| DATA-5 | Android cloud Auto Backup is off. Device-to-device transfer stays on | Must | v1.0 |
| DATA-6 | Every schema change ships with a tested migration | Must | v1.0 |
| DATA-7 | Photos are resized to 1024 px on the long side, stored as WebP with a 256 px thumbnail. Camera originals are never kept | Must | v1.0 |
| DATA-8 | A storage screen: "Homie is using N MB of 2 GB". When the photo cap is hit, stop new photos and say why | Must | v1.0 |
| DATA-9 | Sharing a backup through another app is an opt-in action labelled "this leaves your home" | Should | v1.0 |
| SYN-1 | Pair the two phones with a QR code. Sync over home Wi-Fi with mutual TLS and pinned keys. "Sync now" while both apps are open, and a "last synced" label | Must | v1.2 |
| SYN-2 | Per-field last-writer-wins by clock. A move that would create a loop is skipped. A box deleted on one phone while something was put in it on the other is kept, with a plain note | Must | v1.2 |
| SYN-3 | Optional foreground-service listener for quiet sync, after battery tests | Could | v1.3 |

### Updates and distribution

| ID | Requirement | Priority | Release |
|---|---|---|---|
| UPD-1 | Signed APKs are published on GitHub Releases with a SHA-256 and a `version.json`, built by GitHub Actions | Must | v1.0 |
| UPD-2 | The package is registered in Google's free limited-distribution developer account before v1.0 | Must | Week 0 |
| UPD-3 | An in-app updater, off by default and labelled. It checks on Wi-Fi once a day, verifies the SHA-256 and installs through the system installer | Should | v1.1 |
| UPD-4 | The signing key exists as a protected CI secret and two offline encrypted copies | Must | Week 0 |

### AI behaviour

| ID | Requirement | Priority | Release |
|---|---|---|---|
| AI-1 | Every feature works with AI switched off and no model file present | Must | all |
| AI-2 | Nothing produced by a model or a speech engine is saved until she has seen it and tapped "हाँ" | Must | all |
| AI-3 | Model files are downloaded only when the owner taps "download", straight to the final file, with resume and a SHA-256 check | Must | v1.3 |
| AI-4 | Models run in the foreground only, one job at a time | Must | v1.3 |
| AI-5 | Tier 1: SigLIP 2 base image encoder suggests names from labels (optional download, 185 MB plus about 3 MB) | Could | v1.3 |
| AI-6 | Tier 2: Qwen3.5-0.8B with vision (738 MB), one photo at a time. Built only if wanted | Could | v1.4 |
| AI-7 | An in-app licences screen lists every model and data file with its licence and attribution | Must | v1.0 |
| AI-8 | Each value records whether a person, a voice engine or a model supplied it | Should | v1.0 |

### Interface

| ID | Requirement | Priority | Release |
|---|---|---|---|
| UX-1 | Seven screens: Home, Put away, Ask, Place picker, Item detail, "ध्यान दें" list, Settings. She normally sees three | Must | v1.0 |
| UX-2 | Main buttons are 72 dp (estimate, tested with her). Text is in sp and tested at the largest font | Must | v1.0 |
| UX-3 | One language at a time. Hindi by default; Hinglish and English selectable. Words, icon and voice together | Must | v1.0 |
| UX-4 | Text avoids gendered first-person verbs | Should | v1.0 |
| UX-5 | Settings are for the owner only, behind a hidden entry | Must | v1.0 |
| UX-6 | All strings are in `res/values*/strings.xml` | Must | v1.0 |

### Non-functional requirements

| Area | Requirement |
|---|---|
| **Privacy** | Nothing leaves the phone by default. No analytics, crash reporting, remote fonts or Google Play services SDKs. The only network use is user-enabled: update checks and downloads from GitHub Releases, and Android's own Hindi speech pack during set-up. Verified by an airplane-mode test and per-app network accounting in week 0, and by a dependency check in CI. The update check reveals only the phone's IP address and the app version to GitHub |
| **Storage** | At most 2 GB per phone for everything. Budget below. Photos are capped in megabytes (default 500 MB), not by count |
| **Speed** | The app opens to Home in under 2 seconds. A search over 3,000 things answers in under 200 ms on the phone (measured in week 0) |
| **Memory** | Models run only in the foreground. On a 6 GB phone Android 17 shows an app 4,096 MiB and limits it to 2,048 MiB in the background |
| **Reliability** | A crash or a power cut never corrupts the database or leaves a half-written photo. The database uses transactions throughout |
| **Accessibility** | Large targets, text in sp, high contrast, screen-reader labels on every control, and spoken answers where a local voice exists |
| **Languages** | Names can be in any script. Hindi is the default interface language |
| **Hardware** | Android 12 (API 31) or later, `arm64-v8a` only, 6 GB of RAM or more. Tested on Android 17 |
| **Licences** | Homie is MIT. Every dependency, model and data source is permissively licensed and listed in [TECH_STACK.md](TECH_STACK.md). CC-BY-4.0 is accepted only for separately downloaded model and data files, with attribution on the licences screen. CC-BY-SA, non-commercial, OpenRAIL, custom, GPL and AGPL licences stay out |

### Storage budget

Figures are in MB. App, update and database sizes are estimates until measured; model sizes come from the model pages. See the report, section 9.

| Item | No optional AI | With tier 1 | With tiers 1 and 2 |
|---|---|---|---|
| App (installed, arm64) | 60 | 60 | 60 |
| Space for one update download | 60 | 60 | 60 |
| Voice: Hinglish Whisper (55), voice filter (1), optional Hindi voice (90) | 150 | 150 | 150 |
| Tier 1: SigLIP 2 and label embeddings | 0 | 188 | 188 |
| Tier 2: Qwen3.5-0.8B and projector | 0 | 0 | 738 |
| Database | 25 | 25 | 25 |
| Photos and thumbnails (cap, adjustable) | 500 | 500 | 500 |
| **Homie total** | **795** | **983** | **1,721** |
| **Headroom under 2,048** | **1,253** | **1,065** | **327** |

Google's Hindi speech pack and any Android Hindi voice live in Google's apps. Their sizes are unknown and come out of the headroom. Model files go straight to their final file, because a copied or unpacked 738 MB file can briefly need twice the space.

## 8. Success measures

Homie collects no usage data, so success cannot be read off a dashboard. It is measured three ways.

**Quality targets, proposed and measured on the family's own 120 recorded sentences (60 from the mother, 60 from one other family member)**

| Measure | Target |
|---|---|
| Right item and place on the first confirm card | At least 8 in 10 |
| Right item in the top three | At least 9 in 10 |
| Time to put something away with a photo | 15 seconds or less |
| Time to move something | 5 seconds or less |
| Set-up of a new phone by the owner | 15 minutes or less (goal to test) |
| Total storage used, no optional AI | Under 1 GB |
| Data leaving the phone without the owner turning it on | None |

**In our own household, measured on the phone and never sent anywhere**

- The mother uses Homie on her own for four weeks after set-up, without the owner fixing anything.
- Share of things moved or confirmed in the last 90 days. This is the direct measure of drift.
- How often "यहाँ नहीं है" is tapped. A rising count means answers are going stale.

**The project, in its first year.** These are proposals, not forecasts.

- 20 to 50 volunteer households using it, at least five where the main user is not technical
- 10 to 25 people contributing code
- 500 to 1,500 GitHub stars

## 9. Risks

| # | Risk | Why we believe it | What we do about it |
|---|---|---|---|
| 1 | **Gemini's "remember where you put" in Find Hub already does the simple job** | It shipped in September 2026 on Android 16 and later, and is on the family's phones. Hindi support and where it stores data are unconfirmed | Test it with dummy items in week 0 (D8). If she likes it, narrow Homie to nested places, history, expiry, clothes and local-only storage. Do not freeze v1.0 scope before this |
| 2 | **Developer verification blocks installs** | Google's global rollout of developer verification starts in January 2027. The rules for India are not yet published | Register the package in the free limited-distribution account now (no fee, up to 50 devices). The owner does this. Confirm the pairing works on the mother's phone in India. Keep ADB install as a fallback |
| 3 | **The signing key is lost or leaked** | Android updates must be signed with the same key. A lost key ends updates for good; a leaked key lets others ship fake updates | Create the final keystore before registering. Keep it as a protected CI secret plus two offline encrypted copies. Never commit it |
| 4 | **The record goes stale and the household stops trusting it** | Every account of an abandoned inventory names upkeep as the cause | "Keep it true" is a theme in every release. Container-level tracking. Age on every answer |
| 5 | **Hinglish speech is not accurate enough** | No accuracy measurement exists for any engine on a mid-range phone. Speech recognition is 30 to 50% worse on mixed Hindi and English | Two engines behind one interface. Week-0 tests pick the default. The button decides the intent. Matching on every hypothesis. Tiles and typing as fallbacks. Never save before "हाँ" |
| 6 | **The Hindi speech pack or the Hindi voice is missing or sends audio away** | The pack is Google's, not ours. On-device behaviour is an API contract, not a published guarantee | Week-0 airplane-mode and network-accounting test. Fall back to engine B. Text is always on screen |
| 7 | **Storage, memory or heat limits** | A full-AI setup leaves only 327 MB of headroom. Phone makers kill background work | Tier 0 is the default. Models are optional downloads and run in the foreground. Show storage use. Measure peak memory and heat in week 0 |
| 8 | **AI mistakes destroy trust** | A leading cloud model was right 72% of the time in real homes | People confirm every suggestion. Matches are checked against what the household already has. "यहाँ नहीं है" is one tap |
| 9 | **One developer, no funding** | Most open-source projects of this kind stall | Small modules, fast JVM tests for the core, CI builds and releases, plain docs, a frozen prototype as reference |
| 10 | **Sync is harder than planned** | Android 17 local-network rules, router client isolation, battery managers | v1.0 is single-phone with a sync-ready model. Sync arrives in v1.2 after week-0 tests. The mother's phone holds the inventory until then |
| 11 | **Scope outruns the evidence** | The grocery-expiry and insurance cases are weak for India | Groceries come last. Insurance is a non-goal |

## 10. Decisions already made

These were accepted by the owner on 30 November 2026, "for now". They are recorded in the shared spec and in `docs/decisions/0006-phone-only-android-app.md`.

| ID | Decision |
|---|---|
| D0 | Nothing leaves the phone by default. Allowed: user-enabled update checks and downloads from the project's GitHub Releases, and the Hindi speech pack Android downloads during set-up. Any other online feature is off by default, labelled, and sends the minimum |
| D1 | No online Gemini smart questions in v1.0 to v1.3 |
| D2 | CC-BY-4.0 accepted for separately downloaded model and data files only |
| D3 | No ML Kit and no Google Play services SDKs. A separate, labelled, off-by-default build only if SigLIP 2 fails |
| D4 | Default speech engine decided by the week-0 test |
| D5 | Hinglish Whisper model decided by the week-0 test |
| D6 | v1.0 is single-phone with a sync-ready data model. Sync is v1.2 |
| D7 | Register the package now in the free limited-distribution account (owner) |
| D8 | The owner tries Find Hub's "remember where you put" before v1.0 scope is frozen |
| D9 | The mother's phone holds the v1 inventory. The owner does set-up in person |
| D10 | Photo first or voice first for put-away is asked of the mother in week 0. Default: photo optional, then voice |

## 11. Open questions

All of these are answered in week 0, on the two real phones, then in one session with the mother. The full list of 23 tests is in the [report, section 13](../reports/Homie%20phone-only.md).

| Question | How we will answer it | Needed by |
|---|---|---|
| Does Gemini with Find Hub understand her Hindi, and does she like it? | 30 minutes on her phone with dummy items | Before v1.0 scope is frozen |
| What are the exact phones: Android and patch level, chip, memory, page size? | `getprop`, `getconf PAGE_SIZE`, `/proc/meminfo` | Week 0 |
| Does the limited-distribution registration work in India and on her phone? Is "Install unknown apps" allowed? | A real account, a QR handshake and an install | Week 0 |
| Does a self-update install without a prompt on these phones? | A spike app that updates itself from a GitHub release | Before v1.1 |
| Is the on-device recogniser available for hi-IN and en-IN, and does it work in airplane mode with no network traffic from Homie? | `isOnDeviceRecognitionAvailable` and per-app network accounting | Week 0 (D4) |
| Which script does engine A return, and do language switching and name hints help? | 60 sentences per speaker | Week 0 |
| How fast, how hot and how memory-hungry is engine B? Which Hinglish model is best? | The same recordings through each model, release build | Week 0 (D5) |
| Is voice accuracy good enough: 8 in 10 right on the first card, 9 in 10 in the top three? | 60 sentences from each of two speakers, 40 in a quiet room and 20 in the kitchen | Week 0 |
| How fast is a scan of 3,000 phonetic keys? Does the platform SQLite support FTS5? | A timer and a small SQL script in the spike | Week 0 |
| Does a local Hindi voice exist, and does she find it clear? | `getVoices`, `isNetworkConnectionRequired`, 10 answers | Week 0 |
| Do the native libraries load without the 16 KB warning? What is the real app size? | `zipalign -c -P 16`, `apkanalyzer` | Week 0 |
| Does SigLIP 2 beat plain colour on 50 real photos of kurtas, sarees, steel containers and packets? | An in-house photo set | Before v1.3 |
| Which language and script does she speak and read? What are her words for places? Are the labels clear? Which button size works (56, 72 or 96 dp)? | The mother's session, 30 to 60 minutes, paper notes | Week 0 |
| Photo first or voice first for put-away? | Ask her | Week 0 (D10) |
| Do the phones find each other on the home router? Does a foreground service survive overnight? | Two-phone spikes | Before v1.2 and v1.3 |
| When is a record "possibly out of date"? | Start at six months for stored things and one month for things in daily use; adjust from our own household | v1.1 |
| Is "Homie" the final name? | Decide before the first public release | v1.0 |

## 12. Glossary

| Term | Meaning |
|---|---|
| **Item** | One thing the household owns, or a group of identical things |
| **Place** | A spot where things are kept. Places nest: a shelf is inside a cupboard inside a room |
| **Container** | A place you can pick up, such as a box, trunk or bag. Tracked by a description of its contents |
| **Node** | One row in the tree: a room, shelf, box or item |
| **History** | The list of places a thing has been, with dates |
| **Last seen** | The newest history entry: where the thing is now, as far as Homie knows |
| **Confirmed** | Someone tapped "still here", so the record is fresh without the thing having moved |
| **Stale** | Not moved or confirmed for long enough that the answer should be doubted |
| **Rakh diya** | "Put away." The first home button |
| **Kahan hai** | "Where is it?" The second home button |
| **Confirm card** | The one card that shows the photo, item and place, is read aloud, and is saved only after "हाँ" |
| **ध्यान दें (attention list)** | A list of things that expire soon, were not found, or may be out of date |
| **Alias** | One spelling of a name (English, Devanagari or Roman). A correction adds an alias |
| **Phonetic key** | A short code that makes "charger" and "चार्जर" look alike, so search works across scripts |
| **Engine A, engine B** | The two speech engines: Android's on-device recogniser, and whisper.cpp with a Hinglish model |
| **Tier 0, 1, 2** | The optional AI levels: no model files; a 185 MB image-naming model; a 738 MB small vision-language model |
| **Sync-ready** | A data model with random ids, clocks and a change log, so two phones can merge later without losing data |
| **Week 0** | The test week before v1.0, on the two real phones. It is not a release |
| **Developer verification** | Google's rule, starting globally in January 2027, that apps on certified phones must come from a registered developer |
| **Signing key** | The private key that signs every release. Updates only install if signed with the same key |
| **Find Hub** | Google's app for finding devices and, now, things Gemini has been told to remember |
