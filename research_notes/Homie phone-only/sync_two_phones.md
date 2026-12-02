# Sharing one Homie inventory between two Android phones, with no server, plus backup

Research date: 30 November 2026. Scope: exactly two phones (owner and mother), same home Wi-Fi most of the time, no server, no cloud, zero cost, 2 GB cap per phone.

How to read the labels. **[Verified]** means I read it on the cited page or repo in this session. **[Estimate]** is my own number or judgement. **[Unverified]** is from memory or a secondary source and must be checked before the project depends on it. Numbers in square brackets such as [12] point to the Sources list at the end.

---

## 1. Bottom line

1. **Build true peer-to-peer: each phone keeps a full copy and the two exchange changes.** Do not make one phone a server. A primary-phone server fails the moment that phone is off or away, and the second phone would need a cached copy anyway. That cached copy is peer-to-peer plus extra work. Both phones keep full data, so either phone works alone and is also the other's backup.
2. **Hand-write the sync. Use an append-only change log, hybrid logical clocks (HLC), last-writer-wins per field, and tombstones for deletes.** No sync library found fits. The viable ones are either commercial or need a server (Ditto, ObjectBox Sync, Couchbase P2P, PowerSync, Electric), or are immature, stale or poorly fitted (Automerge-Java 0.0.x, cr-sqlite with no tagged release since January 2024, y-crdt with unclear Kotlin bindings). For two devices and one tree table, about 500 to 1000 lines of Kotlin is realistic [Estimate].
3. **Change the data model now, even for a single-phone v1.** Integer ids collide across phones. Use random 128-bit ids (UUID) for nodes and history rows, a per-install `device_id`, an HLC on every change, and soft deletes. Never delete history rows; mark them. This is the one thing that is expensive to retrofit.
4. **Link: mutual TLS 1.3 with per-device self-signed keys, pinned by fingerprint, paired with one QR code.** The QR (shown on one phone, scanned by the other) carries a one-time secret and the shower's key fingerprint. Plain JDK/Android TLS (JSSE) is enough, with no extra library. Noise (noise-java, MIT) is the alternative.
5. **Discovery: Android NSD (mDNS) on the home Wi-Fi, with the last-known address as a fallback.** Do not use Google Nearby Connections, Wi-Fi Aware or Wi-Fi Direct in v1. Nearby needs proprietary Google Play services and sends usage analytics to Google by default [5]. Aware and Direct add permission prompts and hardware or user-invitation friction that NSD does not.
6. **The hard part is not merging, it is meeting.** There is no push without Google's servers. For two phones to exchange data, one must be listening when the other dials. Realistic options: (a) a small foreground service with a quiet notification that listens while on home Wi-Fi, (b) sync only when both apps are open, with a "Sync now" button. Plan for (b) first and (a) as an on-by-default setting once battery is measured on the real phones.
7. **Android 17 adds a local-network permission.** An app targeting API 37 must hold `ACCESS_LOCAL_NETWORK` (a "Nearby devices" group permission) to connect to, or accept connections from, LAN addresses [1]. Connections to addresses obtained from `NsdManager` resolve calls are exempt [1]. The listener side still needs it (see Traps). Targeting API 36 gets an implicit grant for now [1].
8. **Conflicts: never show a technical dialog.** Different fields merge silently (a rename on one phone and a move on the other both survive). Same field: newest wins, a quiet note shows what was replaced. Moves are applied in clock order and a move that would make a loop is skipped. A box deleted on one phone while something is put into it on the other is kept (the deletion loses), with a plain-language note.
9. **Photos: content-addressed files** (file name equals SHA-256 of the bytes), downscaled on capture. They are immutable, so they never conflict. Sync them after the metadata, one missing file at a time, resumable.
10. **Backup: the other phone is the main backup.** Add an "Export backup" button that writes a zip with a database snapshot and the photos to a place the user picks (Files, USB, Drive, share sheet), and an "Import" button. Turn off Android's cloud Auto Backup (25 MB limit [12], leaves the home) but keep phone-to-phone device transfer. **After any restore, generate a new `device_id`** or the two logs will fork.
11. **Build order [Estimate]:** v1 single-phone with the sync-ready model and export/import zip (this is also the "copy to my new phone" path). v1.1 manual pairing and sync while both apps are open. v1.2 background listener, photo sync tuning, conflict notes.

---

## 2. Options compared

Versions and dates are what I could verify. Where a date is missing the source did not show one.

| Option | Version and date | Licence | Server or account? | Works offline? | Sends data off the phones? | Effort for one developer | Maintenance status |
|---|---|---|---|---|---|---|---|
| **Hand-written op log + HLC + per-field LWW** (recommended) | n/a | Yours (MIT) | No | Yes | No | Medium [Estimate: 3 to 5 weeks including tests] | Yours |
| Embedded HTTP server on a primary phone (Ktor server) | Ktor 3.6.2 is the newest 3.x git tag I found; date not verified [27] | Apache-2.0 [27] | No | Only while the primary is on | No | Low to medium | Active (repo pushed 30 Nov 2026) [27] |
| Embedded server: NanoHTTPD | 2.3.1, 12 Aug 2016; last push 25 Jul 2023 [27] | BSD-3-Clause [27] | No | Same | No | Low | Effectively unmaintained |
| Plain `SSLServerSocket` from the JDK/Android | Part of platform | Platform | No | Yes | No | Low; no dependency | Platform |
| **Automerge** (Rust core) + automerge-java | Core: js 3.5.0 released 16 Sep 2026, repo pushed 30 Nov 2026 [15]. Java binding: v0.0.9, 22 Apr 2026 [14] | Core MIT [15]. Java repo: GitHub showed no licence and `LICENSE` returned 404 [14]. Check before use | No | Yes | No | High: JSON-document model, not relational; no tree-move [Unverified] | Core active; Java binding early (0.0.x) |
| **cr-sqlite** (SQLite CRDT extension) | Latest tagged release v0.16.3, 17 Jan 2024. Commits resumed Aug 2026 from community contributors: Android ABIs, 16 KB page size [13] | MIT [13] | No | Yes | No | Medium to high: needs bundled SQLite with extension loading; no transport included | Upstream quiet since 2024; revived by outside contributors; README warns `main` may be unstable [13] |
| **Yjs / y-crdt (yrs)** | yrs v0.28.2, 19 Nov 2026 [16] | MIT (LICENSE file read) [16] | No | Yes | No | High: document model; Kotlin bindings listed (ykt) but status unknown [16] | Active core |
| **Couchbase Lite** | Not checked | Community edition under a bespoke "Community Edition License Agreement", not an open-source licence [19]. Peer-to-peer sync is Enterprise-only [19] | Sync Gateway for client-server; P2P is paid | Yes | No | Medium | Active, but licence disqualifies |
| **Ditto** | Not checked | Proprietary SDK licence terms [20] | Free tier is cloud sync only; P2P mesh is a paid, quote-based plan [20] | Yes | Cloud features send data to Ditto | Low | Active, but disqualified |
| **ObjectBox Sync** | Not checked | Database free; Sync is a commercial subscription, price on request [21] | Sync Server (or "Mesh Sync") | Yes | Not by default | Low | Active, but disqualified |
| **PowerSync** | Not checked | Client SDKs Apache-2.0/MIT; server "PowerSync Service" under FSL (not open source) [22] | Yes, needs the service plus a Postgres/MongoDB/MySQL source | Yes | Depends on host | n/a | Active, but needs a server |
| **ElectricSQL** | Not checked | Described as open source; licence not stated on the page [23] | Yes, Postgres plus sync service; no Android/Kotlin client listed [23] | Partially | n/a | n/a | Active, but needs a server |
| **SQLite session extension** | Part of SQLite when compiled with the session flag | Public domain | No | Yes | No | Medium: no clocks, no tree logic, availability on Android not confirmed | Mature in SQLite |
| **Syncthing-Fork** (Android app) for syncing a folder | v2.1.7.1, "24 Nov" (year not shown on page) [17] | App: MPL-2.0 [17]. Core Syncthing also uses v2.1.x tags [18] | No account; uses relay/global discovery servers by default (can be disabled) [Unverified] | Yes, on LAN | Optionally to public relays and discovery servers | Low to build, high to explain to a mother; syncing a live database file is unsafe | Original app archived 3 Dec 2024 [17]; fork continues under new maintainers; the handover was messy [17] |
| **Google Nearby Connections** | Needs Google Play services; version not checked | Proprietary Play-services API, not shipped code | No account; Google Play services required | Yes, "fully-offline peer-to-peer" [5] | Play-services usage analytics (device model, country, build version, app package name) unless the user opts out in Settings > Google > Usage & diagnostics [5] | Medium | Active |
| **Wi-Fi Aware** | Android 8.0+ framework [8] | Platform | No | Yes | No | High: hardware support varies; clustering costs battery [8] | Platform |
| **Wi-Fi Direct** | Framework [9] | Platform | No | Yes, no router needed | No | Medium to high: group formation, user invitation prompts, location mode needed for discovery [9] | Platform |
| **Android NSD (mDNS/DNS-SD)** | Framework [10] | Platform | No | Yes, on the home Wi-Fi | No | Low | Platform |
| **Noise protocol (noise-java)** | Signal fork 0.1.1, 27 Feb 2024 (Maven Central) [24] | MIT [24] | No | Yes | No | Medium | Stale (no 2025-2026 release found) |

---

## 3. Details and evidence

### 3.1 Topology: primary-phone server versus peer-to-peer

**(a) One phone runs a small HTTP server, the other is a client.**
- The server phone must keep a listening socket alive. On Android, a background app is not allowed to do that reliably, so it needs a foreground service with a notification. Android 14 and later require a declared foreground service type per service, with a matching permission [11]. The types that fit are `connectedDevice` (needs one of several permissions such as `CHANGE_WIFI_STATE`, which Homie would hold) or `specialUse` (free-text justification reviewed by Google Play only if you publish there) [11]. `dataSync` has a time limit introduced in Android 15 and a documented migration guide [Unverified: the 6-hour-per-24-hours figure is from memory; read the migration page before relying on it] [30].
- The phone that is the server being off, away or out of battery breaks the other phone, unless the other keeps a full copy. A full copy plus the ability to edit offline plus merging later is exactly peer-to-peer. So (a) is either fragile or collapses into (b).
- Library notes: Ktor server is Apache-2.0 and actively developed [27]. NanoHTTPD is BSD-3-Clause but its last release was 2016 and last push 2023 [27]. Neither is needed if the protocol is a few message types over a plain TLS socket, which the JDK provides.

**(b) Peer-to-peer: each phone has all the data; when they can reach each other they exchange what the other is missing.**
- Works with one phone off: each phone is fully usable alone. The data the other phone missed arrives the next time they meet.
- Each phone is the other's backup (see section 3.7).
- The cost is merge logic. At two devices and household scale this is small (sketch in 3.3).

**The catch both share: "meeting".** Without Google's push servers there is nothing to wake a phone. The sync only happens when one side is listening. Options, cheapest first:
1. **Both apps open at once** with a "Sync now" button. Needs no foreground service, but two people rarely have the app open at the same moment.
2. **One phone always listens** via a foreground service ("Homie is keeping your phones in sync", minimum-importance notification). The other phone dials whenever it opens the app on home Wi-Fi, and also on a periodic WorkManager job (WorkManager runs when the system allows, so timing is not guaranteed).
3. **Both phones listen** (symmetric). Same code, double the battery.
Recommendation: build the protocol symmetric, ship option 1 first, then add option 2 as a setting and measure battery on the real phones. Which phone should listen (mother's, who is home more, or the child's) is an open question.

### 3.2 Discovery and transport

- **NSD / mDNS.** `NsdManager.registerService` advertises a name, type and port, and `discoverServices` plus `resolveService` find the peer [10]. Use a dynamic port (`ServerSocket(0)`) [10]. The docs say to stop discovery when the activity pauses because discovery is expensive [10]. Known real-world risks, none verified here: routers with client (AP) isolation, guest networks, and mesh systems that drop multicast. Fallback: remember the last working IP, and let the QR re-scan refresh it.
- **Android 17 and NSD.** `NsdManager#resolveService` and `registerServiceInfoCallback` yield IP addresses that can be connected to without `ACCESS_LOCAL_NETWORK` [1]. Android 17 also adds a system-run NSD picker, `DiscoveryRequest.FLAG_SHOW_PICKER`, so the user chooses one device and the app needs no permission [1]. A picker would be an extra tap for a mother, so prefer asking for the permission once during pairing.
- **Wi-Fi Direct.** Needs `NEARBY_WIFI_DEVICES` (API 33+), `ACCESS_FINE_LOCATION` up to API 32, and Location mode on for `discoverPeers` and friends [9]. It works without a router, but is a connect-with-invitation flow. Treat as an optional "no Wi-Fi" fallback, if ever.
- **Wi-Fi Aware.** Android 8.0+, but each device must report `FEATURE_WIFI_AWARE`; availability can vanish when Wi-Fi Direct, a hotspot or tethering is in use; clustering consumes battery while any session is open; messages are limited to about 255 bytes and data goes over an IPv6 socket after a network request [8]. Not worth it for a home with a router.
- **Google Nearby Connections.** Docs describe fully offline peer-to-peer using Bluetooth, BLE and Wi-Fi, with Bytes (up to 32 KB), File and Stream payloads, and three strategies (Cluster, Star, Point-to-Point) [5][6]. Setup needs `NEARBY_WIFI_DEVICES`, `BLUETOOTH_ADVERTISE/CONNECT/SCAN` (API 31+), and the Play services SDK [7]. When the Play services Nearby SDK is used, Google collects discovery and connection latency, reliability, throughput, plus device model, country, build version and app package name, and the user can switch this off in Settings > Google > Usage & diagnostics [5]. I could not find the specific terms of service text, or confirm whether this telemetry is queued while offline [Unverified]. It is a proprietary service, not shipped code, so the licence rule is not breached, but it requires Google Play services on both phones and does not fit "nothing leaves the home by default" unless the user has diagnostics off. It also still needs the app to be running on both phones, so it does not solve "meeting". **Skip.**
- **Link encryption, recommended: mutual TLS 1.3 with pinned self-signed keys.**
  - Each phone generates an EC P-256 key and a self-signed certificate on first run (Android Keystore can generate the pair [Unverified]; or generate with the JDK and store in Keystore-wrapped storage).
  - Pairing, done once by the child: Phone A shows a QR containing `{household_id, A's certificate SHA-256, 128-bit random pairing secret, A's current IP:port}`. Phone B scans it, connects over TLS, and checks A's certificate matches the fingerprint (this blocks anyone else on the Wi-Fi). B then sends its own certificate and an HMAC of the TLS session's exporter value keyed with the pairing secret. A checks the HMAC and pins B's certificate. From then on, both sides accept only each other's pinned certificate. The pairing secret is discarded.
  - Use a custom `X509TrustManager` that compares the certificate fingerprint; no certificate authority is involved, so certificate transparency (enabled by default for apps targeting 17 [2]) should not apply [Unverified; test]. Do not use cleartext HTTP (Android is moving to deprecate `usesCleartextTraffic` [3]).
  - If a phone is replaced, re-pair; the old pin is removed in Settings.
- **Alternative: Noise.** noise-java by Rhys Weatherley is MIT, with a Signal fork on Maven Central (0.1.1, 27 Feb 2024) [24]. A `Noise_XXpsk3` pattern with the QR secret as the pre-shared key would work and needs no certificates, but means writing your own framing and trusting a small, stale library. TLS via the platform is the lower-risk choice for one developer.

### 3.3 Recommended sync design (sketch)

**Identities**
- `household_id`: 128-bit random, created by the first phone, put in the pairing QR.
- `device_id`: 128-bit random per *install*. If the app finds a database but no install marker (the marker lives in `getNoBackupFilesDir()`, which Android never backs up [12]), it is a restored copy and must create a new `device_id`. This stops two phones issuing the same sequence numbers.
- `node.id` and `history.id`: random UUIDs (UUIDv7 gives time-ordered inserts; v4 is fine). Replaces integer primary keys.
- Photos: `sha256(bytes)` hex string.

**Clock (HLC)**
- An HLC is a pair (physical time in ms, logical counter), extended with `device_id` for a total order. On a local event: `pt = max(now, last.pt)`; if `pt == last.pt` increment the counter, else reset it to 0. On receiving a remote stamp: `pt = max(now, last.pt, remote.pt)` with the counter rules in the paper [26].
- Store as a sortable string such as `<13-digit ms>-<4-digit counter>-<device short id>`.
- Protect against a phone with a very wrong clock: refuse to advance the local HLC more than a set limit [Estimate: 24 hours] beyond local time, and show "Check the date on Mum's phone" instead of silently accepting it.

**Data**
- `change` table (append-only, one row per field edit): `device_id`, `seq` (per-device counter, no gaps), `hlc`, `node_id`, `field`, `value`, `prev_op` (the change this author last saw for that field). Primary key `(device_id, seq)`.
- Fields: `kind, name, parent_id, notes, tags, category, photo, qty, expiry, deleted`. A "create" is a batch of field changes. A "move" is a change to `parent_id` and carries the text location snapshot in the history row.
- `node` table: materialised current values, rebuilt per field by taking the change with the highest HLC. `history` rows are immutable inserts keyed by UUID (a set union, so they cannot conflict), carrying the same location text snapshot as today.
- `peer_state`: for each known device, the highest `seq` I have received.

**Protocol (over the pinned TLS socket)**
1. Both sides send `hello {household_id, device_id, version vector {device_id: max_seq}, protocol_version}`.
2. Each computes what the other lacks and sends those `change` and `history` rows in `seq` order in batches (about 500 rows each [Estimate]). The receiver inserts them idempotently (duplicate `(device_id, seq)` is ignored), applies the HLC rule per field, and replies with its new vector.
3. Both exchange the lists of photo hashes needed by live nodes and request missing ones; files stream with a length prefix, are written to a temporary name, checked against the hash, then renamed. A broken transfer restarts at that file.
4. End with `done`; both show "Up to date with Mum's phone, 14:32".
Because ingest is idempotent and order-independent, an interrupted sync is harmless and can be repeated.

**Tombstones and size**
- Delete = a change `deleted=true` with its own HLC (a tombstone). Keep tombstones; they are tiny. They can be compacted only once both devices have acknowledged beyond them. With two devices, that is easy to know from the version vectors.
- Log size [Estimate]: a household with a few thousand items and tens of thousands of edits at about 150 bytes each is a few megabytes, small next to photos.

**Photos and the 2 GB limit**
- Downscale and recompress on capture and keep only that version. [Estimate] about 150 to 400 KB per photo plus a small thumbnail means a library of several thousand photos fits well inside 2 GB. Measure with real photos.
- Metadata syncs first so the other phone sees the item at once, with a placeholder, and photos fill in.
- Photos no longer referenced by a live node or history entry are deleted after a grace period [Estimate: 30 days].
- Show "Homie is using 640 MB of 2 GB" and refuse new photos at the cap; both phones carry the same data, so both reach it together.

### 3.4 Conflicts: what simple, good designs do, and what the user sees

| Situation | Rule | What the user sees |
|---|---|---|
| Each phone edits a different field of the same item (rename on one, move on the other) | Per-field LWW: both changes survive | Nothing. |
| Both rename the same item | Higher HLC wins; the other value is kept in the log | A small note on the item: "Both phones changed the name. Showing 'Winter coat'. The other was 'Big coat'. [Use that one]". |
| Both move the same item to different places while apart | Higher HLC wins `parent_id`; both moves stay in history | "Last seen" shows the newer place. History lists both, with who and when. This matches reality best, because the later physical move is the likelier truth. |
| A moves box X into Y, B moves Y into X (would make a loop) | Replay moves in HLC order; skip a move that would create a loop. Same result on both phones [25] | The skipped item stays where it was, with a note "Couldn't move X into Y because Y was moved into X". Rare. |
| A deletes a box, B puts an item into it (the box was non-empty after merge) | The existing rule "nothing is orphaned" decides: the delete loses and the box is shown again | Note on both phones: "Mum put the scarf in the Blue box, so the box was kept." Alternatives are to move the contents to the box's parent, or to keep the box in Trash; both lose less obviously. |
| A deletes an item, B edits it | Delete wins if its HLC is later, otherwise the edit revives it (an "update wins over older delete" rule is also reasonable) | Item is in Trash for 30 days (planned in v0.2) so nothing is lost. |
| Both change `qty` | LWW is lossy: both took one out, result is off by one | Accept in v1; the v0.6 stock-lot journal records events and merges as a set. |

Why not Automerge or Yjs for this: they merge documents well, but a household tree with moves needs the loop handling above, and Kleppmann et al. show that naive concurrent moves in a replicated tree produce cycles or duplicates unless the algorithm is built for it [25]. The "replay moves in timestamp order, skip those that would create a loop" idea comes from that paper and is simple at this size. Detect "true concurrency" cheaply: every field change stores `prev_op`; a conflict note is shown only if the winner's `prev_op` is not the loser (they did not see each other).

### 3.5 Libraries that were looked at

- **cr-sqlite** [13]: MIT. A SQLite extension that makes tables conflict-free replicated relations. Latest tagged release is v0.16.3 (17 Jan 2024). The last upstream-looking activity before this year was 2024; then in August 2026 two contributors added Android ABI builds and a 16 KB page-size alignment fix [13]. The README says to load the extension first on every connection, that `main` may not be fully stable, and that some CRDT types are still being implemented [13]. Android's built-in SQLite does not load extensions, so you need a bundled SQLite; `BundledSQLiteDriver` has an `addExtension` function in recent AndroidX releases [28]. It gives per-column LWW and delete handling but no transport, no pairing, no HLC control, and no tree-loop logic. For two phones the saving over the hand-written design is small and the dependency risk is real. Verdict: do not adopt in v1.
- **Automerge** [14][15]: core is MIT and very active (js 3.5.0 on 16 Sep 2026). `automerge-java` v0.0.9 (22 Apr 2026) wraps the Rust core through JNI and ships an Android AAR [14]. 0.0.x signals an early API; the Java repo had no `LICENSE` file at its root and GitHub reported no licence, so the licence is unclear until confirmed [14]. Verdict: wrong shape (document model) and an unconfirmed licence.
- **y-crdt (yrs)** [16]: MIT, yrs v0.28.2 on 19 Nov 2026. Bindings listed: yffi (C), ykt (Kotlin), ywasm and others. The README does not say how current ykt is [16]. Document-oriented; same verdict.
- **Couchbase Lite** [19]: Community Edition uses a custom licence agreement and peer-to-peer sync is Enterprise-only. Not allowed.
- **Ditto** [20]: proprietary SDK; peer-to-peer mesh is a paid plan. Not allowed.
- **ObjectBox Sync** [21]: commercial; price on request. Not allowed.
- **PowerSync** [22]: needs the PowerSync Service (FSL licence, not open source) plus a backend database. Not allowed and needs a server.
- **Electric** [23]: needs Postgres and a sync service; no Android client listed.
- **SQLite session extension** [28]: produces and applies changesets for rows. It requires SQLite compiled with the session option, and I could not confirm that Android's framework SQLite or the AndroidX bundled build include it. It has no logical clock and no notion of tree moves. Not needed.
- **Syncthing / Syncthing-Fork** [17][18]: the official Android app was discontinued; its repository was archived on 3 Dec 2024 [17]. The community fork is alive: Syncthing-Fork v2.1.7.1 on "24 Nov" (the page showed no year; the sequence implies 2026), published from `researchxxl/syncthing-android` under MPL-2.0 [17]. Community threads describe the handover as messy and some people distrust the new repository [17]. It syncs files, not database rows, so a live SQLite file would conflict. It could carry an exported backup folder as a convenience, but asking a mother to install and configure a second app is the opposite of the goal. Not part of Homie.

### 3.6 Time budget [Estimate]

| Work | Estimate |
|---|---|
| Change-log model, HLC, materialiser, move/loop rule, tombstones, unit tests with two simulated devices | 1.5 to 2 weeks |
| TLS identity, QR pairing, NSD advertise and discover, sync session | 1.5 to 2 weeks |
| Photo store (hashing, resize, transfer, garbage collection) | about 1 week |
| Export/import zip, restore with new `device_id` | 3 to 4 days |
| Conflict notes UI in plain language | 3 to 5 days |
| Background listener, battery measurement on both real phones | 1 week plus observation time |
These are rough and assume one person who already knows Android.

### 3.7 Backup and phone replacement at zero cost

- **Second phone as backup.** Because each phone has the full inventory and photos, losing one phone costs nothing once they have synced. To set up a replacement: pair it as a new device (new `device_id`), and it pulls the entire log and photo set from the survivor. Caveat: changes made on the lost phone since its last sync are gone. Show "Last synced with the other phone: 3 days ago" on both phones so people know the risk.
- **Export file.** "Export backup" writes `homie-backup-YYYY-MM-DD.zip` containing a database snapshot (SQLite `VACUUM INTO` gives a consistent copy [Unverified for Android's framework SQLite version; the backup API is the fallback]) and the photo files. Save with the Storage Access Framework (`ACTION_CREATE_DOCUMENT`) so the user picks Files, a USB drive, or Drive. A share-sheet route via a `FileProvider` URI sends the file through WhatsApp or e-mail. WhatsApp's per-file limit is not verified here [Unverified]. Using WhatsApp or e-mail sends the file to those services: label the button "This leaves your home" for that route only. Android is changing implicit URI grants for `ACTION_SEND` starting Android 18, so add `FLAG_GRANT_READ_URI_PERMISSION` explicitly [3].
- **USB to laptop.** The app's private folder is not visible over USB file transfer, so the exported zip must be written to shared storage (Documents). Then the laptop copies it. No extra app needed.
- **Optional zip passphrase.** Encrypting the zip with a user-chosen passphrase (an authenticated cipher from the JDK or Tink, Apache-2.0 [Unverified]) protects a file that travels through chat apps. Decide whether it is worth the "forgot the passphrase" support burden for a mother.
- **Android Auto Backup** [12]:
  - Backs up to the user's Google Drive, up to 25 MB per app, does not count toward the user's quota, only the latest backup is kept, and runs roughly nightly on Wi-Fi when idle [12].
  - End-to-end encrypted on Android 9+ using the device PIN, pattern or password [12].
  - Because the cap is 25 MB, photos will not fit. If the database alone fits, it would be uploaded to Google, which breaks "nothing leaves the home by default" even though it is encrypted.
  - Control: `android:allowBackup="false"` disables it, but on some manufacturers' Android 12+ devices this turns off cloud backup but not device-to-device transfer [12]. For apps targeting 31+, `dataExtractionRules` lets you set `<cloud-backup>` and `<device-transfer>` separately: exclude everything from cloud backup, allow device transfer, so the "copy my apps and data to a new phone" setup flow still moves the database and photos [12]. You can also require encryption with `disableIfNoEncryptionCapabilities` [12].
  - If you want it, make it an opt-in setting labelled "Back up the list (not photos) to my Google account. This sends data to Google."
  - After any restore, regenerate `device_id` (see 3.3).
- **Backup is not the same as sync.** Syncing replicates mistakes: a delete reaches both phones. Keep the 30-day Trash and let the user export a dated zip occasionally; a small reminder after 30 days without an export is enough.

### 3.8 Recommended build order

1. **v1 (single phone), sync-ready.** UUID ids; `device_id`; HLC and per-field change log or per-field HLC columns; soft deletes and Trash; content-addressed, downscaled photos; export and import zip; new `device_id` on restore. Android Auto Backup restricted as in 3.7. This is already a complete product and the export/import path also covers "move to my new phone".
2. **v1.1.** QR pairing, TLS identity, NSD, manual "Sync now" while both apps are open, "last synced" label, conflict notes.
3. **v1.2.** Optional foreground listener on one or both phones, with battery numbers from the two real devices; periodic job on the dialing phone; photo sync polish.
4. **Later, only if needed.** Nearby, Wi-Fi Direct or Aware as a "no router" fallback; zip passphrase; opt-in Google backup of the list.

---

## 4. Traps

**Licence**
- Do not add Ditto, ObjectBox Sync, Couchbase Lite (non-OSI community licence and Enterprise-only P2P) or the PowerSync Service (FSL) [19][20][21][22].
- `automerge-java` showed no `LICENSE` at the repo root; confirm before adding [14].
- Syncthing-Fork is MPL-2.0 [17]. It is weak copyleft, and Homie would not ship it, so it can only be a separate app the user installs, never bundled.
- Google ML Kit barcode scanning is a proprietary Google SDK [Unverified]. For QR scanning, prefer ZXing core (3.5.3, 31 Jan 2024, Apache-2.0 [Unverified licence, version from Maven Central search]) with CameraX (Apache-2.0 [Unverified]).
- Google Play services (Nearby) is a proprietary dependency: do not make the core product depend on it [5][7].

**Privacy**
- Nearby Connections: Google collects performance and device metrics unless the user disables usage and diagnostics [5].
- Auto Backup uploads app data to Google Drive by default (encrypted with the device lock, but it still leaves the home) [12]; set rules to exclude it from the cloud.
- WhatsApp or e-mail export leaves the home; label it.
- Syncthing uses public discovery and relay servers by default [Unverified]; one more reason not to depend on it.
- Never log item names or place names at the default level (project rule); sync logs should show counts, not content.
- The mDNS advertisement is visible to everyone on the Wi-Fi. Put only an opaque, hashed household tag in it, never names. The pinned TLS keys mean strangers cannot read data even if they see the service.

**Android 17 (API 37) and background**
- Android 17 became stable on 16 June 2026 (API 37) [4].
- **Local network permission** [1][2]: for apps targeting 37, outgoing TCP, incoming TCP, and UDP unicast/multicast/broadcast to and from LAN addresses require `ACCESS_LOCAL_NETWORK`. It applies to all networking APIs, including raw sockets, OkHttp and `.local` name resolution. It is in the `NEARBY_DEVICES` permission group, so a user who already granted another permission in that group is not asked again [1]. Failure looks like a TCP timeout or UDP `EPERM` [1]. Apps targeting 36 or lower with `INTERNET` get an implicit grant, which is temporary [1].
  - Dialer side: addresses obtained via `NsdManager` resolve calls are exempt [1].
  - Listener side: "accepting an incoming TCP connection" requires the permission [1]. So the listening phone needs the grant, and the one-time permission prompt should be part of the child-guided pairing. Whether `NsdManager.registerService` (advertising) itself needs it is not stated; test [see section 5].
  - The Android 16 opt-in used `NEARBY_WIFI_DEVICES` and `RESTRICT_LOCAL_NETWORK`; that guidance is now deprecated [1]. `NEARBY_WIFI_DEVICES` is still what Wi-Fi Direct, Wi-Fi Aware and Nearby need on API 33+ [7][8][9]; plain NSD plus sockets does not need it, only `ACCESS_LOCAL_NETWORK` when targeting 37.
  - Test with `adb shell am compat disable RESTRICT_LOCAL_NETWORK <package>` (documented for the old opt-in; check it still applies on 37) [1].
  - If the user denies or later revokes it, Homie must say plainly "Allow 'Nearby devices' so your phones can find each other", and keep working alone.
- **Foreground service types**: declare `connectedDevice` (or `specialUse`) with its permission; `FOREGROUND_SERVICE` is also required [11]. Do not use `shortService` (about 3 minutes, then ANR) [11]. `dataSync` has a time limit and a migration guide [30]. A foreground service cannot be started from the background freely (restrictions apply, with exemptions) [11].
- **App memory limits** apply to all apps on Android 17; a leaky sync service could be killed [3]. Stream photos instead of loading them into memory.
- **Certificate transparency** is on by default for apps targeting 37 and ECH is used for TLS where supported [2]. Neither should affect a pinned LAN connection, but test the pinned TLS on 37.
- **Phone makers** often kill background services more aggressively than stock Android. This is widely reported but I did not verify it for these two phones. Check the owners' phone brands and their battery settings. An "unrestricted battery" exemption for Homie may be needed on the listener phone.
- **Battery**: NSD discovery is "an expensive operation" and should be stopped when the screen is not in use [10]. Wi-Fi Aware clustering also drains battery while a session is open [8]. A multicast lock that stays held can keep the Wi-Fi chip awake [Unverified]. No numbers are available; measure on both phones with `adb shell dumpsys batterystats` over a week.
- **Home network**: router client isolation, guest Wi-Fi, mesh nodes, or a phone using a different band or VPN may block phone-to-phone traffic [Unverified]. A VPN app on a phone may route LAN traffic wrongly.

**Sync correctness**
- Integer primary keys, `AUTOINCREMENT`, and "deleting a node deletes its history" (current design) are incompatible with sync; history must be kept and tombstoned.
- Restoring a backup under the old `device_id` forks the log. Always regenerate it.
- Phone clock errors poison LWW; clamp and warn.
- Do not sync the SQLite file itself (Syncthing, Drive, copy). Two writers will corrupt or overwrite each other.

---

## 5. Open questions that only testing on the two phones can answer

1. Does NSD discovery and resolution work between these two phones on the actual home router (client isolation, mesh nodes, 2.4 versus 5 GHz, guest network)? How long does it take?
2. On Android 17, does `NsdManager.registerService` (advertising) require `ACCESS_LOCAL_NETWORK` when targeting 37, and does the permission prompt read clearly to the mother? Is accepting a connection from an NSD-resolved peer exempt on the listening side or not?
3. What do the two phones' makers do to a foreground service after hours or days (killed, throttled, Wi-Fi sleep)? Does an "unrestricted battery" setting hold on both?
4. What is the battery cost per day of the listener service (screen off, Wi-Fi on) with and without a multicast lock? Is it acceptable on the mother's phone?
5. Is the foreground-service notification acceptable to her, or confusing? Can it be made minimum-importance and still survive?
6. Does a Wi-Fi network change, phone sleep (Doze), or the router's DHCP lease change the peer address often enough to break the cached address? How often must discovery repeat?
7. Does Android's framework SQLite on these phones support `VACUUM INTO`? (Needed for a clean export; fallback is the backup API.)
8. Does the Keystore-backed self-signed key generation work as expected on both phones, and does TLS with a custom trust manager behave on API 37 with certificate transparency enabled?
9. How large are real photos after downscaling, and how fast is a full sync of the initial library over the home Wi-Fi (megabytes per second between these phones)?
10. How often does the real use create concurrent edits at all? (Likely very rare, which supports keeping the conflict design simple.)
11. Does Android's phone-to-phone setup transfer carry Homie's database and photos when cloud backup is excluded but device transfer is allowed, on these two phones' makers?
12. What is the WhatsApp file size limit that applies when sharing an export zip, and is a passphrase on the zip worth it?
13. Is Google Play services present and current on both phones? (Only relevant if Nearby is ever added.)

---

## 6. Sources

1. https://developer.android.com/privacy-and-security/local-network-permission - Android 17 `ACCESS_LOCAL_NETWORK` rules, what traffic is covered, exemptions for NSD-resolved addresses, split by target SDK. [Verified]
2. https://developer.android.com/about/versions/17/behavior-changes-17 - Android 17 behaviour changes for apps targeting API 37: local network permission, CT on by default, ECH, native library loading. [Verified]
3. https://developer.android.com/about/versions/17/behavior-changes-all - Android 17 changes for all apps: memory limits, cleartext deprecation plan, implicit URI grants for ACTION_SEND ending in Android 18. [Verified]
4. https://developer.android.com/blog/posts/android-17-is-here - Android 17 release announcement (stable date 16 June 2026 as reported by search results; the blog page itself was not opened). [Search result only]
5. https://developers.google.com/nearby/connections/overview - Nearby Connections overview: fully offline P2P, mediums, payload types, analytics collected by the Play services SDK and how to opt out. [Verified]
6. https://developers.google.com/nearby/connections/strategies - Nearby strategies: Cluster, Star, Point-to-Point. [Verified]
7. https://developers.google.com/nearby/connections/android/get-started - Nearby permissions for Android (NEARBY_WIFI_DEVICES, BLUETOOTH_*), Play services setup. [Verified]
8. https://developer.android.com/develop/connectivity/wifi/wifi-aware - Wi-Fi Aware: requirements, permissions, 255-byte messages, battery note on clustering. [Verified]
9. https://developer.android.com/develop/connectivity/wifi/wifi-direct - Wi-Fi Direct: permissions, location mode needed for discovery, group owner. [Verified]
10. https://developer.android.com/develop/connectivity/wifi/use-nsd - NSD guide: register, discover, resolve, dynamic port, stop discovery when paused. [Verified]
11. https://developer.android.com/develop/background-work/services/fgs/service-types - Foreground service types and prerequisites (connectedDevice, dataSync, specialUse, shortService). [Verified]
12. https://developer.android.com/identity/data/autobackup - Auto Backup: 25 MB cap, Google Drive, E2E encryption, opt-out, data-extraction-rules, device-transfer, `getNoBackupFilesDir()`. [Verified]
13. https://github.com/vlcn-io/cr-sqlite - cr-sqlite repo (MIT, README warnings); commit history via https://api.github.com/repos/vlcn-io/cr-sqlite/commits and latest release v0.16.3 via https://api.github.com/repos/vlcn-io/cr-sqlite/releases/latest. [Verified]
14. https://github.com/automerge/automerge-java - automerge-java README and HACKING (JNI wrapper, Android AAR); releases via https://api.github.com/repos/automerge/automerge-java/releases (v0.0.9, v0.0.8). [Verified]
15. https://github.com/automerge/automerge - Automerge core repo (MIT; js 3.5.0, 16 Sep 2026; pushed 30 Nov 2026) via https://api.github.com/repos/automerge/automerge. [Verified]
16. https://github.com/y-crdt/y-crdt - y-crdt repo (bindings list) and https://raw.githubusercontent.com/y-crdt/y-crdt/main/LICENSE (MIT); v0.28.2 on 19 Nov 2026 via the GitHub API. [Verified]
17. https://github.com/researchxxl/syncthing-android/releases - Syncthing-Fork releases (v2.1.7.1 latest); also https://github.com/Catfriend1/syncthing-android (README: MPL-2.0), https://forum.syncthing.net/t/discontinuing-syncthing-android/23002 (discontinuation announcement), https://itsfoss.com/news/syncthing-android-app-no-more/ (coverage; repo archived 3 Dec 2024), https://discuss.privacyguides.net/t/which-syncthing-fork-should-one-use-after-the-projects-handover/34966/2.md (handover discussion). [Verified/search]
18. https://github.com/syncthing/syncthing - Syncthing core (tags up to v2.1.7 via `git ls-remote`). [Verified]
19. https://www.couchbase.com/products/editions/mobile/ - Couchbase edition comparison (P2P sync is Enterprise); https://www.couchbase.com/blog/?p=11636 - Couchbase blog on Community Edition licence terms (shown in search results, not opened). [Search result only]
20. https://www.ditto.com/pricing/p2p-sync , https://ditto.com/pricing/cloud-sync , https://www.ditto.com/legal/supplemental/license - Ditto P2P plan, free cloud tier, licence terms. [Search result only]
21. https://objectbox.io/sync and https://objectbox.io/faq/ - ObjectBox Sync is commercial; Mesh Sync described. [Search result only]
22. https://www.powersync.com/blog/powersync-supports-fair-source and https://www.powersync.com/legal/licensing-terms - PowerSync Service under FSL; client SDKs permissive. [Search result only]
23. https://electric.ax/docs/intro - Electric: Postgres read-path sync engine; clients TypeScript and Elixir. [Verified]
24. https://github.com/rweather/noise-java and https://github.com/signalapp/noise-java - noise-java (MIT); Signal fork 0.1.1 on Maven Central, 27 Feb 2024. [Search result; Maven date verified via search.maven.org]
25. https://martin.kleppmann.com/2021/10/07/crdt-tree-move-operation.html - Kleppmann et al., highly-available move operation for replicated trees (avoiding cycles). [Search result]
26. https://www.cse.buffalo.edu//~demirbas/publications/hlc.pdf - Kulkarni et al., Hybrid Logical Clocks (Logical Physical Clocks, OPODIS 2014). [Search result]
27. https://github.com/ktorio/ktor (Apache-2.0, pushed 30 Nov 2026; latest 3.x tag 3.6.2) and https://github.com/NanoHttpd/nanohttpd (BSD-3-Clause; 2.3.1 on 12 Aug 2016; last push 25 Jul 2023). [Verified via GitHub API/git tags; Ktor release date not found]
28. https://developer.android.com/reference/androidx/sqlite/driver/bundled/BundledSQLiteDriver - AndroidX bundled SQLite driver, `addExtension`. [Search result; session extension support not confirmed]
29. https://search.maven.org (query for `com.google.zxing:core`) - ZXing core 3.5.3, 31 Jan 2024. The Maven Central search index appeared stale for other artifacts (Ktor showed 3.2.0), so treat its dates as lower bounds. [Verified, low confidence]
30. https://developer.android.com/about/versions/15/changes/datasync-migration - Android 15 dataSync foreground service migration guide (linked from the service-types page, not opened). [Not opened]
