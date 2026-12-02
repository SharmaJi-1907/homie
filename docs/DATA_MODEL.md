# Data model

Everything Homie knows is in one SQLite database inside the app's private storage, plus photo files next to it. It is managed by Room 3 with `BundledSQLiteDriver`, in the `:data` module. The tree rules live in the pure-Kotlin `:core` module so they can be tested fast on the JVM.

This page describes the model from **v1.0**. v1.0 is a single-phone app, but the model is **sync-ready** from the first release, so v1.2 can sync two phones without rewriting existing data. Evidence and trade-offs: [reports/Homie phone-only.md](../reports/Homie%20phone-only.md).

The old Python v0.1 tables (integer ids, `data/homie.db`) live on only in `prototype/` as frozen reference. They are not migrated: nobody has real data in them.

## The idea: one tree

A home is a tree. A jacket is on a shelf, the shelf is in a cupboard, the cupboard is in a bedroom. A charger is in a laptop bag, and the bag is in the hall.

Homie stores every one of these as the same kind of record, a **node**, with a pointer to the node it is inside. Rooms, shelves, boxes and belongings differ only in their `kind`.

```
Bedroom                    place
└── Cupboard               place
    ├── Top shelf          place
    │   └── Blue jacket    item
    └── Blue trunk         container   "winter clothes, blankets"
        └── Wool shawl     item
```

Why one table and not separate tables for places and items: a box is both a thing you own and a place that holds things. It needs a photo, a description, a history and the ability to move, exactly like an item. The reasoning is in [decision 0002](decisions/0002-one-tree-for-places-boxes-and-items.md). It still holds.

## Tables

Five tables. Names are stored in `node`; every spelling of a name is in `alias`.

```mermaid
erDiagram
    DEVICE ||--o{ HISTORY : "wrote"
    DEVICE ||--o{ CHANGE : "wrote"
    NODE ||--o{ NODE : "holds"
    NODE ||--o{ ALIAS : "is also called"
    NODE ||--o{ HISTORY : "has been in"

    DEVICE {
        text device_id PK
        text display_name
        int created_at
    }
    NODE {
        text id PK
        text kind
        text name
        text parent_id FK
        text notes
        text category
        text tags
        int qty
        text expiry
        text photo_hash
        text colour
        int created_at
        int updated_at
        int deleted_at
        text hlc
    }
    ALIAS {
        text id PK
        text node_id FK
        text text
        text script
        text key
        text source
        int created_at
        int deleted_at
    }
    HISTORY {
        text id PK
        text node_id FK
        text event
        text parent_id
        text location
        text evidence
        text device_id FK
        int at
        text hlc
    }
    CHANGE {
        text device_id PK
        int seq PK
        text hlc
        text entity
        text entity_id
        text field
        text value
    }
```

### Conventions that apply to every table

- **Ids** are random UUIDs stored as text, for nodes, aliases and history rows. See "Why integer ids were dropped" below.
- **Times** are UTC epoch milliseconds, stored as integers. There is no timezone to lose and no text parsing. The screen turns them into "3 din pehle" or a local date. `expiry` is the one exception: it is a calendar date (`YYYY-MM-DD`), because "expires 5 Dec" means the same day wherever the phone is.
- **HLC** (hybrid logical clock) is a sortable text stamp, `<13-digit ms>-<4-digit counter>-<device short id>`. It gives every edit a total order across phones even when their clocks differ a little. Rules for creating and merging it are in [Interfaces](API.md#merge-rules).
- **Soft delete.** Rows are never removed when a person deletes something. `deleted_at` is set instead. See "Soft delete and the Trash".
- **Foreign keys** are enforced. Because deletes are soft, they rarely matter at run time.
- **Tags** are a comma-separated string. Enough for household scale. If tags need counts, renaming or a hierarchy, they move to their own table.

### `device`

One row per install of the app on a phone. At least one row exists (this install); from v1.2 the other phone's row is added by pairing.

| Column | Type | Notes |
|---|---|---|
| `device_id` | text, primary key | Random UUID, made on first run |
| `display_name` | text | "Mummy's phone". Shown in history ("put there by Mummy's phone") and sync notes |
| `created_at` | integer | UTC ms |

Rules:

1. **A restored backup gets a new `device_id`.** The app keeps an install marker in `getNoBackupFilesDir()`, which Android never backs up. A database with no marker is a restored copy. Without this, two phones could issue the same `change.seq` numbers.
2. The row for this install is marked in a small settings table (`this_device`), not in `device` itself, so the table is the same on both phones after sync.

### `node`

| Column | Type | Notes |
|---|---|---|
| `id` | text, primary key | UUID |
| `kind` | text, required | `place`, `container` or `item` |
| `name` | text, required | Display name, 1 to 200 characters. Not unique: two rooms can each have a "Top shelf" |
| `parent_id` | text, references `node.id` | What this node is inside. Empty for a top-level place, or for an item not kept anywhere yet |
| `notes` | text | Free text. For a box, a line saying what is inside |
| `category` | text | Free text. Suggested: Clothes, Groceries, Electronics, Documents, Accessories, Other |
| `tags` | text | Comma-separated, lower case, no duplicates |
| `qty` | integer, 0 or more | Default 1 |
| `expiry` | text, nullable | `YYYY-MM-DD`. Used from v1.1 |
| `photo_hash` | text, nullable | SHA-256 of the stored photo bytes. See "Photos" |
| `colour` | text, nullable | Colour name from AndroidX Palette (about 12 names, with Hindi names). Used from v1.1 |
| `created_at` | integer | UTC ms |
| `updated_at` | integer | UTC ms. Changes on every edit or move |
| `deleted_at` | integer, nullable | Set when the node is in the Trash |
| `hlc` | text | Clock of the last change to any field of this node |

The three kinds:

| Kind | Meaning | Examples | Can hold things |
|---|---|---|---|
| `place` | A fixed spot | Bedroom, cupboard, top shelf | Yes |
| `container` | A holder that can itself be moved | Box, trunk, bag, suitcase | Yes |
| `item` | A belonging | Jacket, passport, charger | No |

Rules:

1. **Only places and containers hold things.** A node's parent must be a `place` or a `container`. To put something inside an item, change the item into a container first.
2. **No loops.** A node cannot be moved inside itself or inside anything it holds.
3. **Nothing is orphaned.** A node that holds live (not deleted) children cannot be deleted, and cannot be changed into an `item`.
4. **Location is computed, not stored.** A node's location is the names of everything it is inside, outermost first, joined with ` > `: `Bedroom > Cupboard > Top shelf`. Moving the trunk therefore moves everything in it, with no other rows changing.
5. **Current values are a cache of the log.** The `node` row holds the current value of each field. When two phones disagree, each field takes the value of the change with the highest HLC (per-field last-writer-wins).

These rules are code in `:core` and run on every write. Room enforces only the foreign key.

### `alias`

Every spelling of a node's name. This is what makes "charger", "चार्जर" and "chargar" find the same thing. Search never reads `node.name` directly; it scans `alias.key`.

| Column | Type | Notes |
|---|---|---|
| `id` | text, primary key | UUID |
| `node_id` | text, references `node.id`, required | |
| `text` | text, required | The spelling as written or heard, NFC-normalised |
| `script` | text, required | `latn` (Roman, including Hinglish) or `deva` (Devanagari) |
| `key` | text, required, **indexed** | The phonetic key. See below |
| `source` | text, required | `typed`, `voice`, `correction` or `model` |
| `created_at` | integer | UTC ms |
| `deleted_at` | integer, nullable | Soft delete |

Rules:

- Each node has at least its display name as an alias. Where known it also has the English, the Devanagari and the Roman (Hinglish) forms.
- **A correction adds an alias.** If she says "chargar" and picks the charger tile, "chargar" becomes an alias of that node with `source = correction`. The next try matches at once.
- `model` aliases (v1.3, optional AI) are suggestions she confirmed. They are never written without a tap.

**The phonetic key.** It is computed in app code (`:core`, class `PhoneticKey`), not by a SQLite tokenizer. The same function runs when an alias is written and when a spoken or typed query is read. Steps: NFC, lower case, aspirates unaspirated (`bh` to `b`, `kh` to `k`), `w` to `v`, `z` to `j`, long vowels shortened, vowels after the first letter dropped. A table maps Devanagari letters into the same key space, so "charger" gives `crgr` and "चार्जर" gives `crjr`. The matcher then scores keys with a weighted edit distance that treats confusable pairs as cheap (j~g, s~sh, t~d, k~g, b~v).

If the key algorithm ever changes, every `key` must be recomputed. That needs a migration (see below), and the change log does not record `key` because every phone can recompute it.

Scale: a household has a few thousand aliases. A scan of the `key` column is fast enough. If a test with 3,000 synthetic rows is too slow on the phone, an FTS5 index over the Latin key column only is added (the bundled SQLite driver includes FTS5).

### `history`

Where a node has been. This is what answers "where did I last put it?". Rows are **immutable**: they are only ever inserted.

| Column | Type | Notes |
|---|---|---|
| `id` | text, primary key | UUID |
| `node_id` | text, references `node.id`, required | The thing that was put somewhere |
| `event` | text, required | `created`, `moved`, `confirmed` (still here), `not_found` (yahan nahi hai) or `found` (mil gaya) |
| `parent_id` | text | What it was put inside. Kept as plain text with no foreign key |
| `location` | text | The full location at that moment, kept as text |
| `evidence` | text | `typed`, `voice` or `photo`: how this was recorded |
| `device_id` | text, references `device.device_id` | Which phone wrote it |
| `at` | integer | UTC ms |
| `hlc` | text | |

Rules:

- One row is written when a node is created and one each time its parent changes. "Still here", "yahan nahi hai" and "mil gaya" write their own rows.
- The newest `created`, `moved`, `confirmed` or `found` row is the **last seen**: where the node is now and since when. `not_found` does not move it; it makes the app mark the item "not where we thought" and ask the person.
- `location` is a snapshot on purpose. History stays readable after a room is renamed or a box is deleted.
- **History is never deleted**, not even when its node goes to the Trash or is purged. Rows from two phones are a set union by `id`, so they cannot conflict.

One subtlety. When a trunk moves, the things inside it get no new history rows, because they did not change parent. Their computed location is right, and their own "last seen" date is still the day they went into the trunk. That is honest: nobody has looked at them since.

### `change`

An append-only log, one row per field edit. It is written from v1.0, even though v1.0 never syncs, so that v1.2 can send the whole past to the other phone.

| Column | Type | Notes |
|---|---|---|
| `device_id` | text | The phone that made the edit |
| `seq` | integer | Per-device counter, increasing, no gaps |
| `hlc` | text | Clock of this edit |
| `entity` | text | `node`, `alias` or `history` |
| `entity_id` | text | The row's UUID |
| `field` | text | For example `name`, `parent_id`, `qty`, `deleted_at`. For an insert of an immutable row, the field is `*` |
| `value` | text | JSON of the new value |
| `prev_hlc` | text, nullable | `hlc` of the change this edit replaced for the same field, as this phone saw it. Empty for a first value. Lets v1.2 sync tell a real conflict from an edit made in sequence ([Interfaces](API.md#merge-rules)) |

Primary key: (`device_id`, `seq`).

Rules:

- A create is a batch of field changes. A move is a change to `parent_id` (plus a `history` row with its location text). A delete is a change to `deleted_at`.
- The write to the table and the write to the log happen in one database transaction, or neither happens.
- An index on (`entity_id`, `field`, `hlc`) finds the latest change to a field, which gives `prev_hlc` for the next edit and lets sync merge one field quickly.
- The log is the source of truth for sync. `node` and `alias` rows are materialised views of it.
- Size: tens of thousands of edits at about 150 bytes each is a few megabytes (estimate). Small next to photos.
- Not logged: `key` (recomputed), `updated_at`, `colour` suggestions that were not accepted.

## Soft delete and the Trash

Deleting a node (or an alias) sets `deleted_at`. The node disappears from the home screen, search and place pickers. It appears in **Trash** for **30 days**, where it can be restored with one tap.

- A node that holds live children cannot be deleted: nothing is orphaned.
- Restoring a node whose parent is also in the Trash restores the parent chain, or asks for a new place.
- After 30 days a daily job purges the node row, its aliases and its photo (if no other row uses it). `history` rows stay.
- A deletion is a change like any other (`field = deleted_at`). On two phones that is a **tombstone**: it syncs, and it wins or loses by HLC. Tombstones are tiny and are kept.
- Soft delete is also the answer to "I deleted it by mistake" and to "sync copied my mistake to the other phone". It is not a replacement for a backup.

## Photos

- Taken with the system camera (`ACTION_IMAGE_CAPTURE` with an explicit URI grant). Homie needs no camera permission.
- Resized to 1024 px on the long side and saved as lossy WebP, quality 75 (about 124 KB each, estimate), plus a 256 px thumbnail. The camera original is never kept.
- **Content-addressed.** The file name is the SHA-256 of the stored bytes: `files/photos/<hash>.webp` and `files/thumbs/<hash>.webp`, in app-private storage. `node.photo_hash` holds the hash.
- Two nodes with the same photo share one file. Sync (v1.2) compares hashes, so a photo is sent once, and a damaged transfer is caught by re-hashing.
- A photo file is deleted only when no live node, no Trash row and no history row refers to its hash, after a grace period (30 days, estimate).
- Photos are capped in megabytes (default 500 MB), not by count. The storage screen shows "Homie is using N MB of 2 GB".

## Why some things changed from v0.1

**Integer ids were dropped.** Two phones that each create "row 57" cannot merge. Random UUIDs can be made offline on any phone with no coordination, and never collide. The cost is a longer key (16 bytes instead of 4 or 8). At a few thousand rows that is nothing.

**"Delete a node deletes its history" was dropped.** In v0.1 a delete was a hard delete, so history went with it. Now a delete is a tombstone and history is immutable. This gives a Trash, safe sync (a delete on one phone cannot erase the record that another phone put something there) and an honest trail: "the jacket was in the trunk until March". History rows keep a text snapshot of the location for the same reason: it survives renames and purges.

**Times** changed from UTC text to UTC epoch milliseconds, because HLC and sort order need numbers and Room maps them without help.

## Migrations

Real households will have real data from v1.0, so there is no "recreate the tables" shortcut after the first release.

- **Room 3 schema export is on.** Each schema version is exported as JSON under `data/schemas/` and committed. The JSON is the reference for what version N looked like.
- **Auto-migrations** (`@AutoMigration`) for simple changes: a new column with a default, a new table. A hand-written `Migration` for anything else (renames, recomputing `alias.key`, splitting a column).
- **Every schema change ships with a migration and a migration test** that opens a database at the old version, migrates it and checks the data. A change without both fails review.
- **Before migrating**, the app copies the database file to a safety copy and removes it after a successful start, so a failed migration cannot lose the inventory.
- Backups carry the schema version (see [Interfaces](API.md#2-backup-zip-format)). Importing a backup from an older version migrates it. Importing a newer one is refused with a plain message ("update Homie first").
- The v0.1 prototype database is not migrated.

## Planned changes

Each change arrives with a migration and an update to this file. Timing is in [ROADMAP.md](ROADMAP.md).

| Version | Change | Why |
|---|---|---|
| v1.1 | Use `node.expiry` and `node.colour`; a derived "stale" mark (not a column): items not confirmed for a set time | "ध्यान दें" list, daily notification, "still here?" prompts |
| v1.2 | `peer` table: paired phones, their certificate SHA-256, display name. A `household_id` setting (UUID) made by the phone that shows the pairing QR and adopted by the other | Mutual TLS with pinned keys. Stops phones from different homes syncing |
| v1.2 | `sync_state` table: per peer, the highest `seq` received for each device, and the last sync time | Send only what the other phone lacks. "Last synced 3 days ago" |
| v1.3 | `wear` table: one row per "wore it today" | "Not worn in six months", rule-based "aaj kya pehnu" |
| v1.4+ | Grocery lots: a `stock_lot` table (qty and expiry per pack bought) and a journal | One `expiry` per node cannot describe two packs bought on different days. `node.qty` and `node.expiry` stay for one-off things |
| v1.4+ | `attachment` table (bills, warranty cards, manuals), with purchase and warranty dates | Papers kept with the thing they belong to |
| v1.4+ | A barcode table mapping a code to a node or product | Scan to find or add. Offline only |

Not planned: a stored `location` column, accounts, any table that needs a server.
