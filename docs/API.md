# Interfaces

There is no HTTP API any more. Homie is an Android app that runs entirely on the phone: no server, no account, no network calls by default. The old FastAPI endpoints (`/api/nodes`, `/photos`, `/api/health`) live on only in `prototype/` as frozen reference. Do not extend them.

This file is called `API.md` for old links. It now describes four things:

1. The Kotlin interfaces between modules.
2. The backup zip format.
3. The update channel.
4. The phone-to-phone sync protocol (v1.2).

Everything here is a **design, not final**. Signatures are sketches to agree on the shape of the parts; the code in `:core`, `:data`, `:voice` and `:ai` wins once it exists. Tables are in [DATA_MODEL.md](DATA_MODEL.md). Evidence is in [reports/Homie phone-only.md](../reports/Homie%20phone-only.md).

## 1. Kotlin interfaces

Modules (from the project layout): `:core` is pure Kotlin with no Android imports. `:data` is Room and files. `:voice` and `:ai` hold the engines. `:app` wires them together. Every interface below has a fake for tests, so the whole put-away and ask flow can be tested with no phone, no microphone and no model.

```
:app  ->  :voice, :ai, :data, :core  (and :sync from v1.2)
:sync  ->  :data, :core              (v1.2)
:voice, :ai, :data  ->  :core
:core  ->  nothing
```

All sketches are marked **design, not final**.

### `SpeechEngine` (`:voice`, interface in `:core`)

Turns one push-to-talk recording into a list of hypotheses. It never decides what the person meant.

```kotlin
// design, not final
enum class Script { LATN, DEVA }

data class Hypothesis(
    val text: String,
    val script: Script,          // script of the text as returned
    val confidence: Float?,      // null when the engine gives none
)

sealed interface SpeechResult {
    data class Heard(val hypotheses: List<Hypothesis>) : SpeechResult   // best first
    data object NothingHeard : SpeechResult                             // "Phir se boliye"
    data class Unavailable(val reason: Reason) : SpeechResult           // "Likh kar batao"
}

interface SpeechEngine {
    val id: String                                   // "android-on-device" or "whisper-cpp"
    suspend fun isReady(): Boolean                   // pack downloaded, model present
    suspend fun listen(
        languageHint: List<String>,                  // ["hi-IN", "en-IN"]
        biasing: List<String>,                       // household names; may be ignored
        onPartial: (String) -> Unit,                 // live text on screen
    ): SpeechResult
    fun cancel()
}
```

Rules:

- Engine A uses only `createOnDeviceSpeechRecognizer` after `isOnDeviceRecognitionAvailable()`. It never uses `createSpeechRecognizer`.
- Hypotheses carry their script because the matcher must pick the right transliteration table. A Devanagari hypothesis and a Roman one for the same sentence are both kept.
- The caller runs the matcher on every hypothesis, not only the first.
- Push-to-talk, foreground only. Every failure becomes `NothingHeard` or `Unavailable`; the UI never shows an error code.

### `Speaker` (`:voice`)

Reads the confirm card aloud. Optional: text is always on screen.

```kotlin
// design, not final
interface Speaker {
    suspend fun isAvailable(language: String): Boolean   // false if the voice needs the network
    suspend fun speak(text: String, language: String)    // returns when finished or cancelled
    fun stop()
}
```

Rules: uses Android `TextToSpeech` only with a Hindi voice whose `isNetworkConnectionRequired()` is false. Fallback: `indic-tiny-tts-hindi` as an optional download. If none is available, `isAvailable` is false and the app stays silent.

### `Matcher` (`:core`)

Finds which node a spoken or typed name means. Pure Kotlin; the data it scans is passed in.

```kotlin
// design, not final
data class Candidate(val nodeId: String, val aliasText: String, val score: Float)

sealed interface MatchResult {
    data class Confident(val best: Candidate) : MatchResult       // score >= 0.85 and margin >= 0.10
    data class Unsure(val top: List<Candidate>) : MatchResult     // up to 3 photo tiles
    data object NoMatch : MatchResult
}

interface Matcher {
    fun match(
        hypotheses: List<Hypothesis>,
        aliases: AliasIndex,         // alias key -> node, built from the alias table
        kinds: Set<NodeKind>,        // search items, places, or both
    ): MatchResult
}

object PhoneticKey {
    fun of(text: String, script: Script): String    // "charger" -> "crgr", "चार्जर" -> "crjr"
}
```

Rules: automatic acceptance only at score 0.85 or more with a margin of 0.10 over the runner-up; otherwise `Unsure`. Weighted edit distance with cheap confusable pairs. Deleted aliases and deleted nodes are not in the index.

### `SlotParser` (`:core`)

Pulls the item and the place out of a sentence. The **button decides the intent** (put away or ask); the parser never guesses it.

```kotlin
// design, not final
data class Slots(val item: String?, val place: String?)

enum class Intent { PUT_AWAY, ASK }

interface SlotParser {
    fun parse(text: String, intent: Intent): Slots
}
```

Rules: a rule parser, no LLM. About 60 closed-class words (kahan, kahaan, kidhar, mein, ka/ki/ke, rakha, rakh diya, hai and their spellings) and 8 to 10 sentence shapes ("X Y mein rakha", "X ko Y mein rakh diya", "X kahan hai", "where is X"). If no shape fits, the whole text is the item and the app asks for the place.

### `Tagger` (`:ai`)

Optional. Suggests a name, category or colour for a photo. A suggestion is never saved without a tap.

```kotlin
// design, not final
data class Suggestion(
    val field: SuggestedField,       // NAME, CATEGORY, COLOUR
    val value: String,
    val alias: List<String>,         // extra spellings, for example the Hindi name
    val confidence: Float,
    val source: String,              // "palette", "siglip2", "qwen3.5-0.8b"
)

interface Tagger {
    val tier: Int                                        // 0, 1 or 2
    suspend fun isReady(): Boolean                       // model files present
    suspend fun suggest(photoHash: String): List<Suggestion>
}
```

Tier 0 (Palette colour, no model file) arrives in v1.1. Tier 1 (SigLIP 2) is an optional download in v1.3. Tier 2 is v1.4 or later, maybe never. Runs only in the foreground, one model job at a time. If no tagger is ready, the manual path works exactly the same.

### `ModelStore` (`:ai`)

Downloads and keeps optional model files. Only runs when the person taps "download".

```kotlin
// design, not final
data class ModelInfo(
    val id: String,
    val bytes: Long,
    val sha256: String,
    val licence: String,
    val url: String,                 // a GitHub Releases asset
)

sealed interface ModelState {
    data object Absent : ModelState
    data class Downloading(val done: Long, val total: Long) : ModelState
    data object Ready : ModelState
    data class Failed(val reason: String) : ModelState
}

interface ModelStore {
    fun state(id: String): kotlinx.coroutines.flow.Flow<ModelState>
    suspend fun download(info: ModelInfo)       // resumes; writes the final file; verifies SHA-256
    suspend fun delete(id: String)
    fun path(id: String): java.io.File?         // null unless Ready
    fun usedBytes(): Long
}
```

Rules: resumable (HTTP range), written straight to its final file under a temporary name and renamed only after the SHA-256 matches, never downloaded without a tap. Downloaded files are data only, never code.

### `PhotoStore` (`:data`)

Content-addressed photo files.

```kotlin
// design, not final
data class StoredPhoto(val hash: String, val bytes: Long)

interface PhotoStore {
    suspend fun saveFromCamera(source: android.net.Uri): StoredPhoto   // resize, WebP q75, thumbnail, hash
    suspend fun saveVerified(hash: String, input: java.io.InputStream): Boolean // sync and import; false if hash differs
    fun photo(hash: String): java.io.File?
    fun thumb(hash: String): java.io.File?
    fun has(hash: String): Boolean
    suspend fun usedBytes(): Long
    suspend fun deleteUnreferenced(referenced: Set<String>, olderThan: kotlin.time.Duration): Int
}
```

Rules: the camera original is never kept. Files are named by the SHA-256 of the stored bytes. `saveVerified` re-hashes before it renames, so a damaged copy is never kept.

### `BackupService` (`:data`)

```kotlin
// design, not final
data class BackupSummary(val nodes: Int, val photos: Int, val bytes: Long, val schemaVersion: Int)

sealed interface ImportResult {
    data class Done(val summary: BackupSummary) : ImportResult
    data object TooNew : ImportResult             // "Update Homie first"
    data object Damaged : ImportResult            // a hash did not match, or the zip is unreadable
}

interface BackupService {
    suspend fun export(destination: android.net.Uri, onProgress: (Float) -> Unit): BackupSummary
    suspend fun import(source: android.net.Uri, onProgress: (Float) -> Unit): ImportResult
    fun lastExportAt(): Long?                     // UTC ms, drives the 30-day reminder
}
```

Rules: the destination comes from the system file picker. Import creates a new `device_id`. Format is in section 2.

### `Updater` (`:app`)

Off by default and labelled. v1.1.

```kotlin
// design, not final
sealed interface UpdateStatus {
    data object UpToDate : UpdateStatus
    data class Available(val versionName: String, val bytes: Long, val notes: String) : UpdateStatus
    data class Failed(val reason: String) : UpdateStatus
}

interface Updater {
    var enabled: Boolean                                // default false
    suspend fun check(): UpdateStatus                   // fetches version.json
    suspend fun downloadAndInstall(): InstallOutcome    // verifies SHA-256, then PackageInstaller
}
```

Rules: see section 3.

## 2. Backup zip format

"Export backup" streams `homie-backup-YYYY-MM-DD.zip` to a place the person picks through the system file picker (`ACTION_CREATE_DOCUMENT`). It must be written to shared storage, because the app's private folder is not visible over USB. "Import backup" reads one.

Layout (design, not final):

```
homie-backup-2026-11-30.zip
├── manifest.json
├── homie.db                 consistent snapshot of the database
└── photos/
    └── <hash>.webp          1024 px photo, named by SHA-256 of its bytes
```

Thumbnails are not in the backup. Import rebuilds them from the photos, the same way sync does, which keeps the zip about a fifth smaller (estimate). Photos are already compressed WebP, so they are added to the zip uncompressed (`STORED`), which saves time and battery; `manifest.json` and `homie.db` are compressed.

`manifest.json`:

| Field | Meaning |
|---|---|
| `format` | Integer, the backup format version. Starts at 1 |
| `app_version` | App version name that wrote it, for example `1.0.0` |
| `schema_version` | Room schema version of `homie.db`. Import migrates older ones and refuses newer ones |
| `created_at` | UTC epoch ms |
| `device_id` and `device_name` | The phone that exported. The importing phone gets a **new** `device_id` |
| `counts` | `{nodes, aliases, history, photos}`, for the confirmation screen |
| `db_sha256` | SHA-256 of `homie.db` |

Rules:

- The database snapshot must be consistent: `VACUUM INTO` if it works on the bundled driver, otherwise a Room checkpoint then a copy. A backup is made while no write is running.
- Photos are named by hash, so the manifest does not list them. Import re-hashes each file and skips damaged ones, which it reports as "N photos could not be restored".
- Import into a phone that already has data asks first: "Replace what is on this phone?" In v1.0 import replaces; merging two inventories is what v1.2 sync is for.
- **Import treats the zip as untrusted.** It accepts only `manifest.json`, `homie.db` and `photos/<64 lower-case hex>.webp`, and ignores every other entry, so a crafted path such as `../../x` can never write outside the import folder. It stops if the total unpacked size passes the free space or 2 GB. It checks `db_sha256`, opens the database read-only and runs `PRAGMA integrity_check` before anything is replaced.
- **Import replaces in one step.** It unpacks into a staging folder, migrates the staged database if it is older, and only then swaps it in. A failure anywhere leaves the phone's inventory as it was. The previous database is kept as a safety copy until the next successful start.
- The zip is not encrypted. A zip that travels through WhatsApp or e-mail is an opt-in action labelled "this leaves your home". An optional passphrase is undecided.
- Android cloud Auto Backup is turned off with `dataExtractionRules`; device-to-device transfer stays on. The app reminds the person to export if she has not for 30 days.

## 3. Update channel

Signed APKs are published on GitHub Releases by GitHub Actions when a tag is pushed. The in-app updater (v1.1) is **off by default and clearly labelled**. When on, a daily WorkManager job on Wi-Fi fetches a small static file, `version.json`, from the latest release, for example `https://github.com/SharmaJi-1907/homie/releases/latest/download/version.json`. This reveals only the phone's IP address and app version to GitHub.

`version.json` (design, not final):

```json
{
  "format": 1,
  "version_name": "1.1.0",
  "version_code": 10100,
  "min_sdk": 31,
  "published_at": "2026-12-20T09:00:00Z",
  "apk": {
    "url": "https://github.com/SharmaJi-1907/homie/releases/download/v1.1.0/homie-1.1.0.apk",
    "bytes": 24000000,
    "sha256": "<64 hex characters>"
  },
  "notes": "Expiry dates, the attention list, optional updates."
}
```

| Field | Meaning |
|---|---|
| `format` | Version of this file's layout. An app that does not know the number ignores the file |
| `version_name` | For people |
| `version_code` | Integer, `major × 10000 + minor × 100 + patch`, so 1.1.0 is 10100 and 1.10.2 is 11002. An update is offered only if it is higher than the installed one. Set in `app/build.gradle.kts` from the tag |
| `min_sdk` | The update is skipped on a phone below it |
| `published_at` | UTC, with `Z` |
| `apk.url` | The APK on the same release. The app refuses any URL that does not start with `https://github.com/SharmaJi-1907/homie/releases/download/` |
| `apk.bytes` | Expected size, for the progress bar and a quick sanity check |
| `apk.sha256` | SHA-256 of the APK, lower-case hex |
| `notes` | One or two plain sentences, shown on the update card |

Steps:

1. Fetch `version.json`. If `version_code` is not higher than installed, stop.
2. Download the APK to app storage. Resume if cut.
3. **Compute the SHA-256 of the downloaded file and compare it with `apk.sha256`.** If they differ, delete the file and stop. Never install a file that fails this check.
4. Hand the file to `PackageInstaller`. Android checks that the signing certificate matches the installed app; a different key is refused by the system, so an attacker who could replace the file still could not install it. After the first "Install unknown apps" approval, `UPDATE_PACKAGES_WITHOUT_USER_ACTION` may make later updates near-silent. Whether it is silent on these phones is a test.

Why the hash check, when Android checks the signature: it catches a cut or damaged download before the installer, and it ties the APK to the release notes the person saw. The signature check is the one that stops an attacker.

Model files use the same pattern through `ModelStore`: a published size and SHA-256, a resumable download, a check before use. Obtainium may be recommended as a separate app; it is never bundled.

## 4. Phone-to-phone sync protocol (v1.2)

Not in v1.0 or v1.1. The v1.0 data model carries what this protocol needs: UUID ids, `device`, HLC, the `change` log, soft deletes and content-addressed photos. Design, not final. It follows section 3 of `research_notes/Homie phone-only/sync_two_phones.md`.

### Shape

- **Peer to peer.** Each phone holds the whole inventory. Either can be used alone. When they can reach each other, they exchange what the other lacks. Each phone is the other's backup.
- **Symmetric.** Both sides run the same code. One dials, one listens.
- **v1.2: "Sync now" while both apps are open.** v1.3 may add an optional foreground-service listener after battery tests.
- Discovery: NSD (mDNS) on the home Wi-Fi, with the last known IP as fallback. A dynamic port. v1.2 targets API 37 and uses `ACCESS_LOCAL_NETWORK`, asked once during pairing.

### Pairing and link security

Done once, in person, by the owner.

1. Phone A shows a QR code holding `{household_id, A's certificate SHA-256, a 128-bit pairing secret, A's IP:port}`. The code is valid for 5 minutes and one use; closing the screen discards the secret. `household_id` is a UUID that phone A makes the first time it pairs; phone B adopts it.
2. Phone B scans it, connects, and checks that A's certificate matches the fingerprint in the QR. This stops anyone else on the Wi-Fi.
3. B sends its own certificate and an HMAC of the TLS session's exporter value (`android.net.ssl.SSLSockets.exportKeyingMaterial`, API 29+), keyed with the pairing secret. A checks it and pins B's certificate. The secret is then discarded.
4. Both store the other in the `peer` table (certificate SHA-256, display name).

After that, every connection is **mutual TLS 1.3 with pinned self-signed keys**: each phone has an EC P-256 key and certificate made on first run, and a custom trust manager accepts only the pinned certificate. No certificate authority. No cleartext HTTP. A replaced phone is re-paired and the old pin is removed in Settings.

### Messages

Length-prefixed frames over the TLS socket. Each frame is a type byte, a 4-byte big-endian length and a body (UTF-8 JSON for control messages). A control frame larger than 4 MiB is an error and closes the connection, so a bad peer cannot make the phone run out of memory. The body of a `photo` frame is a small JSON header (`hash`, `length`) followed by the raw bytes, which are streamed to a file, never held in memory. Design, not final.

| Message | Direction | Body | Purpose |
|---|---|---|---|
| `hello` | both | `protocol_version`, `household_id`, `device_id`, `vector` | Open. `vector` is `{device_id: highest seq I hold}` for every device I know |
| `want` | both | `ranges`: `[{device_id, from_seq}]` | Computed from the other side's vector: what I lack |
| `batch` | both | `changes`: up to about 500 `change` rows, plus `history` rows they refer to | The data, in `seq` order per device |
| `ack` | both | `vector` | My new vector after storing the batch |
| `photos_have` | both | `hashes` | Photo hashes needed by live nodes that I hold |
| `photo_want` | both | `hashes` | Photo hashes I lack |
| `photo` | both | `hash`, `length`, then raw bytes | One photo file |
| `done` | both | `summary` | Close. Both show "Up to date with Mummy's phone, 14:32" |
| `error` | both | `code`, `message` | Wrong household, newer protocol, clock too far off |

Errors that stop the sync are plain: wrong `household_id` ("These phones are not paired"), `protocol_version` higher than mine ("Update Homie on this phone"), or a clock more than about 24 hours off (see merge rules).

### The cursor per device

Each phone keeps, for every device it has heard of, the highest `seq` it holds (stored in `sync_state`). This is the **version vector**. Because `seq` has no gaps per device, "highest" means "everything up to here".

1. Both sides send `hello` with their vector.
2. Each computes what the other lacks and sends those `change` rows, in `seq` order, in batches.
3. The receiver stores them **idempotently**: a row whose (`device_id`, `seq`) already exists is ignored. Each batch is stored in one database transaction. A batch that would leave a gap in a device's `seq` is refused, so "highest" always still means "everything up to here". It applies the merge rules per field, then replies `ack` with its new vector.
4. Repeat until neither side lacks anything.

Because ingest is idempotent and order-independent, an interrupted sync is harmless and can simply be run again. With two phones, an entry both sides have acknowledged can later be compacted.

### Photo transfer

- Metadata goes first, so the other phone sees the new item at once with a placeholder, and photos fill in.
- Each side sends `photos_have` for photos used by live nodes; the other answers `photo_want` with the ones it lacks.
- A `photo` frame carries the hash, a length and the bytes. The receiver writes to a temporary name, **re-hashes**, and renames only if it matches `PhotoStore.saveVerified`. A broken transfer restarts at that file. Thumbnails are rebuilt on the receiving phone.
- Both phones carry the same data, so both reach the storage cap together. Sync does not send photos if the receiver is at its cap; it says so.

### Merge rules

Same as [DATA_MODEL.md](DATA_MODEL.md): the `change` log is the truth, `node` and `alias` rows are rebuilt from it.

| Situation | Rule | What she sees |
|---|---|---|
| Each phone edits a different field of the same item | Per-field last-writer-wins by HLC; both survive | Nothing |
| Both rename the same item | Higher HLC wins; the other value stays in the log | A small note on the item with "Use that one" |
| Both move the same item while apart | Higher HLC wins `parent_id`; both moves stay in history | "Last seen" shows the newer place; history lists both |
| A moves box X into Y, B moves Y into X (would make a loop) | Replay moves in HLC order and **skip** a move that would make a loop. Same result on both phones | The skipped item stays; a note says why. Rare |
| A deletes a box, B puts something into it | "Nothing is orphaned" decides: the delete loses and the box is kept | A plain note: "Mummy put the scarf in the Blue box, so the box was kept" |
| A deletes an item, B edits it | Delete wins if its HLC is later; otherwise the edit revives it. Either way it is in the Trash for 30 days | Nothing lost |
| Both change `qty` | Last writer wins. Lossy. Accepted in v1.2; grocery lots (v1.4+) fix it | |
| `history` rows | Union by `id`. Never conflict | |
| `alias` rows | Union by `id`; a delete is a tombstone | |

**Clock safety.** HLC advances to the larger of local time and the highest time seen. If a received stamp is more than about 24 hours ahead of local time, the stamp is clamped and not accepted as the new clock, and the app shows "check the date on Mummy's phone".

**Restored copies.** A restored backup gets a new `device_id`, so it never reuses a (`device_id`, `seq`) pair already seen by the other phone.

**Concurrency note.** Each change carries `prev_hlc`: the `hlc` of the value its author replaced for that field (see [DATA_MODEL.md](DATA_MODEL.md#change)). Two changes to the same field conflicted only when neither replaced the other: the loser's `hlc` is not the winner's `prev_hlc`, and the other way round. Only then is a note shown ("Use that one"). Ordinary edits in sequence never show a note. The column is written from v1.0, so edits made before v1.2 can be judged too.

### Not in v1.2

Wi-Fi Direct, Wi-Fi Aware, Google Nearby Connections (needs Play services and does not fit the privacy rule), cloud relays, and any server. A background listener waits for v1.3.
