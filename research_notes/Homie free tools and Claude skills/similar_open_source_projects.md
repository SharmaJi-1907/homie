# Similar open-source and self-hosted projects: home inventory, storage boxes, pantry/grocery tracking and digital wardrobes (state as of 30 November 2026)

Method note. Stars, licence, language, archived flag and last-push date come from GitHub's public repository search API, queried on 2026-11-30. Release dates come from each repository's `releases.atom` feed. Feature claims were read from each project's own README, docs, LICENSE file and schema files (fetched raw or by sparse clone on 2026-11-30), not from aggregators, unless a line says otherwise. "UNVERIFIED" marks anything I could not confirm at a primary source. Star counts for the small projects change quickly.

## 1. Verify and describe: Homebox (original and fork), Ferret, OpenBin, InventoryWare, Pantry Raider, Grocy

### Takeaway
All six exist and their canonical repositories are confirmed below, but two claims in the earlier note need correcting: Pantry Raider is not open source (PolyForm Noncommercial), and InventoryWare's "MIT" claim has no LICENSE file behind it. Ferret (MIT, one month old, 23 stars) is the closest existing project to the planned app: local-models-only AI, photo/barcode/room-scan capture, QR labels, "where's the drill?" search and a "last seen" feature.

### Cited Findings

#### Summary table (all figures as of 2026-11-30)

| Project | Canonical repo | Licence | Stack | Stars | Last release | AI, and can it be fully local? |
|---|---|---|---|---|---|---|
| Homebox (original) | [hay-kot/homebox](https://github.com/hay-kot/homebox) | AGPL-3.0 | Go | 3,000 | v0.10.3, 2024-01-04; archived | None |
| Homebox (maintained) | [sysadminsmedia/homebox](https://github.com/sysadminsmedia/homebox) | AGPL-3.0 | Go, SQLite, embedded web UI | 8,014 | v0.27.1, 2026-10-23 | None in core; third-party Homebox Companion adds it |
| Ferret | [ferret-project/ferret](https://github.com/ferret-project/ferret) | MIT | TypeScript: Hono, Drizzle + SQLite, React 19 PWA | 23 | "Ferret 2026.11.31", 2026-11-27 | Optional; own model servers only (Ollama, OpenAI-compatible, docling) |
| OpenBin | [akifbayram/openbin](https://github.com/akifbayram/openbin) | AGPL-3.0 | TypeScript: React 18, Express 4, SQLite | 6 | v0.2.9, 2026-05-06 | Optional, bring your own key: OpenAI, Anthropic, Gemini or "openai-compatible" endpoint; local use not documented |
| InventoryWare | [make-ware/inventory-ware](https://github.com/make-ware/inventory-ware) | README says MIT; no LICENSE file | TypeScript: Next.js 16, PocketBase, `iw` CLI | 3 | v0.9.0, 2026-09-22 | Optional; OpenAI or Gemini; `AI_BASE_URL` can point at a "local server" |
| Pantry Raider | [Syracuse3DPrintingOrg/PantryRaider](https://github.com/Syracuse3DPrintingOrg/PantryRaider) | PolyForm Noncommercial 1.0.0 (source-available, not open source) | Python, on top of Grocy | 19 | v0.21.152, 2026-11-07 | Optional; Ollama (fully local), Gemini (default cloud), OpenAI, Anthropic |
| Grocy | [grocy/grocy](https://github.com/grocy/grocy) | MIT | PHP 8.5, SQLite | 9,718 | 4.7.1, 2026-09-04 | None |

#### Homebox
- The original `hay-kot/homebox` is archived: AGPL-3.0, Go, 3,000 stars, last release v0.10.3 on 2024-01-04, last push 2024-06-11 — [Source](https://github.com/hay-kot/homebox); [Releases](https://github.com/hay-kot/homebox/releases)
- Its discussion pages state the repository was archived on June 12, 2024 and is read-only — [Source](https://github.com/hay-kot/homebox/discussions/862)
- The maintained continuation is `sysadminsmedia/homebox` ("A continuation of HomeBox the inventory and organization system built for the Home User"): AGPL-3.0, Go, 8,014 stars, created 2024-06-17, last commit 2026-11-21 UTC. GitHub does not flag it as a fork; it is a separate repository — [Source](https://github.com/sysadminsmedia/homebox)
- Latest releases: v0.27.1 on 2026-10-23 (security release patching a NodeJS vulnerability) and v0.27.0 on 2026-10-17 (search tokenisation, optional Meilisearch backend, 15 security advisories fixed) — [Source](https://github.com/sysadminsmedia/homebox/releases)
- The README says Homebox "is written in Go", uses "SQLite and an embedded Web UI", and idles at "less than 50MB for the whole container" — [Source](https://github.com/sysadminsmedia/homebox#readme)
- awesome-selfhosted lists it as "HomeBox (SysAdminsMedia)", AGPL-3.0, Docker/Go — [Source](https://github.com/awesome-selfhosted/awesome-selfhosted#inventory-management)
- Homebox core has no AI features: a search of its English docs for AI, LLM, Ollama and OpenAI finds only a line about AI-assisted security reports — [Source](https://github.com/sysadminsmedia/homebox/tree/main/docs/src/content/docs/en)
- The only Homebox issue with "AI" in its title is #685 "An AI feature that would be amazing" (2025-05-09), closed with 2 thumbs-up — [Source](https://github.com/sysadminsmedia/homebox/issues/685)
- Homebox does barcode lookups against Open Food Facts, Open Beauty Facts and Open Products Facts (setting `HBOX_BARCODE_OPEN_FOOD_FACTS_CONTACT`) — [Source](https://github.com/sysadminsmedia/homebox/blob/main/docs/src/content/docs/en/quick-start/configure/index.mdx)
- Companion app: Homebox Companion (`Duelion/homebox-companion`) is GPL-3.0, Python, 425 stars, created 2025-11-28, latest v3.2.2 on 2026-11-06 — [Source](https://github.com/Duelion/homebox-companion)
- Its README says "Not affiliated with the Homebox project. This is an unofficial third-party companion app." — [Source](https://github.com/Duelion/homebox-companion#readme)
- Homebox Companion uses LiteLLM to call AI providers; the default needs an OpenAI key ("no local AI model is required"), other providers are "experimental", and local models can be run with "Ollama, LM Studio, or vLLM" — [Source](https://github.com/Duelion/homebox-companion#readme)
- Homebox Companion features: multi-image analysis, up to 30 detection requests in parallel, an AI chat with 24 tools, and QR scanning that "only works over HTTPS" — [Source](https://github.com/Duelion/homebox-companion#readme)
- `oangelo/homebox-mcp` is a small MIT Python MCP server for Homebox (5 stars, last push 2026-02-02) — [Source](https://github.com/oangelo/homebox-mcp)

#### Ferret
- Canonical repository confirmed: `ferret-project/ferret`, MIT, TypeScript, 23 stars, created 2026-10-31, last commit 2026-11-29 — [Source](https://github.com/ferret-project/ferret)
- Latest release is "Ferret 2026.11.31" on 2026-11-27 — [Source](https://github.com/ferret-project/ferret/releases)
- The Docker Hub page cited in the earlier note (`ferretproject/ferret`) is the project's own image mirror; the README names both `ghcr.io/ferret-project/ferret` and Docker Hub — [Source](https://github.com/ferret-project/ferret#readme)
- The earlier description is accurate: "Snap a photo, scan a barcode, or photograph a whole room and pick what to keep" and "Print labels for boxes and shelves; scan one to see what's inside." — [Source](https://github.com/ferret-project/ferret#readme)
- Stack: Hono API, Better Auth, Drizzle + SQLite, an MCP server, and a React 19 + Vite + Tailwind v4 PWA; one Docker container — [Source](https://github.com/ferret-project/ferret#readme)
- AI is optional and local by design: "Point it at your own models (Ollama, any OpenAI-compatible server, docling) for suggestions from photos, receipts read for you, Ask Ferret and search by meaning. Nothing is applied without a tap." — [Source](https://github.com/ferret-project/ferret#readme)
- Each AI feature turns on only when its endpoint is set: `VISION_URL` (photos, room scans), `CHAT_URL` (Ask Ferret, receipts), `QDRANT_URL` + embedding model (smart search), `RERANK_URL`, `DOCLING_URL` (documents), `SPEECH_URL` (speech to text). Without them Ferret is a plain inventory — [Source](https://ferret-demo.digitalempire.us/docs/hosting/ai)
- The AI docs name `qwen3-vl:8b` and `qwen3-embedding`, mention a "home GPU", and say "nothing about your things is sent to an outside AI service" — [Source](https://ferret-demo.digitalempire.us/docs/hosting/ai)
- Speech to text exists but is narrow: an OpenAI-compatible Whisper server lets you "say a thing's name on a walkthrough" — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/hosting/configuration.md)
- Room scan: "Photograph a room once and Ferret lists what's in it"; a box works too ("Scan what's inside"); processing takes "a few minutes a photo" in the background — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/room-scan.md)
- Search accepts questions as typed: "where did I put the dyson?"; "Ask Ferret" answers in plain words — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/finding-things.md)
- "Last seen" is a built-in feature: a thing counts as seen when someone scans its code, taps "Still here", or checks it in a room review; its page shows "Seen 3 days ago by Sam" — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/room-review.md)
- Other features: built-in MCP server with 56 tools, households with owner/admin/member/viewer roles, uploads encrypted at rest, nightly backups, installable offline PWA, stock and shopping list, lending, maintenance, warranties, insurance report — [Source](https://github.com/ferret-project/ferret#readme)
- Ferret runs on "a Raspberry Pi 4 or 5 on a 64-bit OS" and "uses about 150 MB of memory when idle" (the app itself, not the models) — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/hosting/install.md)
- English is the only language maintained in the repository; other languages come from community translation on Weblate — [Source](https://github.com/ferret-project/ferret#readme)
- A search of Ferret's docs finds no wardrobe/clothes feature and no food-expiry feature; "expires" appears only for warranties and certificates — [Source](https://github.com/ferret-project/ferret/tree/HEAD/apps/docs/guide)

#### OpenBin
- Canonical repository confirmed: `akifbayram/openbin`, AGPL-3.0, TypeScript, created 2026-02-15, last commit 2026-11-19; the GitHub page shows 6 stars, 9 forks and 1,336 commits; website openbin.app — [Source](https://github.com/akifbayram/openbin)
- Latest tagged release is v0.2.9 on 2026-05-06, six months behind the latest commit — [Source](https://github.com/akifbayram/openbin/releases)
- The earlier description is accurate: "Organize physical storage bins with QR codes, photo recognition, and multi-user collaboration"; "AI assisted autofill — Capture photos, and the assistant autofills the items in each bin. Bring your own AI." — [Source](https://github.com/akifbayram/openbin#readme)
- Stack: "Single Node.js process. All data lives in one SQLite file and a photos directory"; React 18, Vite 5, Tailwind 4, Express 4, better-sqlite3, JWT auth — [Source](https://github.com/akifbayram/openbin#readme)
- AI providers are `openai`, `anthropic`, `gemini`, or `openai-compatible` with a custom `AI_ENDPOINT_URL`; "AI is optional. Connect your own API key or have an admin set a server-wide key." — [Source](https://openbin.app/docs/guide/ai/)
- Neither the README nor the AI docs page mentions Ollama, LM Studio or any local model — [Source](https://openbin.app/docs/guide/ai/)
- Other features: natural-language commands ("Add batteries to the tools bin"), AI reorganisation of bins/areas/tags, MCP server, "Full JSON/CSV/ZIP export with photos" — [Source](https://github.com/akifbayram/openbin#readme)
- The docs landing page says "When your hands are full, dictate items by voice instead" and offers a hosted cloud with a free tier — [Source](https://openbin.app/docs/)
- The README carries an "AI Disclosure": "Most of this codebase—features, tests, documentation—was written by AI. A human directs architecture, priorities, and design decisions but has not reviewed most code line-by-line." — [Source](https://github.com/akifbayram/openbin#readme)
- Stored AI keys are plaintext unless `AI_ENCRYPTION_KEY` is set ("Without this, keys are stored as plaintext in the database") — [Source](https://openbin.app/docs/guide/ai/)
- The default `MAX_PHOTOS_PER_BIN` is 1 and the default AI rate limit is 30 requests per hour per user — [Source](https://github.com/akifbayram/openbin#readme)

#### InventoryWare
- The Unraid listing cited earlier is a downstream template. It points to the canonical repository `make-ware/inventory-ware` and the Docker image `dastron/inventory-ware` — [Source](https://ca.unraid.net/apps/inventoryware-1lsq8ae1slgk9m)
- Repository facts: TypeScript, 3 stars, created 2026-01-21, latest release v0.9.0 on 2026-09-22, last commit 2026-09-22 UTC — [Source](https://github.com/make-ware/inventory-ware)
- Licence problem: the README ends "MIT License - see LICENSE file for details", but the repository root has no LICENSE file and GitHub reports no licence — [Source](https://github.com/make-ware/inventory-ware)
- Stack: Next.js 16+ webapp with shadcn/ui, PocketBase backend, shared Zod schemas, and an `iw` CLI (also via Homebrew) — [Source](https://github.com/make-ware/inventory-ware#readme)
- The AI claim is accurate: "Image analysis runs against OpenAI or Google Gemini"; default models `gpt-5.4-2026-03-05` and `gemini-3.5-flash`; with no key "the app runs normally but the AI routes return `503 AI_NOT_CONFIGURED`" — [Source](https://github.com/make-ware/inventory-ware#readme)
- `AI_BASE_URL` can "Point at a compatible endpoint (proxy, Azure, local server)"; the Unraid listing gives Ollama at `http://YOUR-SERVER-IP:11434/v1` as the example — [Source](https://ca.unraid.net/apps/inventoryware-1lsq8ae1slgk9m)
- It ships a prompt benchmark: `yarn benchmark` "runs the production analysis path over the committed cases" and writes a scored per-model report — [Source](https://github.com/make-ware/inventory-ware#readme)
- The README does not mention QR codes — [Source](https://github.com/make-ware/inventory-ware#readme)

#### Pantry Raider
- Canonical repository confirmed: `Syracuse3DPrintingOrg/PantryRaider`, Python, 19 stars, created 2026-06-06, last push 2026-11-27, latest release v0.21.152 on 2026-11-07 — [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider)
- It is not open source: "Pantry Raider is source-available under the PolyForm Noncommercial License 1.0.0: free for personal, educational, and non-commercial use." — [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider#readme)
- The LICENSE file confirms PolyForm Noncommercial 1.0.0 for the server and web app, with the ESP32 firmware folder under GPL-3.0-or-later — [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider/blob/HEAD/LICENSE)
- The "Grocy plus AI photo import" description is accurate: "Pantry Raider uses Grocy as its inventory backbone" and adds "AI-powered photo import: photograph a pile of groceries and get them all queued for review at once" — [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider#readme)
- AI providers: Ollama ("Yes, fully local", e.g. `gemma4:e4b`), Gemini, OpenAI, Anthropic. "The default cloud model is Gemini 3.8 Flash"; with Ollama "Photo analysis quality is lower than cloud models but functional for most food items." — [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider#readme)
- A `with-ollama` Docker Compose profile bundles Ollama; "Pantry Raider can run entirely offline if you use Ollama." — [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider#readme)
- Standout features: receipt import, barcode lookup through Open Food Facts with optional LLM clean-up, an editable expiry-defaults table where "a product you keep throwing out gets shorter dates on its own", a "sniff test" that keeps food 1, 3 or 5 more days, waste tracking, and a Raspberry Pi kitchen-screen mode — [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider#readme)
- It describes itself as "Public beta (0.21)" with "rough edges and occasional breaking changes" — [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider#readme)

#### Grocy
- Canonical repository: `grocy/grocy`, MIT, 9,718 stars, last push 2026-11-13; latest release 4.7.1 on 2026-09-04 (4.7.0 on 2026-08-28, 4.6.0 on 2026-03-06) — [Source](https://github.com/grocy/grocy); [Releases](https://github.com/grocy/grocy/releases)
- "Grocy is technically a pretty simple PHP application"; it requires "PHP 8.5 (with SQLite 3.40+)" — [Source](https://github.com/grocy/grocy#readme)
- "The web frontend uses exactly this API for pretty much everything. So everything you can do there is also possible via the API." — [Source](https://github.com/grocy/grocy#readme)
- Grocy has no built-in AI. All six issues with AI in the title are closed (for example #2831 "AI Receipt Scanning and Barcode Linking", #2486 "Fridge camera with ai object recognition") — [Source](https://github.com/grocy/grocy/issues/2831); [Source](https://github.com/grocy/grocy/issues/2486)
- AI for Grocy comes from add-ons: Pantry Raider (above) and Grocy Fridge Scanner, an Android app where "Gemma 4 E2B runs entirely on your phone with GPU acceleration. No cloud, no data leaves your device" — [Source](https://github.com/chartmann1590/GrocyFridgeScanner#readme)
- Pantry Raider's README warns Grocy users to update because of a PHP flaw "being attacked" in October 2026 (it cites CVE-2026-109618 and CVE-2026-109619; I did not check these IDs against a CVE database) — [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider#readme)
- The same month Snipe-IT shipped "v8.8.3 - Docker Alpine PHP2SHELL security patch" and Homebox noted it "does not leverage PHP and therefore was not affected by the PHP2Shell vulnerability" — [Source](https://github.com/grokability/snipe-it/releases); [Source](https://github.com/sysadminsmedia/homebox/releases/tag/v0.27.1)

### Inferences
- The earlier note's "odd sources" were downstream listings of real projects. Docker Hub (Ferret) and the Unraid template (InventoryWare) both lead back to the repositories above; for Homebox the canonical maintained project is `sysadminsmedia/homebox`, not any personal fork.
- Four of the six (Ferret, OpenBin, InventoryWare, Pantry Raider) are very small, 2026-born projects with 3 to 23 stars. They are useful as idea sources, not as evidence of proven demand; Homebox (8,014 stars) and Grocy (9,718) are the established ones, and neither has AI in core.
- Only Ferret and Pantry Raider document a fully local AI path explicitly. OpenBin and InventoryWare can probably reach Ollama through their OpenAI-compatible endpoint settings, but neither project documents or tests that.
- Ferret needs up to six separately run model endpoints for its full AI feature set, which is a real setup burden for a household user and an opening for a bundled, zero-configuration approach.
- InventoryWare should be treated as "licence unclear" until a LICENSE file appears; do not copy code from it.

### Gaps
- Homebox's frontend framework was not re-verified in this pass (the README only says "embedded Web UI").
- Whether OpenBin's voice dictation uses the browser's speech recognition or an AI service is UNVERIFIED; only the docs landing page mentions it.
- Whether OpenBin and InventoryWare actually work against Ollama is UNVERIFIED.
- An iOS App Store listing "Manager for Homebox" and a `homebox_ai_frontend` project (said to use Ollama) appeared in search results only; their licences and status are UNVERIFIED.
- Ferret's real-world AI accuracy and its speed on Raspberry Pi-class hardware are not documented.

## 2. Other relevant projects (recipes/grocery, asset trackers, wardrobes, expiry trackers, voice-first tools, local-AI reference architectures)

### Takeaway
The neighbouring space is crowded but split by domain: grocery/recipe apps, asset trackers, wardrobe apps and document tools each solve one slice, and almost all the mature ones are AGPL or GPL. Two more close competitors surfaced that were not in the brief: Kept (AGPL, 652 stars in two months) and Home Organizer "HO-AI" (GPL, a Home Assistant voice inventory with local or cloud AI).

### Cited Findings

#### Catalogue (as of 2026-11-30)

| Project | Repo | Licence | Stack | Stars | Last release | AI | Relevance |
|---|---|---|---|---|---|---|---|
| KitchenOwl | [TomBursch/kitchenowl](https://github.com/TomBursch/kitchenowl) | AGPL-3.0 | Flutter (Dart) + Flask | 3,900 | v0.8.1, 2026-11-08 | LiteLLM for ingredient parsing and recipe generation | Grocery list, recipes, expenses; no pantry |
| Mealie | [mealie-recipes/mealie](https://github.com/mealie-recipes/mealie) | AGPL-3.0 | Python API + Vue | 14,046 | v3.31.0, 2026-11-13 | Any OpenAI-compatible API, including Ollama | Recipes, meal plan, shopping list |
| Tandoor | [TandoorRecipes/recipes](https://github.com/TandoorRecipes/recipes) | AGPL-3.0 + Commons Clause | (GitHub reports HTML) | 8,755 | 2.7.8, 2026-11-24 | AI providers set in the web UI | Recipes, meal plan, shopping |
| InvenTree | [inventree/InvenTree](https://github.com/inventree/InvenTree) | MIT | Python/Django, REST, plugins | 7,926 | 1.7.4, 2026-11-24 | None found | Part vs stock item model |
| Snipe-IT | [grokability/snipe-it](https://github.com/grokability/snipe-it) | AGPL-3.0 | PHP | 15,284 | v8.8.4, 2026-11-20 | None found | IT assets, check-out, kits |
| Shelf.nu | [Shelf-nu/shelf.nu](https://github.com/Shelf-nu/shelf.nu) | AGPL-3.0 with a carve-out | TypeScript, React Router 7 | 3,062 | Shelf@2.6.0, 2026-11-20 | None found | QR tags, custody, bookings |
| Part-DB | [Part-DB/Part-DB-server](https://github.com/Part-DB/Part-DB-server) | AGPL-3.0 | PHP | 1,872 | 2.21.3, 2026-11-28 | AI extraction from shop pages and PDFs; MCP | Electronics parts |
| Koillection | [benjaminjonard/koillection](https://github.com/benjaminjonard/koillection) | MIT | PHP | 1,361 | 1.8.6, 2026-11-14 | None | Collections |
| Kept | [keptinventory/kept](https://github.com/keptinventory/kept) | AGPL-3.0 | TypeScript (Fastify, React, Postgres) | 652 | 1.14.8, 2026-11-25 | Optional; cloud providers or Ollama; MCP | Home inventory, 3D map, QR |
| Attic | [lmmendes/attic](https://github.com/lmmendes/attic) | MIT | Go | 177 | v2.8.1, 2026-10-29 | None | Home inventory, custom fields |
| Home Organizer (HO-AI) | [GuyAzria/home-organizer](https://github.com/GuyAzria/home-organizer) | GPL-3.0 | Python, Home Assistant integration | 49 | last push 2026-11-11 | Local (Ollama), cloud or hybrid | Voice inventory, expiry, receipts |
| WhereIsIt | [D3L05/homeassistant-whereisit](https://github.com/D3L05/homeassistant-whereisit) | none detected | FastAPI, SQLite, Lit | 9 | last push 2026-09-15 | None | Units, boxes, items, QR |
| Wardrowbe | [Anyesh/wardrowbe](https://github.com/Anyesh/wardrowbe) | MIT | FastAPI, Next.js, Postgres, Redis | 876 | v1.14.0, 2026-11-21 | Ollama recommended; any OpenAI-compatible API | Wardrobe |
| Libre Closet | [Lazztech/Libre-Closet](https://github.com/Lazztech/Libre-Closet) | AGPL-3.0 | TypeScript, SQLite or Postgres, PWA | 425 | v0.6.0, October 2026 | Background removal only | Wardrobe |
| Grocy Fridge Scanner | [chartmann1590/GrocyFridgeScanner](https://github.com/chartmann1590/GrocyFridgeScanner) | README says MIT; none detected | Kotlin, Android | 0 | build 4, 2026-11-07 | On-device Gemma | Fridge photo to Grocy |
| Barcode Buddy | [Forceu/barcodebuddy](https://github.com/Forceu/barcodebuddy) | AGPL-3.0 | PHP | 614 | last push 2026-09-25 | None | Barcode front end for Grocy |
| Immich | [immich-app/immich](https://github.com/immich-app/immich) | AGPL-3.0 | TypeScript + Python ML service | 120,451 | v3.4.2, 2026-11-18 | Local ML by default | Reference architecture |
| Paperless-ngx | [paperless-ngx/paperless-ngx](https://github.com/paperless-ngx/paperless-ngx) | GPL-3.0 | Python | 48,789 | v3.5.1, 2026-11-18 | Optional; Ollama or OpenAI-like | Documents and warranties |
| paperless-ai | [clusterzx/paperless-ai](https://github.com/clusterzx/paperless-ai) | MIT | TypeScript | 6,180 | v4.8.1, 2026-11-29 | Ollama (fully local) and cloud | Document tagging and Q&A |
| paperless-gpt | [icereed/paperless-gpt](https://github.com/icereed/paperless-gpt) | MIT | Go | 2,860 | v0.31.0, 2026-10-14 | OpenAI or Ollama | LLM OCR, custom fields |

#### Grocery and recipe apps
- KitchenOwl is "a smart self-hosted grocery list and recipe manager" with "Native Mobile/Web/Desktop apps" and "Partial offline support"; it has expense tracking but no pantry — [Source](https://github.com/TomBursch/kitchenowl#readme)
- KitchenOwl's LLM settings are `LLM_MODEL`, `LLM_API_URL` and `LLM_RECIPE_GENERATION`, with provider keys per the LiteLLM docs — [Source](https://github.com/TomBursch/kitchenowl/blob/HEAD/docs/docs/self-hosting/advanced.md)
- "Mealie works with any OpenAI-compatible API"; for Ollama, set `base_url` to `http://localhost:11434/v1`. AI is used for recipe-from-image, recipe-from-video transcription and ingredient parsing, and stays off until a default provider is set — [Source](https://github.com/mealie-recipes/mealie/blob/HEAD/docs/docs/documentation/getting-started/installation/ai-providers.md)
- Tandoor: "Most AI features are configured through the AI Provider settings in the Tandoor web interface"; `AI_ALLOWED_URLS` restricts custom AI servers to prevent SSRF — [Source](https://github.com/TandoorRecipes/recipes/blob/HEAD/docs/system/configuration.md)
- Tandoor's licence file is the "Commons Clause" condition on top of the GNU AGPL v3 — [Source](https://github.com/TandoorRecipes/recipes/blob/HEAD/LICENSE.md)

#### Asset and collection trackers
- InvenTree "provides powerful low-level stock control and part tracking" on "a Python/Django database backend" with a REST API and plugin interface — [Source](https://github.com/inventree/InvenTree#readme)
- Shelf.nu offers QR asset tags, bookings, custody tracking, "Hierarchical locations (buildings, floors, rooms, shelves)" with GPS tagging, kits, and a scanner with bulk actions — [Source](https://github.com/Shelf-nu/shelf.nu#readme)
- Shelf.nu's LICENSE puts the `apps/companion/` directory under a separate licence and the rest under AGPLv3 — [Source](https://github.com/Shelf-nu/shelf.nu/blob/HEAD/LICENSE)
- Part-DB generates barcodes and labels "for parts and storage locations", extracts part data from shop websites and PDF datasheets with AI, and has an "MCP Server for letting AI agents and chats access your Part-DB instance" — [Source](https://github.com/Part-DB/Part-DB-server#readme)
- Koillection "doesn't come with pre-built metadata download. But you can tailor your own HTML scraper" — [Source](https://github.com/benjaminjonard/koillection#readme)
- Attic has nested locations, "Hierarchical categories and locations; child categories inherit their ancestors' custom fields", typed custom attributes, AND/OR filters and import plugins (Google Books, TMDB, BoardGameGeek, IGDB, Rebrickable) — [Source](https://github.com/lmmendes/attic#readme)

#### Kept (not in the brief; a close competitor)
- Kept is "A self-hosted, open-source inventory of everything you own and where it is": AGPL-3.0, TypeScript, 652 stars, created 2026-09-25, release 1.14.8 on 2026-11-25 — [Source](https://github.com/keptinventory/kept)
- "Nothing leaves it unless you turn it on: no telemetry, the update check off by default, the AI provider yours to choose." — [Source](https://github.com/keptinventory/kept#readme)
- Its AI provider can be "OpenAI, Anthropic, Google, OpenRouter, Groq, or an OpenAI-compatible server such as Ollama"; a `compose.full.yaml` adds Ollama for local AI — [Source](https://github.com/keptinventory/kept#readme)
- Features: locations, places, boxes and things with photos, documents, purchases, tags, custom fields and quantities; a 3D map; "A short ID and a QR code for every box"; scan sessions that "count a shelf, pack a box or move a pile in one go"; lending; an MCP server; installs as an offline-capable app — [Source](https://github.com/keptinventory/kept#readme)
- Kept "imports from Homebox, LubeLogger and spreadsheets" and integrates with Home Assistant and Paperless-ngx — [Source](https://github.com/keptinventory/kept#readme)
- The repository contains a `CLA.md` (contributor licence agreement) — [Source](https://github.com/keptinventory/kept)
- Kept's stack is TypeScript with Fastify, React and Postgres (repository topics listed in its settings runbook; the compose file uses a Postgres database) — [Source](https://github.com/keptinventory/kept/blob/HEAD/docs/runbooks/repo-settings.md)
- Kept's README lists its languages as "Arabic (right to left), English, French, German, Italian, Spanish, Ukrainian" and more — [Source](https://github.com/keptinventory/kept#readme)

#### Digital wardrobe apps
- Wardrowbe: "Self-hosted wardrobe management with AI-powered outfit recommendations. Take photos of your clothes, let AI tag them, and get daily outfit suggestions based on weather and occasion." — [Source](https://github.com/Anyesh/wardrowbe#readme)
- Wardrowbe "Works with any AI - OpenAI, Ollama, LocalAI, or any OpenAI-compatible API"; Ollama is "Recommended for Self-Hosting ... Free, runs locally, no API key needed, works offline" (example model `gemma3:latest`, 3.4 GB) — [Source](https://github.com/Anyesh/wardrowbe#readme)
- Wardrowbe needs "about 4GB of RAM (with local Ollama models)" and its multi-arch images run "on a Raspberry Pi 5 too" — [Source](https://github.com/Anyesh/wardrowbe#readme)
- Wardrowbe features: wear tracking, wash tracking, family support, analytics, scheduled outfit notifications; architecture is Next.js + FastAPI + SQLAlchemy + PostgreSQL + Redis — [Source](https://github.com/Anyesh/wardrowbe#readme)
- Libre Closet: catalogue clothes, outfit builder, outfit scheduling with weather, automatic image background removal, "Offline-ready PWA", "SQLite by default", one container — [Source](https://github.com/Lazztech/Libre-Closet#readme)
- A third wardrobe app moved to Codeberg: the GitHub copy `3urobeat/wardrobe` (AGPL-3.0) says "Repo migrated to Org" — [Source](https://github.com/3urobeat/wardrobe); [Codeberg](https://codeberg.org/wardrobe-hq/wardrobe)

#### Expiry and pantry trackers
- Grocy Fridge Scanner photographs a fridge, runs Gemma on the phone (about 1.5 GB model download), shows proposed changes for review and syncs to Grocy over its REST API — [Source](https://github.com/chartmann1590/GrocyFridgeScanner#readme)
- Barcode Buddy is a "Barcode system for Grocy" (AGPL-3.0, 614 stars) — [Source](https://github.com/Forceu/barcodebuddy)
- Pantrie is "A modern ErP designed to work with Mealie" (MIT, 4 stars, no releases, last push 2026-08-27) — [Source](https://github.com/untraceablez/pantrie)
- KitchenOwl's "Integrated Pantry List" request has been open since 2022-02-09 with 10 thumbs-up — [Source](https://github.com/TomBursch/kitchenowl/issues/10)

#### Voice-first and "where did I put it" projects
- Home Organizer (HO-AI) calls itself "The complete AI-powered home inventory & smart voice assistant system for Home Assistant", with "nested folders, live stock tracking, receipt scanning with price and expiry tracking" — [Source](https://github.com/GuyAzria/home-organizer#readme)
- HO-AI's AI processing mode is "Local: your own Ollama · Cloud: Gemini, OpenAI or Claude · Hybrid: local for chat, cloud for photos" — [Source](https://github.com/GuyAzria/home-organizer#readme)
- HO-AI voice works through Home Assistant's conversation agent: "Add 3 batteries to the kitchen drawer", "Put M6 and M8 screws in box 1" — [Source](https://github.com/GuyAzria/home-organizer#readme)
- HO-AI's Android companion uses "Free speech recognition - Google's engine ... No paid Whisper", and exists partly because "Modern browsers often block camera and microphone access over local HTTP connections" — [Source](https://github.com/GuyAzria/home-organizer#readme)
- WhereIsIt is a Home Assistant add-on with storage units, boxes and items plus printable QR codes; its thread mentions no voice or AI — [Source](https://community.home-assistant.io/t/whereisit-know-exactly-where-everything-is/989689)

#### Local-AI reference architectures
- Immich: "The machine learning service is written in Python and uses FastAPI for HTTP communication"; it runs as a separate `immich-machine-learning` container; "All models are in ONNX format"; loaded models "are cached and reused across requests" — [Source](https://github.com/immich-app/immich/blob/HEAD/docs/docs/developer/architecture.mdx)
- Immich stores model settings in Postgres and attaches them to each ML request, and uses Redis (BullMQ) job queues so smart search runs after thumbnails are generated — [Source](https://github.com/immich-app/immich/blob/HEAD/docs/docs/developer/architecture.mdx)
- Immich's search docs list multilingual CLIP models (`nllb-clip-*`, `XLM-Roberta-*`, SigLIP2) with per-language tables that include Hindi; the top Hindi model is `nllb-clip-large-siglip__mrl` at 62.02% recall — [Source](https://docs.immich.app/features/searching)
- In Immich, `nllb` models expect the query in the user's configured language, while `xlm` and `siglip2` models understand any language; model sizes range from about 1,001 MiB (`ViT-B-32__laion2b-s34b-b79k`) to 3,854 MiB (`ViT-SO400M-16-SigLIP2-384__webli`) — [Source](https://docs.immich.app/features/searching)
- Paperless-ngx v3 has optional AI: `PAPERLESS_AI_ENABLED` "Defaults to false"; the LLM backend is "openai-like" or "ollama" ("If set to 'ollama', the AI features will be run locally on your machine") — [Source](https://github.com/paperless-ngx/paperless-ngx/blob/HEAD/docs/configuration.md)
- Paperless-ngx embeddings for RAG can use "openai-like", "huggingface" or "ollama" backends, defaulting to `sentence-transformers/all-MiniLM-L6-v2` for Hugging Face and `embeddinggemma` for Ollama — [Source](https://github.com/paperless-ngx/paperless-ngx/blob/HEAD/docs/configuration.md)
- Paperless-ngx AI suggestions "will always be 'opt-in'" and sit beside the older non-LLM classifier; a document chat answers questions across documents — [Source](https://github.com/paperless-ngx/paperless-ngx/blob/HEAD/docs/usage.md)
- paperless-ai fills in "title, tags, correspondent, document type, date and custom fields" and answers questions "with answers that cite their sources"; providers include "Ollama (fully local)"; OCR is local PaddleOCR; it can run without Paperless-ngx using a built-in archive — [Source](https://github.com/clusterzx/paperless-ai#readme)
- paperless-gpt does "LLM-Enhanced OCR" with OpenAI or Ollama, supports a self-hosted Docling server, and offers "Automatic Custom Field Generation" and per-document-type AI workflows — [Source](https://github.com/icereed/paperless-gpt#readme)

#### Curated list coverage
- awesome-selfhosted's "Inventory Management" section lists nine entries: Cannery, CellarBoss, DVinyl, HomeBox (SysAdminsMedia), Inventaire, Inventree, Open QuarterMaster, Part-DB and Spoolman — [Source](https://github.com/awesome-selfhosted/awesome-selfhosted#inventory-management)
- A keyword scan of the whole list on 2026-11-30 found entries for grocy, Mealie and Koillection, and none matching wardrobe, closet, pantry, Ferret, OpenBin or KitchenOwl — [Source](https://raw.githubusercontent.com/awesome-selfhosted/awesome-selfhosted/master/README.md)

### Inferences
- An MCP server has become a common feature in this category during 2026 (Ferret, OpenBin, Kept, Part-DB, paperless-ai all ship one). Offering one lets users bring any assistant without the app owning the chat UI.
- "OpenAI-compatible base URL" is the de facto integration contract for optional AI (Mealie, Wardrowbe, Kept, OpenBin, InventoryWare, Paperless-ngx). Supporting it costs little and covers Ollama, LM Studio and llama.cpp.
- Immich is the only project here where local ML is on by default with no key. Its pattern (separate Python FastAPI service, ONNX models, lazy download and cache, model choice stored as a setting) maps directly onto a Python/FastAPI app.
- Wardrowbe shows that a wardrobe app with local Ollama fits in about 4 GB RAM on a Raspberry Pi 5, which is a useful sizing data point for the planned hardware target.
- No wardrobe or pantry app appears in awesome-selfhosted, so the category is thinly covered by curated lists even though small projects exist.

### Gaps
- Tandoor's and Snipe-IT's frameworks were not re-verified in this pass; only language, licence and release data were.
- The Codeberg `wardrobe-hq/wardrobe` repository was not inspected (licence and activity UNVERIFIED there).
- Kept's item history and any "last seen" equivalent were not verified beyond the README phrase "with receipts, manuals, warranties and history".
- Invenicum (Apache-2.0, 30 stars), itemplus (MIT, 5 stars) and StoreIT (MIT, Rust PWA) were confirmed to exist via GitHub metadata but their features were not read.
- I found no reliable source for a dedicated open-source, voice-first "where did I put it" app outside Home Assistant.

## 3. What users most request or complain about

### Takeaway
The loudest signals are about effort and household adoption, not features: fast multi-item entry on a phone, sign-in and multi-user management, a clearer location model, and tolerant search. Explicit requests for AI are rare in the Homebox and Grocy trackers, yet AI add-ons attract users quickly, which suggests the demand is expressed by adoption rather than by issue votes.

### Cited Findings

#### Multi-user households and sign-in
- Homebox's most-upvoted issue of all is "Add OIDC SSO Support" (86 thumbs-up, completed) — [Source](https://github.com/sysadminsmedia/homebox/issues/6)
- "User/Account Management" is still open with 23 thumbs-up — [Source](https://github.com/sysadminsmedia/homebox/issues/439)
- Grocy's "Multiple Homes" request drew 24 thumbs-up and is closed — [Source](https://github.com/grocy/grocy/issues/644)
- A Grocy user on the Home Assistant forum: "it takes a lot of work, and if my partner isn't into it, I will soon give up also." — [Source](https://community.home-assistant.io/t/grocy-to-track-groceries-a-good-way/287063)

#### Bulk add and data-entry speed
- "An efficient data entry method with a minimal amount of steps is what's keeping me from deciding for homebox atm"; the author wants a phone capture app, a sticky "current location", photo-first capture and details added later on desktop — [Source](https://github.com/hay-kot/homebox/discussions/892)
- "Way to quickly add multiple items to a location (esp. on Mobile)" had 10 thumbs-up — [Source](https://github.com/sysadminsmedia/homebox/issues/316)
- A user with 3,000+ items: "It would be enormously helpful to be able to upload multiple images at once." — [Source](https://github.com/hay-kot/homebox/discussions/862)
- "Ability to add multiple photos at 1 time" (8 thumbs-up) and "Quick actions and bulk quick actions" (12 thumbs-up) were both completed in Homebox — [Source](https://github.com/sysadminsmedia/homebox/issues/317); [Source](https://github.com/sysadminsmedia/homebox/issues/18)
- Grocy's "Bulk/Batch edit/delete master data (especially products)" has been open since 2020 with 17 thumbs-up — [Source](https://github.com/grocy/grocy/issues/1020)

#### Nested locations and the item-versus-location question
- Grocy's "Sublocations" request has been open since 2019-12-31 with 20 thumbs-up — [Source](https://github.com/grocy/grocy/issues/481)
- Homebox's "Merge Locations/Items Into a Single 'Entity' type" got 18 thumbs-up and was completed in v0.26.0 — [Source](https://github.com/sysadminsmedia/homebox/issues/251)
- The 3,000-item user asked for guidance on whether "boxes be assets and their contents child assets or should boxes be locations?" — [Source](https://github.com/hay-kot/homebox/discussions/862)
- Homebox Companion users reported "Locations are limited to one-level depth" and trouble telling apart same-named locations under different parents — [Source](https://github.com/Duelion/homebox-companion/issues/52); [Source](https://github.com/Duelion/homebox-companion/issues/86)

#### Moving items
- "Allow moving all location items to a new location at once" (8 thumbs-up, completed) — [Source](https://github.com/sysadminsmedia/homebox/issues/513)
- "Ability to Move all Child Items when the Location of the Parent Item is Changed" (completed) — [Source](https://github.com/sysadminsmedia/homebox/issues/110)
- A WhereIsIt user had to "delete it from box X, and add it again to box Y" until the author added a move option — [Source](https://community.home-assistant.io/t/whereisit-know-exactly-where-everything-is/989689)

#### Search quality
- "Frequently I don't get results because of little things like I missed a capital letter or a hyphen." — [Source](https://github.com/hay-kot/homebox/discussions/862)
- "Cyrillic search problem" (7 thumbs-up) in the original Homebox — [Source](https://github.com/hay-kot/homebox/issues/480)
- Homebox v0.27.0 answered with "significant improvements to search, including tokenization ... and the ability to use Meilisearch as a backend" — [Source](https://github.com/sysadminsmedia/homebox/releases/tag/v0.27.0)

#### Barcode scanning
- Grocy's most-upvoted issue ever is "Open Food Fact Integration" (68 thumbs-up) — [Source](https://github.com/grocy/grocy/issues/158)
- Homebox: "USB barcode scanner support + global search" (10 thumbs-up) and "Add Barcode scanning for easy item creation" (7 thumbs-up, 17 comments), both completed — [Source](https://github.com/sysadminsmedia/homebox/issues/102); [Source](https://github.com/sysadminsmedia/homebox/issues/386)
- Still open in Homebox: when a scanned barcode is not found there is no way forward — [Source](https://github.com/sysadminsmedia/homebox/issues/1208)

#### Mobile experience
- "Camera fails to initialize on mobile (QR scan) until toggling between front/back sensors" is open with 11 comments — [Source](https://github.com/sysadminsmedia/homebox/issues/1290)
- "Package as PWA app for mobile use" was requested in the original Homebox — [Source](https://github.com/hay-kot/homebox/issues/354)
- Camera QR scanning needs HTTPS in Homebox Companion; on plain HTTP only a "Take Photo" fallback works — [Source](https://github.com/Duelion/homebox-companion#readme)

#### AI auto-fill from a photo
- Grocy's "OCR shopping receipts" request has been open since 2019 with 30 thumbs-up — [Source](https://github.com/grocy/grocy/issues/404)
- Homebox Companion, which exists only to add AI photo capture to Homebox, reached 425 stars within a year of its 2025-11-28 creation — [Source](https://github.com/Duelion/homebox-companion)
- Its users asked for more providers ("Supporting multiple providers", "Support Google Gemini API") and ARM64 support — [Source](https://github.com/Duelion/homebox-companion/issues/65); [Source](https://github.com/Duelion/homebox-companion/issues/82)
- Wardrowbe users asked to cancel "AI Analyzing" after upload and to edit AI-assigned tags — [Source](https://github.com/Anyesh/wardrowbe/issues/95); [Source](https://github.com/Anyesh/wardrowbe/issues/270)

#### Voice assistants
- Grocy's "Alexa / Google Home/Assistant support" request got 15 thumbs-up and 26 comments, and is closed — [Source](https://github.com/grocy/grocy/issues/236)
- KitchenOwl's "Google Assistant (Google Home) integration" is open with 9 thumbs-up — [Source](https://github.com/TomBursch/kitchenowl/issues/117)

#### Import and export
- "uploading via a CSV doesn't work as well as you have to manually assign the child assets" — [Source](https://github.com/hay-kot/homebox/discussions/862)
- Homebox documents that imports and exports "do not support attachments" and that CSV exports omit nested paths — [Source](https://github.com/sysadminsmedia/homebox/blob/main/docs/src/content/docs/en/advanced/import-csv.mdx)
- KitchenOwl's top request is "Mealie Integration" (19 thumbs-up) — [Source](https://github.com/TomBursch/kitchenowl/issues/90)

#### Labels, lending and maintenance
- "Better Labeling/Tagging" is open in Homebox with 12 thumbs-up and 24 comments — [Source](https://github.com/sysadminsmedia/homebox/issues/436)
- "Maintenance Plans (automated maintenance scheduling)" is Homebox's top open request (36 thumbs-up) — [Source](https://github.com/sysadminsmedia/homebox/issues/172)
- "Reminder about lent objects" is open with 10 thumbs-up — [Source](https://github.com/sysadminsmedia/homebox/issues/74)
- "Lost item page if a QR code is scanned but user is not signed in" is open — [Source](https://github.com/sysadminsmedia/homebox/issues/13)

#### Setup, upgrades and data safety
- "it's currently VERY easy to accidentally overwrite data if you forget to refresh a page." — [Source](https://github.com/hay-kot/homebox/discussions/862)
- Homebox v0.26.0 required a new mandatory setting (`HBOX_AUTH_API_KEY_PEPPER`), and its notes say "We recommend skipping direct to v0.26.1" — [Source](https://github.com/sysadminsmedia/homebox/releases/tag/v0.26.0)
- A v0.24.0 bug where a PDF attachment froze the item page drew 12 thumbs-up and 24 comments — [Source](https://github.com/sysadminsmedia/homebox/issues/1351)
- Wardrowbe's tracker shows repeated sign-in configuration bugs (OIDC login, `DEBUG=true` auth) — [Source](https://github.com/Anyesh/wardrowbe/issues/43); [Source](https://github.com/Anyesh/wardrowbe/issues/101)
- Language support is the joint top-voted Wardrowbe request (3 thumbs-up, completed) and is an open request in OpenBin — [Source](https://github.com/Anyesh/wardrowbe/issues/18); [Source](https://github.com/akifbayram/openbin/issues/30)

### Inferences
- The biggest risk for any home inventory app is abandonment during onboarding. Capture must be photo-first with a sticky location and details deferred, or users stop before the inventory is useful.
- Household adoption depends on the least motivated member. Zero-typing capture (photo, voice) and lookup without login friction matter more than depth of fields.
- A PWA on a home LAN hits a browser constraint: camera and microphone need a secure context. Two projects (Homebox Companion, HO-AI) hit this, and HO-AI built a native Android app to work around it. The planned PWA needs a local HTTPS story from day one.
- Search complaints (case, hyphens, non-Latin scripts) argue for tolerant and multilingual search early, which matters even more for Hindi and Hinglish.
- Users want AI output to be cancellable, reviewable and editable; "nothing applied without a tap" (Ferret) is the pattern that matches those requests.
- Maintainers of the two largest projects have not prioritised AI, so the planned app competes mainly with small add-ons and 2026-born projects on AI.

### Gaps
- I could not retrieve any r/selfhosted thread: the search tool surfaced none and Reddit was not fetched directly, so Reddit sentiment is missing from these notes.
- Hacker News search (Algolia) returned only two small Homebox submissions with no comments, so there is no usable HN discussion.
- GitHub Discussions vote counts (as opposed to issues) were not collected for the maintained Homebox repository.
- OpenBin and Ferret have too few users for their issue trackers to show demand (all OpenBin issues sampled had zero reactions).
- Thumbs-up counts understate demand for features that maintainers close early (Grocy closes AI requests), so the AI numbers are a floor.

## 4. Is the claim true that no existing project combines fully local AI by default, voice input, last-seen location history, and clothes plus groceries plus gadgets in one app?

### Takeaway
As a conjunction the claim holds on 30 November 2026: no project I found combines all four. But each part now exists somewhere, and "last-seen history" in particular is no longer novel, because Ferret (MIT) shipped it in November 2026; the claim should be reworded around the combination, zero-setup local AI, voice-first use and Hindi/Hinglish.

### Cited Findings

#### Closest project on each point

| Point in the claim | Closest existing project | How close |
|---|---|---|
| Fully local AI by default | Ferret; Wardrowbe; Grocy Fridge Scanner | Local-only or local-recommended, but none is zero-setup in a general inventory app |
| Voice input | Home Organizer (HO-AI); Ferret | HO-AI is voice-first but needs Home Assistant and uses Google speech recognition; Ferret only dictates names |
| Last-seen location history | Ferret | Has "last seen" with who and when, plus room review |
| Clothes + groceries + gadgets | HO-AI; Ferret; Homebox | General inventories exist; none has a wardrobe view plus food expiry |
| "Where is my X?" in plain language | Ferret; OpenBin; Kept | Present in several; none documents Hindi or Hinglish |
| One photo indexes a shelf | Ferret; OpenBin; Pantry Raider | Present in several |

- Local AI, Ferret: AI runs only on servers the user points it at, and each feature stays off until its endpoint is configured — [Source](https://ferret-demo.digitalempire.us/docs/hosting/ai)
- Local AI, Wardrowbe: Ollama is "Recommended for Self-Hosting", but the app still "need[s] ... an AI service" to be installed and configured — [Source](https://github.com/Anyesh/wardrowbe#readme)
- Local AI, Grocy Fridge Scanner: truly on-device by default ("No cloud, no data leaves your device"), but it is Android-only and groceries-only — [Source](https://github.com/chartmann1590/GrocyFridgeScanner#readme)
- Local AI, Pantry Raider: local is supported through an Ollama compose profile, but "The default cloud model is Gemini 3.8 Flash" — [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider#readme)
- Local AI, Homebox Companion: the default is an OpenAI key and local models are "experimental" — [Source](https://github.com/Duelion/homebox-companion#readme)
- Local AI outside inventory: Immich runs its ML locally in its own container — [Source](https://github.com/immich-app/immich/blob/HEAD/docs/docs/developer/architecture.mdx)
- Voice, HO-AI: adds and moves items by voice through Home Assistant Assist ("Add 3 batteries to the kitchen drawer") — [Source](https://github.com/GuyAzria/home-organizer#readme)
- Voice, HO-AI: its speech recognition is "Google's engine", so voice is not local — [Source](https://github.com/GuyAzria/home-organizer#readme)
- Voice, Ferret: a local Whisper-compatible server is supported only for "Saying a thing's name on a walkthrough" — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/hosting/ai.md)
- Voice, OpenBin: the docs mention dictating items by voice, with no detail — [Source](https://openbin.app/docs/)
- Last seen, Ferret: "Ferret keeps track of when each thing was last seen"; "Everything → Last seen finds what nobody has seen in a month, six months or a year" — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/room-review.md)
- Last seen, Ferret: a room review marks each thing "Still here", "Moved…" (pick where it is now), "Gone…" or "Can't find it", and the dashboard summarises "38 still here, 1 moved, 1 can't find" — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/room-review.md)
- Last seen, Ferret: it separates weak from strong evidence: "A scan only means someone looked the code up ... Still here and room reviews mean someone actually looked." — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/room-review.md)
- Last seen, Ferret: each thing also has a change history; when a missing thing turns up "its history says *Found …*" — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/room-review.md)
- Movement history elsewhere: Grocy keeps a stock journal with transaction types and undo; InvenTree records "a stock tracking event" with the user on every adjustment — [Source](https://demo.grocy.info/api/openapi/specification); [Source](https://docs.inventree.org/en/stable/stock/)
- Movement history, Homebox: its schema has no movement or location-history table (the schema files are entity, entity_type, entity_field, tag, attachment, maintenance_entry and others) — [Source](https://github.com/sysadminsmedia/homebox/tree/main/backend/internal/data/ent/schema)
- One app for everything, HO-AI: covers groceries with expiry, receipts and warranties for electronics inside one Home Assistant panel — [Source](https://github.com/GuyAzria/home-organizer#readme)
- One app for everything, Ferret: stock counting covers consumables such as "furnace filters, batteries, light bulbs", but its docs have no food-expiry or wardrobe feature — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/stock.md)
- One app for everything, Homebox: the entity schema has `warranty_expires` but no best-before or expiry field — [Source](https://github.com/sysadminsmedia/homebox/tree/main/backend/internal/data/ent/schema)
- Wardrobe apps (Wardrowbe, Libre Closet) cover clothes only — [Source](https://github.com/Anyesh/wardrowbe#readme); [Source](https://github.com/Lazztech/Libre-Closet#readme)
- Plain-language lookup: Ferret accepts "where did I put the dyson?"; OpenBin's AI assistant offers natural-language commands and "where is X" search — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/finding-things.md); [Source](https://openbin.app/docs/guide/ai/)
- Shelf-from-one-photo: Ferret's room scan, OpenBin's bin photo and Pantry Raider's "pile of groceries" import all detect several items from one photo — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/room-scan.md); [Source](https://github.com/akifbayram/openbin#readme); [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider#readme)
- Languages: Ferret maintains English only in-repo; Kept lists Arabic, English, French, German, Italian, Spanish and Ukrainian among its languages; Immich's multilingual CLIP tables include Hindi — [Source](https://github.com/ferret-project/ferret#readme); [Source](https://github.com/keptinventory/kept#readme); [Source](https://docs.immich.app/features/searching)

### Inferences
- The claim is true as stated only because of the word "combines". Taken one at a time: last-seen exists (Ferret), voice exists (HO-AI), local-only AI exists (Ferret, Wardrowbe), and general inventories exist. A requirements document should not present "last seen" or "shelf photo indexing" as unique.
- What still looks unoccupied: (a) local AI that works out of the box with no endpoint or key to configure, in a general home inventory; (b) voice as a primary way to both add and ask, with on-device speech recognition; (c) Hindi and Hinglish queries, which no project documents; (d) one data model that serves a wardrobe view, grocery expiry, gadgets and documents together.
- Ferret is the project to watch and to differentiate from. It is MIT, has the same niche and several of the same headline ideas, ships daily releases, and is one month old. Its weak spots relative to the plan are setup weight for AI, narrow voice, no expiry or wardrobe, and English-first.
- Ferret's last-seen is evidence-based and manual (scan, tap, review). A "last seen" history that also records where the item was each time, and fills itself from photos and voice mentions, would be a real step beyond it; I did not find that anywhere.
- Being Python/FastAPI is a differentiator for contributors rather than users: the MIT-licensed peers are TypeScript (Ferret), Go (Attic) and PHP (Grocy), with Wardrowbe the only FastAPI one.

### Gaps
- Ferret keeps a per-item change history and a "last seen" stamp, but I could not verify whether it presents a full trail of past locations for each item; its MCP tool list mentions "history" and "last seen" without detail.
- Kept's history feature and whether it has any last-seen concept are UNVERIFIED.
- No project documents Hindi or Hinglish support, but absence of documentation is not proof that multilingual models fail; nobody appears to have tested it publicly.
- There may be relevant closed-source or app-store products (several AI home-inventory iOS apps appeared in search results); they were out of scope and not examined.
- Projects not indexed by GitHub search terms I used, or hosted only on Codeberg/GitLab, could have been missed.

## 5. Data-model lessons, and which import/export formats to be compatible with

### Takeaway
Model places, containers and items as one tree of nodes, keep "what a product is" separate from "the lot I have of it" for groceries, and record every change as a journal entry that can be undone. For compatibility, read and write the Homebox `HB.*` CSV, offer generic CSV column mapping, and treat the Grocy REST API and Open Food Facts as optional integrations.

### Cited Findings

#### Homebox
- Since v0.26.0 "Items and locations now share a single underlying 'entity' structure, allowing them to share custom fields, attachments, entity types, and templates" — [Source](https://github.com/sysadminsmedia/homebox/releases/tag/v0.26.0)
- "Items and locations are now both entities, differentiated by a user-definable entity type"; the `/v1/items/*` and `/v1/locations/*` endpoints were removed in favour of `/v1/entities/*` and `/v1/entity-types` — [Source](https://github.com/sysadminsmedia/homebox/blob/main/docs/src/content/docs/en/advanced/entity-merge-upgrade.mdx)
- The entity schema holds: `import_ref`, `notes`, `quantity` (float), `insured`, `archived`, `asset_id`, `sync_child_entity_locations`, serial/model/manufacturer, warranty fields, purchase fields and sold fields, with edges to children, tags and an entity type — [Source](https://github.com/sysadminsmedia/homebox/blob/main/backend/internal/data/ent/schema/entity.go)
- Entity types carry `is_location` and an icon and can have a default template — [Source](https://github.com/sysadminsmedia/homebox/blob/main/backend/internal/data/ent/schema/entity_type.go)
- Custom fields are typed rows (`text_value`, `number_value`, `boolean_value`, `time_value`) attached to an entity — [Source](https://github.com/sysadminsmedia/homebox/blob/main/backend/internal/data/ent/schema/entity_field.go)
- Attachments have a type, a `primary` flag, title, path, MIME type and a thumbnail link — [Source](https://github.com/sysadminsmedia/homebox/blob/main/backend/internal/data/ent/schema/attachment.go)
- Tags have colour and icon and, since v0.25.0, "can now have parents/children"; the same release added "Fractional/Decimal Quantities" — [Source](https://github.com/sysadminsmedia/homebox/releases/tag/v0.25.0)
- Maintenance entries record date, scheduled date, name, description and cost per entity; households are "groups" with user roles and invitation tokens — [Source](https://github.com/sysadminsmedia/homebox/tree/main/backend/internal/data/ent/schema)
- CSV columns: `HB.import_ref`, `HB.location`, `HB.label`, `HB.field.{field_name}`, `HB.quantity`, `HB.name`, `HB.asset_id`, `HB.description`, `HB.insured`, `HB.serial_number`, `HB.model_number`, `HB.manufacturer`, `HB.notes`, `HB.purchase_from`, `HB.purchase_price`, `HB.purchase_time`, `HB.lifetime_warranty`, `HB.warranty_expires`, `HB.warranty_details`, `HB.sold_to`, `HB.sold_time`, `HB.sold_price`, `HB.sold_notes` — [Source](https://github.com/sysadminsmedia/homebox/blob/main/docs/src/content/docs/en/advanced/import-csv.mdx)
- `HB.location` "Supports Path Separators for nested locations (e.g. `Home / Office / Desk`)"; labels are comma-separated; both CSV and TSV are accepted; `HB.import_ref` prevents duplicates on re-import — [Source](https://github.com/sysadminsmedia/homebox/blob/main/docs/src/content/docs/en/advanced/import-csv.mdx)
- Limits: "Imports only support importing items, locations, and labels"; no attachments; "CSV Exports do not support nested path exports ... and will only export the Items direct parent" — [Source](https://github.com/sysadminsmedia/homebox/blob/main/docs/src/content/docs/en/advanced/import-csv.mdx)

#### Grocy
- A Product is master data: default `location_id`, purchase and stock quantity units, `min_stock_amount`, `default_best_before_days`, `default_best_before_days_after_open`, `should_not_be_frozen`, `move_on_open`, `default_consume_location_id`, product group, picture and user fields — [Source](https://demo.grocy.info/api/openapi/specification)
- A StockEntry is one lot: `product_id`, `location_id`, `amount`, `best_before_date`, `purchased_date`, `price`, `open`, `opened_date`, `stock_id`, `note` — [Source](https://demo.grocy.info/api/openapi/specification)
- A StockLogEntry is the journal: `transaction_type`, `transaction_id`, `amount`, `used_date`, `spoiled`, with undo endpoints `/stock/bookings/{bookingId}/undo` and `/stock/transactions/{transactionId}/undo` — [Source](https://demo.grocy.info/api/openapi/specification)
- Barcodes are a separate table mapping a barcode to a product with its own unit, amount, shop and last price; there are by-barcode endpoints for add, consume, open, transfer and inventory, plus `/stock/barcodes/external-lookup/{barcode}` — [Source](https://demo.grocy.info/api/openapi/specification)
- Grocy locations are flat: the Location schema has only id, name, description and user fields (no parent) — [Source](https://demo.grocy.info/api/openapi/specification)
- Custom fields in Grocy are generic "userfields", "userentities" and "userobjects"; the published spec version is 4.7.1 — [Source](https://demo.grocy.info/api/openapi/specification)

#### InvenTree
- "A Stock Item is an actual instance of a Part item"; "Each Part instance may have multiple stock items associated with it, in various quantities and locations." — [Source](https://docs.inventree.org/en/stable/stock/)
- "Locations are arranged in a cascading manner and each location may contain multiple sub-locations, or stock, or both"; a location can be marked "structural" (organises the tree, holds no stock) and can have a location type that sets its icon — [Source](https://docs.inventree.org/en/stable/stock/)
- "Every time a Stock Item is adjusted, a stock tracking event is automatically recorded in the audit log", including the user; items also carry "Last Updated" and "Last Stocktake" dates, a batch code and an optional serial number — [Source](https://docs.inventree.org/en/stable/stock/)

#### OpenBin
- Hierarchy is Location → Area (optional sub-zone) → Bin → Items; each bin gets "a unique QR code and a 6-character short code (e.g. 'BINXHM')" — [Source](https://openbin.app/docs/)
- The docs also list tags with colours, custom fields, photos, attachments, checkouts, usage tracking, saved views, scan history, and an "Activity log — admin audit trail of every change and member action across the location" — [Source](https://openbin.app/docs/)
- QR payloads can be an app URI (`openbin://`) or a web URL, set by `QR_PAYLOAD_MODE` — [Source](https://github.com/akifbayram/openbin#readme)
- Export is "Full JSON/CSV/ZIP export with photos" — [Source](https://github.com/akifbayram/openbin#readme)

#### Ferret and Kept (newer designs)
- Ferret places nest "as deep as you like: Highland House › Garage › Shelf 2"; a room's count includes everything in the places inside it ("12 things (3 here)") — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/places-and-boxes.md)
- Ferret stock is opt-in per item ("Track stock"), and each barcode or QR code attached to the item has its own scan action: use, restock (for example 12 for a 12-pack), ask each time, or just open — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/stock.md)
- Ferret import maps the columns of any CSV, reads its own export and Amazon order history, lets you tick rows, and "a whole import can be undone" — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/importing.md)
- Ferret keeps deleted things for 30 days and applies nothing a model suggests "until someone confirms it" — [Source](https://github.com/ferret-project/ferret#readme)
- Kept models "Locations, places, boxes and things, with photos, documents, purchases, tags, custom fields, quantities, saved views", plus an archive and a restorable trash — [Source](https://github.com/keptinventory/kept#readme)

#### Formats and integrations other projects chose
- Kept imports "from Homebox, LubeLogger and spreadsheets" — [Source](https://github.com/keptinventory/kept#readme)
- Open Food Facts is the shared barcode data source for Homebox and Pantry Raider — [Source](https://github.com/sysadminsmedia/homebox/tree/main/docs/src/content/docs/en/quick-start/configure); [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider#readme)
- Pantry Raider and Grocy Fridge Scanner both build on the Grocy REST API rather than reimplementing stock — [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider#readme); [Source](https://github.com/chartmann1590/GrocyFridgeScanner#readme)
- Ferret and Kept both connect to Paperless-ngx for receipts and manuals — [Source](https://github.com/ferret-project/ferret#readme); [Source](https://github.com/keptinventory/kept#readme)
- Homebox's v0.26.0 API change broke third-party clients by design (it published a migration guide for them) — [Source](https://github.com/sysadminsmedia/homebox/blob/main/docs/src/content/docs/en/advanced/entity-merge-upgrade.mdx)

### Inferences
- Copy from Homebox: one `node` table for properties, rooms, furniture, boxes and items with a parent pointer and a type; typed custom-field rows; hierarchical tags; attachments with a primary flag and thumbnails; fractional quantity. Homebox took two years and a breaking migration to reach this, so start there.
- Copy from Grocy for groceries: product (what it is, default shelf life, default location) separate from stock lot (amount, best-before, opened date, location) separate from journal (every add, consume, move, spoil, with undo). A single "item with an expiry date" will not handle two packs bought on different days.
- Add what none of them has: a `sighting` or `location_event` row (node, place, time, who, evidence type such as photo, scan, voice or manual, and confidence). "Last seen" becomes a query over it, and Ferret's distinction between a scan and a real look maps to the evidence type.
- Avoid Grocy's flat locations and OpenBin's fixed four-level hierarchy; arbitrary depth is what users ask for, and InvenTree's "structural" flag is a cheap way to mark places that only group other places.
- Homebox CSV is the best compatibility target: it is documented, simple, already an import source for a competitor, and stable while the REST API is not. Emit full nested paths on export (Homebox itself does not), and accept `HB.label` as the tag column.
- A generic CSV mapper with row ticking and whole-import undo (Ferret's design) covers every other tool without per-tool code.
- Treat Grocy as an optional sync target, not a dependency: Pantry Raider shows the cost of bundling it (extra PHP container, security patching).
- Stable short codes on labels (OpenBin's 6 characters, Kept's short ID) let a label survive a hostname change; encode an ID, not a full URL, or support both as OpenBin does.

### Gaps
- OpenBin's database schema was not read (its docs are not in the repository); whether items in a bin have a quantity field is UNVERIFIED.
- Ferret's and Kept's database schemas were not read; the model above comes from their user docs.
- InvenTree's expiry handling and stock status values are on other docs pages that I did not fetch.
- Homebox's docs still name the column `HB.label` while the schema uses tags; whether current exports use `HB.label` or a newer name was not tested against a running instance.
- I did not check how well Open Food Facts covers Indian packaged products, which matters for the first users.

## 6. Licence implications for an MIT-licensed project

### Takeaway
Most mature projects here are AGPL-3.0 or GPL-3.0, so their code cannot be copied into an MIT codebase without relicensing the combined work; their ideas, data-model concepts, file formats and APIs can be reimplemented freely. Reusable code exists only in the MIT and Apache projects (Grocy, InvenTree, Ferret, Wardrowbe, Attic, paperless-ai, paperless-gpt), and two projects (Pantry Raider, InventoryWare) should not be copied from at all.

### Cited Findings

#### Which licence each project uses
- AGPL-3.0: Homebox (both repositories), OpenBin, KitchenOwl, Mealie, Snipe-IT, Part-DB, Immich, Libre Closet, Kept, Barcode Buddy — [Homebox](https://github.com/sysadminsmedia/homebox); [OpenBin](https://github.com/akifbayram/openbin); [KitchenOwl](https://github.com/TomBursch/kitchenowl); [Mealie](https://github.com/mealie-recipes/mealie); [Snipe-IT](https://github.com/grokability/snipe-it); [Part-DB](https://github.com/Part-DB/Part-DB-server); [Immich](https://github.com/immich-app/immich); [Libre Closet](https://github.com/Lazztech/Libre-Closet); [Kept](https://github.com/keptinventory/kept); [Barcode Buddy](https://github.com/Forceu/barcodebuddy)
- AGPL-3.0 with extra terms: Tandoor adds the Commons Clause; Shelf.nu carves out `apps/companion/` under a separate licence — [Tandoor](https://github.com/TandoorRecipes/recipes/blob/HEAD/LICENSE.md); [Shelf.nu](https://github.com/Shelf-nu/shelf.nu/blob/HEAD/LICENSE)
- GPL-3.0: Paperless-ngx, Homebox Companion, Home Organizer (HO-AI), grocy-scanner — [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx); [Homebox Companion](https://github.com/Duelion/homebox-companion); [HO-AI](https://github.com/GuyAzria/home-organizer); [grocy-scanner](https://github.com/manuel-rw/grocy-scanner)
- MIT: Grocy, InvenTree, Koillection, Ferret, Wardrowbe, Attic, paperless-ai, paperless-gpt — [Grocy](https://github.com/grocy/grocy); [InvenTree](https://github.com/inventree/InvenTree); [Koillection](https://github.com/benjaminjonard/koillection); [Ferret](https://github.com/ferret-project/ferret); [Wardrowbe](https://github.com/Anyesh/wardrowbe); [Attic](https://github.com/lmmendes/attic); [paperless-ai](https://github.com/clusterzx/paperless-ai); [paperless-gpt](https://github.com/icereed/paperless-gpt)
- Apache-2.0: Invenicum — [Source](https://github.com/lopiv2/invenicum)
- Source-available, non-commercial: Pantry Raider (PolyForm Noncommercial 1.0.0) — [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider/blob/HEAD/LICENSE)
- No usable licence detected: InventoryWare (README claims MIT, no LICENSE file), WhereIsIt, and Grocy Fridge Scanner (README claims MIT, GitHub detects none) — [InventoryWare](https://github.com/make-ware/inventory-ware); [WhereIsIt](https://github.com/D3L05/homeassistant-whereisit); [Grocy Fridge Scanner](https://github.com/chartmann1590/GrocyFridgeScanner)

#### What the licences require
- Combining GPL code into a program: "The GPL says that the whole combined program has to be released under the GPL." Your own module may be "under a license which is more lax than the GPL but compatible with the GPL" — [Source](https://www.gnu.org/licenses/gpl-faq.html#GPLModuleLicense)
- Separate programs are different: an aggregate "consists of a number of separate programs, distributed together"; "pipes, sockets and command-line arguments are communication mechanisms normally used between two separate programs", whereas modules "included in the same executable file ... are definitely combined in one program" — [Source](https://www.gnu.org/licenses/gpl-faq.html#MereAggregation)
- The AGPL adds a network clause: modified versions must "offer all users interacting with it over a computer network an opportunity to receive the source" — [Source](https://www.gnu.org/licenses/gpl-faq.html#UnreleasedModsAGPL)
- The MIT (Expat) licence is "a lax, permissive non-copyleft free software license, compatible with the GNU GPL"; Apache-2.0 is "compatible with version 3 of the GNU GPL" — [Source](https://www.gnu.org/licenses/license-list.html#Expat); [Source](https://www.gnu.org/licenses/license-list.html#apache2)
- The FSF lists the Commons Clause as non-free "because it forbids selling copies of the program" — [Source](https://www.gnu.org/licenses/license-list.html#comclause)

### Inferences
These are reasoned conclusions, not legal advice.
- Borrowing ideas is safe from every project above. Feature concepts (last seen, room review, expiry defaults that learn, scan modes), data-model shapes, CSV column names and REST endpoints are functionality and interfaces; reimplementing them from the docs does not copy code. Write from the documentation and your own design, not with the AGPL source open beside you.
- Borrowing code is safe only from the MIT and Apache projects, with their copyright and licence notices kept. Ferret is the most relevant MIT source, but it is TypeScript, so reuse would mean porting; a port of MIT code still needs the original notice.
- Copying or porting code, SQL schemas, prompt text, translations, icons or docs passages from AGPL or GPL projects (Homebox, OpenBin, Kept, Immich, Mealie, Paperless-ngx, Homebox Companion, HO-AI) would oblige the combined work to be AGPL or GPL, which ends the MIT plan. This includes AI-assisted "translate this file to Python" of their source.
- Interoperating is fine: importing Homebox CSV, calling the Grocy API, sending documents to Paperless-ngx or exposing a Home Assistant integration are separate programs talking over files and sockets, the pattern the GPL FAQ treats as aggregation rather than combination.
- Shipping AGPL or GPL services next to the app in a Docker Compose file (as Pantry Raider does with Mealie) is aggregation, but it makes you a distributor of that software and adds a patching burden; prefer optional integrations to bundles.
- Avoid Pantry Raider's code entirely (non-commercial terms conflict with MIT's unrestricted grant), and treat InventoryWare, WhereIsIt and Grocy Fridge Scanner as all-rights-reserved until they add licence files.
- Model weights and third-party services carry their own terms, separate from code licences. Check the licence of every bundled model and Open Food Facts' database terms before shipping them by default; I did not review those here.
- Staying MIT is itself a differentiator: among the direct competitors only Ferret, Attic and Wardrowbe are permissive, and Kept additionally asks contributors to sign a CLA.

### Gaps
- I did not read the full LICENSE texts of every repository; licences other than those quoted are as reported by GitHub's licence detection.
- Licences of AI model weights (Gemma, Qwen, Whisper, CLIP variants) and the Open Food Facts data licence were not researched.
- Whether an AI-assisted reimplementation that was "inspired by" AGPL code counts as a derivative work is an unsettled legal question; no primary source was found that resolves it.
- The exact licence that applies to Shelf.nu's `apps/companion/` directory was not read.

### Closing summary

#### Five most useful ideas to adopt
1. One tree for places, containers and items, with typed custom fields and hierarchical tags. Homebox migrated to this after its users voted for it — [Source](https://github.com/sysadminsmedia/homebox/releases/tag/v0.26.0)
2. "Last seen" as recorded evidence (who, when, how) with a quick room-review flow and a "can't find it" list, plus a Grocy-style journal with undo for every change — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/room-review.md); [Source](https://demo.grocy.info/api/openapi/specification)
3. Photo-first capture that defers detail: photograph now, review later, several items per photo, background processing, and nothing applied without a tap — [Source](https://github.com/ferret-project/ferret/blob/HEAD/apps/docs/guide/walkthrough.md)
4. Immich-style local ML: a separate Python FastAPI service with ONNX models that download and cache on demand, and multilingual CLIP models that already list Hindi — [Source](https://github.com/immich-app/immich/blob/HEAD/docs/docs/developer/architecture.mdx); [Source](https://docs.immich.app/features/searching)
5. Grocery handling from Grocy and Pantry Raider: product versus stock lot, opened-date shelf life, and expiry defaults that shorten for foods the household keeps throwing out — [Source](https://demo.grocy.info/api/openapi/specification); [Source](https://github.com/Syracuse3DPrintingOrg/PantryRaider#readme)

Also worth adopting cheaply: Homebox CSV import/export, an MCP server, a committed benchmark for AI prompts (InventoryWare), and short codes on QR labels (OpenBin, Kept).

#### Five most common user pain points to avoid
1. Slow, multi-step entry that makes onboarding a house "daunting" — [Source](https://github.com/hay-kot/homebox/discussions/892)
2. Too much upkeep for the rest of the household, and weak multi-user and sign-in support — [Source](https://community.home-assistant.io/t/grocy-to-track-groceries-a-good-way/287063); [Source](https://github.com/sysadminsmedia/homebox/issues/439)
3. Flat or confusing location models and awkward moves — [Source](https://github.com/grocy/grocy/issues/481); [Source](https://github.com/hay-kot/homebox/discussions/862)
4. Mobile friction: camera and QR scanning that fails or needs HTTPS, and search that misses on case, hyphens or non-Latin text — [Source](https://github.com/sysadminsmedia/homebox/issues/1290); [Source](https://github.com/hay-kot/homebox/discussions/862)
5. AI and upgrade friction: cloud keys as the default, AI results that cannot be cancelled or edited, breaking upgrades, and unreviewed AI-written code — [Source](https://github.com/Duelion/homebox-companion#readme); [Source](https://github.com/Anyesh/wardrowbe/issues/95); [Source](https://github.com/sysadminsmedia/homebox/releases/tag/v0.26.0); [Source](https://github.com/akifbayram/openbin#readme)

#### Gaps that remain open for a new project (inferences from the evidence above)
- Zero-setup local AI in a general home inventory: every project found needs a key or a separately configured model server.
- Voice as a first-class way to add and to ask, with on-device speech recognition; today it is Home Assistant-bound (HO-AI) or limited to dictating a name (Ferret).
- Hindi and Hinglish, for both the interface and plain-language questions; no project documents either.
- One app and one data model for clothes (wardrobe view), groceries (expiry), gadgets and documents; current projects cover one or two of these.
- A location trail that fills itself from photos, scans and voice, going beyond Ferret's manually confirmed "last seen".
- A permissive-licence, Python/FastAPI, Raspberry Pi-first option; the nearest MIT peers are TypeScript, Go and PHP.
- Not yet shown by anyone: acceptable local vision speed and accuracy on Raspberry Pi-class hardware, and barcode data coverage for Indian products. These are open risks as much as open gaps.
