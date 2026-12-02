# Embeddings, vector search in SQLite, keyword and Hinglish search for a local household inventory (state at 30 November 2026)

How to read these notes:

- Every finding carries a primary-source link. Licence tags, parameter counts and file sizes for models were read on 30 Nov 2026 from the Hugging Face model API (`https://huggingface.co/api/models/<id>`); the links point to the matching model pages. Package versions, upload dates, licences and wheel platforms were read from the PyPI JSON API; links point to the PyPI project pages.
- **LOCAL TEST** means I measured or ran it myself on 30 Nov 2026 on an ordinary x86-64 laptop (Intel Core i5-1135G7, 4 cores / 8 threads, 16 GB RAM, Linux, Python 3.12.3 linked to SQLite 3.45.1, NumPy 1.26.4). These have no URL. Packages were installed into a throwaway folder, not into the system Python. Timings are medians of 15 to 30 runs on synthetic random vectors; treat them as order-of-magnitude.
- **UNVERIFIED** means I could not confirm it in a primary source today.
- "Avoid (licence)" flags AGPL, GPL, non-commercial, research-only and custom licences, as the brief requires.

---

## 1. sqlite-vec: version, maturity, licence, features, Python and ARM64 install, loading, pitfalls, maintenance

### Takeaway
sqlite-vec is still pre-1.0: the latest stable release is v0.1.9 (31 Mar 2026), and a v0.1.10 alpha line (latest alpha.4, 18 May 2026) adds approximate indexes that are not in any stable release. It is dual MIT / Apache-2.0, installs with `pip install sqlite-vec` (a Linux ARM64 wheel exists) and loaded first time from `sqlite3`, SQLAlchemy 2.1 and SQLModel in a local test, but it is a one-maintainer project with bursty activity (no releases from Jan 2025 to Feb 2026, no repository pushes since 18 May 2026), so it should be pinned and treated as a rebuildable index.

### Cited Findings

Version and maturity
- Latest stable is **v0.1.9**, published 31 Mar 2026 (fixes a `DELETE` bug on `vec0` tables with long text metadata, issue #274). Latest pre-release is **v0.1.10-alpha.4**, published 18 May 2026 — [GitHub releases](https://github.com/asg017/sqlite-vec/releases)
- PyPI's current `sqlite-vec` is 0.1.9, uploaded 31 Mar 2026 — [PyPI](https://pypi.org/project/sqlite-vec/)
- The README still says: "`sqlite-vec` is a pre-v1, so expect breaking changes!" — [README](https://github.com/asg017/sqlite-vec)
- Release history: v0.1.0 on 1 Aug 2024, v0.1.3 on 26 Sep 2024, v0.1.4 and v0.1.5 on 15 Nov 2024, v0.1.6 on 20 Nov 2024, v0.1.7-alpha.2 on 10 Jan 2025, then nothing until v0.1.7-alpha.3 on 13 Feb 2026; v0.1.7 (titled "`sqlite-vec` is back") on 17 Mar 2026, v0.1.8 on 30 Mar 2026, v0.1.9 on 31 Mar 2026, v0.1.10-alpha.1 on 31 Mar 2026 — [v0.1.0](https://github.com/asg017/sqlite-vec/releases/tag/v0.1.0), [v0.1.6](https://github.com/asg017/sqlite-vec/releases/tag/v0.1.6), [v0.1.7-alpha.2](https://github.com/asg017/sqlite-vec/releases/tag/v0.1.7-alpha.2), [v0.1.7-alpha.3](https://github.com/asg017/sqlite-vec/releases/tag/v0.1.7-alpha.3), [v0.1.7](https://github.com/asg017/sqlite-vec/releases/tag/v0.1.7), [release list](https://github.com/asg017/sqlite-vec/releases)
- On 30 Nov 2026 the GitHub API reports the last push as 18 May 2026, 8,290 stars, not archived, and 252 open issues plus pull requests (the repository page shows 168 issues and 84 pull requests) — [GitHub API](https://api.github.com/repos/asg017/sqlite-vec), [repository](https://github.com/asg017/sqlite-vec)
- Sponsors listed: Mozilla (main sponsor, Builders project), Fly.io, Turso, SQLite Cloud, Shinkai. No maintainer team is named; the repository belongs to one author — [README](https://github.com/asg017/sqlite-vec)

Licence
- Dual licensed MIT and Apache-2.0 (two licence files; PyPI metadata "MIT License, Apache License, Version 2.0") — [LICENSE-MIT](https://github.com/asg017/sqlite-vec/blob/main/LICENSE-MIT), [PyPI](https://pypi.org/project/sqlite-vec/)

Features
- Pure C, no dependencies; "runs anywhere SQLite runs (Linux/MacOS/Windows, in the browser with WASM, Raspberry Pis, etc.)"; stores float, int8 and binary vectors in `vec0` virtual tables — [README](https://github.com/asg017/sqlite-vec)
- Stable releases are brute-force only. The v0.1.0 post says it "is currently focused on really fast brute-force vector search", and the v0.1.6 post calls `vec0` "brute-force only" with ANN as top priority — [v0.1.0 post, 1 Aug 2024](https://alexgarcia.xyz/blog/2024/sqlite-vec-stable-release/index.html), [v0.1.6 post, 20 Nov 2024](https://alexgarcia.xyz/blog/2024/sqlite-vec-metadata-release/index.html)
- ANN exists only in alpha: v0.1.10-alpha.1 is the "Initial alpha release of `sqlite-vec` with new ANN indexes: rescore, ivf (experimental, not enabled), and DiskANN"; alpha.2 to alpha.4 fix DiskANN data-leak, cached-statement and `ALTER TABLE RENAME` bugs — [GitHub releases](https://github.com/asg017/sqlite-vec/releases)
- Metadata filtering arrived in v0.1.6 (20 Nov 2024) with three column kinds: metadata columns (usable in the KNN `WHERE`), partition key columns (shard the index), and auxiliary columns (`+name`, stored unindexed, returned without a join) — [v0.1.6 post](https://alexgarcia.xyz/blog/2024/sqlite-vec-metadata-release/index.html)
- Limits: metadata types TEXT, INTEGER, FLOAT, BOOLEAN; at most 16 metadata columns, 4 partition keys, 16 auxiliary columns; KNN filters support `=`, `!=`, `>`, `>=`, `<`, `<=`; `LIKE`, `GLOB`, `REGEXP`, `IS NULL` and scalar functions "will result in an error or incorrect results"; text over 12 characters is "slightly inefficient" — [vec0 docs](https://alexgarcia.xyz/sqlite-vec/features/vec0.html)
- The v0.1.6 post additionally lists `IN` (INTEGER and TEXT metadata, SQLite 3.38+) and says NULL metadata values are not supported — [v0.1.6 post](https://alexgarcia.xyz/blog/2024/sqlite-vec-metadata-release/index.html); the vec0 docs page does not mention `IN` — [vec0 docs](https://alexgarcia.xyz/sqlite-vec/features/vec0.html)
- Quantisation: binary (bit) vectors use 1 bit per element (32x smaller); the author estimates a 5 to 10% quality loss for some models and roughly 10x faster queries; Matryoshka truncation is supported — [v0.1.0 post](https://alexgarcia.xyz/blog/2024/sqlite-vec-stable-release/index.html)
- v0.1.7 added "Proper `DELETE` support: Deleting vectors will now clear up space" and distance constraints in KNN queries — [GitHub releases](https://github.com/asg017/sqlite-vec/releases)

Python install and loading
- `pip install sqlite-vec`, then `db.enable_load_extension(True)`, `sqlite_vec.load(db)`, `db.enable_load_extension(False)`; `serialize_float32()` packs lists; NumPy arrays can be bound directly if cast with `.astype(np.float32)` — [Python docs for sqlite-vec](https://alexgarcia.xyz/sqlite-vec/python.html)
- "SQLite version 3.41 or higher is recommended but not required" — [Python docs for sqlite-vec](https://alexgarcia.xyz/sqlite-vec/python.html)
- Wheels published for 0.1.9: `manylinux_2_17_aarch64` (Raspberry Pi OS 64-bit class), `manylinux_2_17_x86_64`, `macosx_11_0_arm64`, `macosx_10_6_x86_64`, `win_amd64`. There is no source distribution, no musllinux (Alpine), no Windows ARM64 and no 32-bit ARM wheel — [PyPI files](https://pypi.org/project/sqlite-vec/#files)
- The sqlite-vec docs do not mention SQLAlchemy — [Python docs for sqlite-vec](https://alexgarcia.xyz/sqlite-vec/python.html)

Pitfalls
- Python itself: "The `sqlite3` module is not built with loadable extension support by default, because some platforms (notably macOS) have SQLite libraries which are compiled without this feature. To get loadable extension support, you must pass the `--enable-loadable-sqlite-extensions` option to configure." — [Python sqlite3 docs](https://docs.python.org/3/library/sqlite3.html)
- On the macOS bundled Python the failure is `AttributeError: 'sqlite3.Connection' object has no attribute 'enable_load_extension'`; the sqlite-vec docs suggest Homebrew Python, or `pysqlite3`, or a newer Python for old SQLite versions — [Python docs for sqlite-vec](https://alexgarcia.xyz/sqlite-vec/python.html)
- `pysqlite3-binary` (0.5.4.post2) ships Linux x86_64 wheels only, so it is not a workaround on a Raspberry Pi — [PyPI files](https://pypi.org/project/pysqlite3-binary/#files)
- `sqlean.py` (3.54.1.0, 26 Nov 2026, zlib licence) ships manylinux and musllinux aarch64, macOS arm64 and Windows wheels; `apsw` (3.54.1.0, 19 Oct 2026) also ships aarch64 and armv7l wheels — [sqlean.py files](https://pypi.org/project/sqlean.py/#files), [apsw](https://pypi.org/project/apsw/)

LOCAL TEST results (no URL)
- The stock Linux Python 3.12.3 had `ENABLE_LOAD_EXTENSION` and `ENABLE_FTS5` compiled in; `pip install sqlite-vec` gave 0.1.9 and `select vec_version()` returned `v0.1.9`.
- SQLAlchemy 2.1.9 and SQLModel 0.0.50: this pattern worked for both a Core connection and a SQLModel `Session` (create table, insert, KNN):
  ```python
  @event.listens_for(engine, "connect")
  def _load_vec(dbapi_conn, _rec):
      dbapi_conn.enable_load_extension(True)
      sqlite_vec.load(dbapi_conn)
      dbapi_conn.enable_load_extension(False)
  ```
- Async engine (`sqlite+aiosqlite`): works by listening on `engine.sync_engine` and calling `dbapi_conn.run_async(lambda c: c.enable_load_extension(True))`, then `c.load_extension(sqlite_vec.loadable_path())`, then disabling again (needs `greenlet`).
- Fallback for Pythons without extension loading: `create_engine("sqlite:///...", module=sqlean)` plus the same listener (using `dbapi_conn.load_extension(sqlite_vec.loadable_path())`) loaded sqlite-vec 0.1.9 into sqlean's bundled SQLite 3.54.1, which also has FTS5.
- One crash: a single process that loaded the extension into both the stdlib `sqlite3` and `sqlean` (two different SQLite libraries) printed `free(): invalid pointer` at interpreter exit. Each driver used alone exited cleanly. Root cause not investigated.
- `vec0` with `distance_metric=cosine`, a TEXT metadata column and an auxiliary column, KNN `k = 10`, file-backed database (median per query):

  | Vectors x dims | Insert all rows | KNN | KNN with `room = 'kitchen'` filter |
  |---|---|---|---|
  | 1,000 x 512 | 0.06 s | 1.7 ms | 0.6 ms |
  | 5,000 x 512 | 0.23 s | 5.9 ms | 3.7 ms |
  | 20,000 x 512 | 1.0 s | 23.0 ms | 14.1 ms |
  | 20,000 x 768 | 2.0 s | 35.2 ms | 20.3 ms |
  | 50,000 x 512 | 2.4 s | 57.1 ms | 34.6 ms |
  | 50,000 x 768 | 5.6 s | 86.6 ms | 51.2 ms |
  | 50,000 x `bit[768]` (binary quantised) | not timed | 5.7 ms | not tested |

### Inferences
- "Actively maintained" is only partly true: the project was revived in Feb to May 2026 after a 13-month gap, and has been silent for the six months since. That is acceptable for the brute-force path (small, dependency-free C that already works) but argues against depending on the alpha ANN indexes.
- At 1,000 to 20,000 items the alpha ANN work is irrelevant; brute force answers in 2 to 35 ms on a laptop.
- Because sqlite-vec is pre-1.0, keep each embedding as a float32 BLOB in an ordinary table (with model name and dimension) and treat any `vec0` table as a derived index that can be dropped and rebuilt. Pin `sqlite-vec==0.1.9`; do not go below 0.1.9 because of the `DELETE` bug fixed there.
- The extension-loading risk is real for a consumer app installed on unknown Pythons. Either ship a known-good interpreter, fall back to `sqlean.py`, or avoid the extension entirely (see section 2).

### Gaps
- No Raspberry Pi 5 timing was found or measured. The ARM64 wheel exists, but its speed on a Cortex-A76 is UNVERIFIED.
- Whether the stock Pythons on Raspberry Pi OS, Windows (python.org) and macOS (python.org) enable extension loading was not tested today. UNVERIFIED: Debian-family and Windows builds are commonly reported to enable it; the Python docs only single out macOS.
- No dated plan for a 1.0 release was found.
- `int8` quantisation and the rescore index were not tested locally.

---

## 2. Alternatives to sqlite-vec, and whether brute force is enough under 50,000 vectors

### Takeaway
Under 50,000 vectors, exact brute force is enough: on the test laptop plain NumPy answered in 13 ms (20,000 x 512) to 50 ms (50,000 x 768) and sqlite-vec in 23 to 87 ms, so ANN indexes and separate vector databases add dependencies and failure modes without any benefit. Among in-SQLite alternatives, sqlite-vss is dead, vectorlite is beta with no Linux ARM64 wheel, and sqliteai's sqlite-vector switched from Elastic License 2.0 to Apache 2.0 on 10 Sep 2026 and is the only credible like-for-like alternative.

### Cited Findings

| Option | Version and date | Licence | What it is | Status and catches | Sources |
|---|---|---|---|---|---|
| sqlite-vss | v0.1.2, 6 Aug 2023; last push 5 May 2024 | MIT | SQLite extension built on Faiss | README: "not in active development. Instead, my effort is now going towards sqlite-vec"; pre-built binaries only for Linux x86_64 and macOS x86_64 | [README](https://github.com/asg017/sqlite-vss), [PyPI](https://pypi.org/project/sqlite-vss/), [API](https://api.github.com/repos/asg017/sqlite-vss) |
| sqlite-vector (sqliteai) | 1.2.0, 1 Nov 2026 (1.0.0 on 25 May 2026) | Apache-2.0 since 10 Sep 2026; before that "Elastic License 2.0 (modified for open-source use)" | Works on ordinary tables with BLOB columns (no virtual table); `vector_init()`, `vector_quantize()`; float32, float16, bfloat16, int8, uint8, 1-bit; about 30 MB RAM by default | Company-backed; `pip install sqliteai-vector` has manylinux aarch64, x86_64, macOS and Windows wheels. Versions released before the licence commit are not Apache | [README](https://github.com/sqliteai/sqlite-vector), [licence commit](https://github.com/sqliteai/sqlite-vector/commit/2581719), [LICENSE history](https://github.com/sqliteai/sqlite-vector/commits/main/LICENSE.md), [releases](https://github.com/sqliteai/sqlite-vector/releases), [PyPI](https://pypi.org/project/sqliteai-vector/#files) |
| vectorlite | PyPI `vectorlite-py` 0.2.0, 19 Aug 2024 (repo still pushed, 29 Nov 2026) | Apache-2.0 | HNSW (hnswlib) with Google Highway SIMD as a SQLite extension | "currently in beta"; wheels only for Linux x64, Windows x64, macOS arm64 (no Linux ARM64); SIMD only on x86; HNSW changes are not transactional; unsaved index lost on close | [README](https://github.com/1yefuwang1/vectorlite), [PyPI files](https://pypi.org/project/vectorlite-py/#files) |
| libSQL native vectors | libsql 0.10.0, 13 Oct 2026; Python `libsql` 0.1.11, 2 Sep 2025 | MIT | SQLite fork with built-in vector types (`F32_BLOB(n)`), `vector_distance_cos`, DiskANN index via `libsql_vector_idx`, `vector_top_k`; no extension needed; up to 65,536 dims | Requires replacing the SQLite engine and driver. Python `libsql` has no Linux aarch64 wheel. Turso states its Rust rewrite "replaces libSQL as our intended direction" | [vector docs](https://docs.turso.tech/features/ai-and-embeddings), [libSQL README](https://github.com/tursodatabase/libsql), [Turso README](https://github.com/tursodatabase/turso), [PyPI files](https://pypi.org/project/libsql/#files) |
| Turso Database (Rust rewrite) | 0.8.4, 20 Nov 2026; `pyturso` 0.8.4 | MIT | SQLite-compatible engine; exact vector search built in | "we have not yet reached 1.0"; vector indexing and full-text search (Tantivy) are listed as experimental | [Turso README](https://github.com/tursodatabase/turso), [PyPI](https://pypi.org/project/pyturso/) |
| DuckDB `vss` | DuckDB 2.0.1, 20 Nov 2026 | MIT | HNSW index over fixed-size FLOAT arrays | Index "must be able to fit into RAM"; on-disk databases need `SET hnsw_enable_experimental_persistence = true`; "WAL recovery is not yet properly implemented for custom indexes" (risk of data loss or index corruption); deletes are only marked | [vss docs](https://duckdb.org/docs/2.0/core_extensions/vss.html), [PyPI](https://pypi.org/project/duckdb/) |
| LanceDB | 0.41.0, 29 Oct 2026 | Apache-2.0 | Embedded, in-process store on the Lance columnar format; vector, full-text and SQL search | Separate on-disk store beside SQLite; depends on pyarrow; aarch64 wheels exist | [README](https://github.com/lancedb/lancedb), [PyPI](https://pypi.org/project/lancedb/) |
| Chroma | chromadb 1.5.9, 5 May 2026 | Apache-2.0 | Embedded or client-server vector store | Heavy dependency list (onnxruntime, opentelemetry packages, uvicorn, tokenizers, pydantic-settings, and more) | [README](https://github.com/chroma-core/chroma), [PyPI](https://pypi.org/project/chromadb/) |
| Qdrant local mode | qdrant-client 1.20.0, 22 Oct 2026 | Apache-2.0 | Pure-Python in-process mode of the Qdrant client | README: "useful for development, prototyping and testing". The source sets `LARGE_DATA_THRESHOLD = 20_000` and warns "Local mode is not recommended for collections with more than 20,000 points" | [README](https://github.com/qdrant/qdrant-client), [source](https://github.com/qdrant/qdrant-client/blob/master/qdrant_client/local/local_collection.py) |
| FAISS | faiss-cpu 1.16.0, 10 Nov 2026 | MIT | Exact and ANN index library | In-memory library, no SQLite integration; wheels for manylinux aarch64 and x86_64, macOS arm64, Windows | [PyPI files](https://pypi.org/project/faiss-cpu/#files), [repository](https://github.com/facebookresearch/faiss) |
| hnswlib | 0.8.0, 3 Dec 2023 | Apache-2.0 | HNSW ANN library | PyPI has a source distribution only, so a C++ compiler is needed at install time | [PyPI files](https://pypi.org/project/hnswlib/#files), [repository](https://github.com/nmslib/hnswlib) |
| usearch | 2.26.6, 25 Oct 2026 | Apache-2.0 | Header-only C++ HNSW library with exact scans | aarch64 wheels exist; another native dependency | [README](https://github.com/unum-cloud/usearch), [PyPI](https://pypi.org/project/usearch/) |
| NumPy brute force | NumPy 2.5.5, 15 Nov 2026 | BSD-3-Clause (plus bundled permissive licences) | One matrix product over all vectors | aarch64 wheels exist | [PyPI](https://pypi.org/project/numpy/) |

Published numbers
- sqlite-vec author's benchmark on a Mac M1 mini with 8 GB RAM, sift1m (1,000,000 x 128 dims, k = 20): faiss 10 ms, sqlite-vec static 17 ms, sqlite-vec `vec0` 33 to 35 ms, DuckDB 46 ms, usearch exact 56 ms, NumPy 136 ms — [v0.1.0 post](https://alexgarcia.xyz/blog/2024/sqlite-vec-stable-release/index.html)
- Same post, GIST (500,000 x 960 dims): sqlite-vec static 41 ms, usearch exact 46 ms, faiss 50 ms, `vec0` 87 to 89 ms, DuckDB 307 ms, NumPy 581 ms — [v0.1.0 post](https://alexgarcia.xyz/blog/2024/sqlite-vec-stable-release/index.html)
- Same post, 100,000 vectors on disk: 3072 dims 214 ms, 1536 dims 105 ms, and 1024, 768, 384 and 192 dims all under 75 ms; 3072-dim bit vectors 11 ms. The author's target is under 100 ms, the limits "really show at 1 million vectors", and the practical ceiling is "probably in the 100's of thousands depending on your dimensions/quantization techniques" — [v0.1.0 post](https://alexgarcia.xyz/blog/2024/sqlite-vec-stable-release/index.html)
- sqlite-vector's README (1,000,000 x 768, cosine, k = 20, Apple M5 Pro): float32 exact 484.4 ms per query; int8 preloaded 37.6 ms at 99.5% recall@20 — [README](https://github.com/sqliteai/sqlite-vector)
- vectorlite's README (marked historical): at 20,000 vectors HNSW was roughly 8x to 100x faster than sqlite-vec, but recall ranged from about 13.8% to 85% — [README](https://github.com/1yefuwang1/vectorlite)

LOCAL TEST: exact NumPy search (cosine on unit vectors, `X @ q` plus `argpartition`, top 10)

| Vectors | 384 dims | 512 dims | 768 dims | 1024 dims | RAM for 768 dims |
|---|---|---|---|---|---|
| 1,000 | 0.5 ms | 0.7 ms | 1.0 ms | 1.4 ms | 3 MB |
| 5,000 | 2.4 ms | 3.2 ms | 4.9 ms | 6.8 ms | 15 MB |
| 20,000 | 9.6 ms | 12.8 ms | 19.9 ms | 27.0 ms | 61 MB |
| 50,000 | 23.8 ms | 32.3 ms | 49.6 ms | 67.1 ms | 154 MB |

- LOCAL TEST: reading 20,000 x 512 float32 BLOBs out of an ordinary SQLite table into one NumPy matrix took 98 ms (82 MB database file).

### Inferences
- Brute force is enough. The worst household case measured (50,000 x 768) is 50 ms in NumPy and 87 ms in sqlite-vec on a mid-range laptop; the target range of 1,000 to 20,000 items is 1 to 35 ms. A Raspberry Pi 5 is slower, but even a 3x slowdown stays near 100 ms at 20,000 x 768 (UNVERIFIED, extrapolated).
- At this scale plain NumPy over BLOBs stored in SQLite was faster than sqlite-vec in my test, needs no loadable extension, and has no pre-1.0 risk. sqlite-vec's advantages are KNN inside SQL (joins, metadata filters in one statement) and not holding the matrix in RAM.
- Every ANN option trades recall for speed that is not needed here; vectorlite's own numbers show recall as low as 13.8% at 20,000 vectors.
- A second storage engine (LanceDB, Chroma, DuckDB, Qdrant) means two stores to keep consistent and back up for a home user, for no gain at this size.
- sqlite-vector (sqliteai) is worth a second look if the team wants an in-SQLite engine with company backing and a 1.x version number, but its Apache licence is under three months old and only applies to releases after 10 Sep 2026.

### Gaps
- Chroma's first-run behaviour (default embedding model download, telemetry) was not re-checked. UNVERIFIED.
- Whether DuckDB's `INSTALL vss` needs a network download was not stated on the docs page. UNVERIFIED.
- No Raspberry Pi 5 numbers for any option.
- FAISS, hnswlib and usearch were not benchmarked locally; only the published comparison above is cited.

---

## 3. Image-text embedding models for "search my photos by words" and "find similar items"

### Takeaway
Three options pass the licence test: CLIP ViT-B/32 with OpenAI or LAION weights (MIT; about 0.35 GB ONNX vision tower; runs in ONNX Runtime through fastembed without PyTorch; English-only text), SigLIP 2 base (Apache-2.0; best English retrieval in the small class, but about 3 GB of process memory in Immich's test and only about 27% Hindi recall against about 85% English), and EmbeddingGemma 2 (Apache-2.0, released 6 Oct 2026; one 768-dim space for images and text in 100+ languages, served through Ollama's `/api/embed`), which is the most convenient and the least proven. Apple MobileCLIP, MobileCLIP2 and DFN are research-only; MetaCLIP 1 and 2, Jina CLIP v2 and NLLB-CLIP are non-commercial; and no permissively licensed model does Hindi text-to-image well, so Hindi must be handled through captions and text search.

### Cited Findings

Licences of the code
- OpenCLIP code: MIT-style permission notice in `LICENSE`; PyPI metadata says MIT; `open-clip-torch` 4.2.2 (10 Nov 2026) requires `torch>=2.6`, torchvision and timm — [LICENSE](https://github.com/mlfoundations/open_clip/blob/main/LICENSE), [PyPI](https://pypi.org/project/open-clip-torch/)
- fastembed 0.9.1 (24 Oct 2026): Apache-2.0; depends on onnxruntime, tokenizers, numpy, huggingface-hub, requests, loguru, tqdm (no PyTorch) — [PyPI](https://pypi.org/project/fastembed/)
- onnxruntime 1.32.0 (13 Nov 2026): MIT; wheels for manylinux aarch64 and x86_64, macOS arm64, Windows x64 and ARM64 — [PyPI files](https://pypi.org/project/onnxruntime/#files)

Comparison table. "Immich" columns are from Immich's model table: peak process memory, mean execution time on a Ryzen 7800X3D without acceleration at f32 (the page does not say whether this is the text or image tower), and recall = mean of recall@1, @5, @10 for text-to-image retrieval on Crossmodal-3600. "COCO R@1" is OpenCLIP's text-to-image MSCOCO recall@1.

| Model and weights | Weights licence | Dim | Params and size | Quality | Hindi text-to-image | ONNX without PyTorch | Sources |
|---|---|---|---|---|---|---|---|
| CLIP ViT-B/32, OpenAI | MIT | 512 | ONNX vision 0.34 GB + text 0.25 GB | COCO R@1 0.304; Immich English recall 69.9, 1004 MiB, 2.26 ms | recall@1 0.000 | Yes: fastembed `Qdrant/clip-ViT-B-32-vision` and `-text`; also `Xenova/clip-vit-base-patch32` | [fastembed models](https://qdrant.github.io/fastembed/examples/Supported_Models/), [OpenCLIP retrieval CSV](https://github.com/mlfoundations/open_clip/blob/main/docs/openclip_retrieval_results.csv), [Immich](https://docs.immich.app/features/searching/), [multilingual CSV](https://github.com/mlfoundations/open_clip/blob/main/docs/openclip_multilingual_retrieval_results.csv) |
| CLIP ViT-B/32, LAION-2B (`laion2b_s34b_b79k`) | MIT | 512 (UNVERIFIED today) | 151 M params, 605 MB | COCO R@1 0.393; ImageNet 66.6%; Immich English 77.62, 1001 MiB, 2.29 ms | recall@1 0.000 | Yes: Immich export (visual 352 MB, textual 254 MB) | [model card](https://huggingface.co/laion/CLIP-ViT-B-32-laion2B-s34B-b79K), [OpenCLIP results CSV](https://github.com/mlfoundations/open_clip/blob/main/docs/openclip_results.csv), [Immich export](https://huggingface.co/immich-app/ViT-B-32__laion2b-s34b-b79k) |
| CLIP ViT-L/14 and ViT-H/14, LAION-2B | MIT | UNVERIFIED today | 428 M params (1.7 GB) and 986 M params (3.9 GB) | ViT-L/14 COCO R@1 0.465 | Not extracted today (English text tower) | Not checked | [ViT-L/14](https://huggingface.co/laion/CLIP-ViT-L-14-laion2B-s32B-b82K), [ViT-H/14](https://huggingface.co/laion/CLIP-ViT-H-14-laion2B-s32B-b79K) |
| XLM-R base + ViT-B/32, LAION-5B | MIT | UNVERIFIED today | 366 M params, 1.47 GB | COCO R@1 0.378; Immich English 76.91, 3030 MiB, 3.2 ms | recall@1 0.168, @10 0.445; Immich Hindi 32.06 | Immich lists an export | [model card](https://huggingface.co/laion/CLIP-ViT-B-32-xlm-roberta-base-laion5B-s13B-b90k), [multilingual CSV](https://github.com/mlfoundations/open_clip/blob/main/docs/openclip_multilingual_retrieval_results.csv), [Immich](https://docs.immich.app/features/searching/) |
| XLM-R large + ViT-H/14 (frozen), LAION-5B | MIT | UNVERIFIED today | 1,193 M params, 4.8 GB | COCO R@1 0.492; Immich English 82.43, 4014 MiB, 39.14 ms | recall@1 0.215, @10 0.523; Immich Hindi 38.54 | Immich lists an export | [model card](https://huggingface.co/laion/CLIP-ViT-H-14-frozen-xlm-roberta-large-laion5B-s13B-b90k), [Immich](https://docs.immich.app/features/searching/) |
| DFN2B ViT-B/16, DFN5B ViT-H/14-378 (Apple) | **Avoid (licence)**: Apple Machine Learning Research Model licence, "exclusively for Research Purposes" | UNVERIFIED today | 599 MB and 3.9 GB | COCO R@1 0.434 and 0.556 | Not listed | Not checked | [LICENSE](https://huggingface.co/apple/DFN2B-CLIP-ViT-B-16/blob/main/LICENSE), [retrieval CSV](https://github.com/mlfoundations/open_clip/blob/main/docs/openclip_retrieval_results.csv) |
| MetaCLIP and MetaCLIP 2 (Meta) | **Avoid (licence)**: CC-BY-NC-4.0 | UNVERIFIED today | MetaCLIP 2 mT5 B/32: 254 M params, 1.0 GB | MetaCLIP B/32 400M COCO R@1 0.359 | Not checked | Not checked | [repo LICENSE](https://github.com/facebookresearch/MetaCLIP/blob/main/LICENSE), [metaclip-b32-400m](https://huggingface.co/facebook/metaclip-b32-400m), [metaclip-2-mt5-worldwide-b32](https://huggingface.co/facebook/metaclip-2-mt5-worldwide-b32) |
| EVA02-B/16 (`merged2b_s8b_b131k`) | MIT | UNVERIFIED today | 149.7 M params, 299 MB | COCO R@1 0.422; ImageNet 74.7% | recall@1 0.000 | No export found (UNVERIFIED) | [model card](https://huggingface.co/timm/eva02_base_patch16_clip_224.merged2b_s8b_b131k), [results CSV](https://github.com/mlfoundations/open_clip/blob/main/docs/openclip_results.csv) |
| SigLIP base (v1) | Apache-2.0 | UNVERIFIED today | 203 M params, 813 MB | COCO R@1 0.478; Immich English 81.9, 1081 MiB, 5.77 ms | recall@1 0.000 | Not checked | [model card](https://huggingface.co/google/siglip-base-patch16-224), [retrieval CSV](https://github.com/mlfoundations/open_clip/blob/main/docs/openclip_retrieval_results.csv) |
| SigLIP base i18n 256 (v1 multilingual) | Apache-2.0 | UNVERIFIED today | 371 M params, 1.48 GB | COCO R@1 0.449; Immich English 79.78, 3029 MiB, 6.87 ms | recall@1 0.173, @10 0.435; Immich Hindi 31.85 | Immich lists an export | [model card](https://huggingface.co/google/siglip-base-patch16-256-multilingual), [multilingual CSV](https://github.com/mlfoundations/open_clip/blob/main/docs/openclip_multilingual_retrieval_results.csv) |
| SigLIP 2 base patch16-224 | Apache-2.0 | UNVERIFIED today | 375 M params, 1.5 GB; ONNX vision 372 MB + text 1,129 MB; int8 whole model 378 MB | Immich English 84.86, 3038 MiB, 5.81 ms | Immich Hindi 27.87 | Yes: `onnx-community/siglip2-base-patch16-224-ONNX`, Immich export | [model card](https://huggingface.co/google/siglip2-base-patch16-224), [ONNX export](https://huggingface.co/onnx-community/siglip2-base-patch16-224-ONNX), [Immich export](https://huggingface.co/immich-app/ViT-B-16-SigLIP2__webli), [Immich](https://docs.immich.app/features/searching/) |
| SigLIP 2 base patch32-256, large 16-256, SO400M-14 | Apache-2.0 | UNVERIFIED today | B/32: 377 M params | Immich English 82.28 / 85.03 / 85.53; 3061 / 2830 / 3622 MiB; 3.31 / 23.77 / 27.63 ms | Immich Hindi 27.08 / 34.91 / 33.56 | Immich exports | [model card](https://huggingface.co/google/siglip2-base-patch32-256), [Immich](https://docs.immich.app/features/searching/) |
| MobileCLIP and MobileCLIP2 (Apple) | **Avoid (licence)**: code MIT, but models under "Apple ML Research Model TOU" (`LICENSE_MODELS`, research purposes only); HF tag `apple-amlr` | UNVERIFIED today | MobileCLIP2 S0 11.4+63.4 M, S2 35.7+63.4 M, B 86.3+63.4 M params | ImageNet 71.5 / 77.2 / 79.4%; latency 1.5+3.3, 3.6+3.3, 10.4+3.3 ms (image + text; device not named on the README) | Not stated | Not checked | [README](https://github.com/apple/ml-mobileclip), [LICENSE_MODELS](https://github.com/apple/ml-mobileclip/blob/main/LICENSE_MODELS), [MobileCLIP2-S2](https://huggingface.co/apple/MobileCLIP2-S2) |
| TinyCLIP (Microsoft) | MIT | UNVERIFIED today | ViT-40M/32 + Text-19M: 84 M params, 337 MB; ViT-8M/16 + Text-3M: 23 M params, 94 MB | Not captured today | English only (UNVERIFIED) | Not checked | [40M card](https://huggingface.co/wkcn/TinyCLIP-ViT-40M-32-Text-19M-LAION400M), [8M card](https://huggingface.co/wkcn/TinyCLIP-ViT-8M-16-Text-3M-YFCC15M) |
| Jina CLIP v2 | **Avoid (licence)**: CC-BY-NC-4.0; commercial use only through Jina's API, cloud marketplaces or by contacting Jina | 1024, Matryoshka down to 64 | 0.9 B params; int8 ONNX 874 MB | Card claims +3% over v1; no table in text | 89 languages, Hindi included | Yes | [model card](https://huggingface.co/jinaai/jina-clip-v2) |
| Jina CLIP v1 | Apache-2.0 | UNVERIFIED today | 223 M params; ONNX text 548 MB, vision 344 MB | ImageNet zero-shot 59.1 (per Nomic's table) | English only | Yes | [model card](https://huggingface.co/jinaai/jina-clip-v1), [Nomic vision card](https://huggingface.co/nomic-ai/nomic-embed-vision-v1.5) |
| Nomic Embed Vision v1.5 | Apache-2.0 | 768 (shares the space of nomic-embed-text-v1.5) | 92.9 M params; 372 MB; int8 ONNX 97 MB | ImageNet zero-shot 71.0; Datacomp average 56.8 | English only | Yes (ONNX files in repo) | [model card](https://huggingface.co/nomic-ai/nomic-embed-vision-v1.5), [fastembed models](https://qdrant.github.io/fastembed/examples/Supported_Models/) |
| Meta Perception Encoder, PE-Core B/16-224 | Apache-2.0 | 1024 | vision 0.09 B + text 0.31 B params; 1.79 GB checkpoint (S/16-384: 349 MB) | ImageNet 78.4%; COCO text-to-image 50.9 | Not stated | No ONNX in repo; loads through the `perception_models` PyTorch code | [model card](https://huggingface.co/facebook/PE-Core-B16-224), [S16 card](https://huggingface.co/facebook/PE-Core-S16-384) |
| `clip-ViT-B-32-multilingual-v1` (text tower only; pairs with OpenAI CLIP ViT-B/32 images) | Apache-2.0 | 512 | 135 M params; ONNX 539 MB, int8 135 MB | No benchmark on the card | Hindi (`hi`) is in the training-language list, with Gujarati, Marathi, Urdu | Yes (ONNX files in repo) | [model card](https://huggingface.co/sentence-transformers/clip-ViT-B-32-multilingual-v1) |
| M-CLIP XLM-R Large + ViT-B/32 | No licence on the model card; code repository is MIT | UNVERIFIED today | 2.24 GB | Not captured | 48 languages including Hindi | Not checked | [model card](https://huggingface.co/M-CLIP/XLM-Roberta-Large-Vit-B-32), [repo LICENSE](https://github.com/FreddeFrallan/Multilingual-CLIP/blob/main/LICENSE) |
| NLLB-CLIP base and large (SigLIP) | **Avoid (licence)**: CC-BY-NC-4.0 | UNVERIFIED today | base 507 M params, 2.0 GB | Immich English 80.16 (base) | Best found: recall@1 0.326 (base v1) to 0.420 (large mrl); Immich Hindi 58.54 to 62.02 | Immich exports | [model card](https://huggingface.co/visheratin/nllb-clip-base-siglip), [multilingual CSV](https://github.com/mlfoundations/open_clip/blob/main/docs/openclip_multilingual_retrieval_results.csv), [Immich](https://docs.immich.app/features/searching/) |
| EmbeddingGemma 2 (Google) | Apache-2.0 | 768, Matryoshka 512 / 256 / 128 | 740 M total: text 270 M, vision 170 M, audio 300 M; Ollama text+image tag `440m` is 671 to 714 MB | MIEB lite 65.67; MMEB v2 Image 57.28; no Flickr, COCO or Crossmodal-3600 figures published | "100+ languages" for text; no Hindi image-retrieval figure | Community ONNX export exists (int8 text 314 MB, vision q4 109 MB) | [Google blog, 6 Oct 2026](https://blog.google/innovation-and-ai/technology/developers-tools/embeddinggemma-2/), [model card](https://huggingface.co/google/embeddinggemma-2), [Ollama library](https://ollama.com/library/embeddinggemma-2), [ONNX export](https://huggingface.co/onnx-community/embeddinggemma-2-ONNX) |

More on SigLIP 2
- The paper describes "multilingual vision-language encoders", released in ViT-B (86 M), L (303 M), So400m (400 M) and g (1 B) sizes, trained on a more diverse data mixture with de-biasing; submitted 20 Feb 2025 — [arXiv 2502.14786](https://arxiv.org/abs/2502.14786)
- Immich's guidance: `nllb` models expect the query in the user's configured language; `xlm` and `siglip2` models "understand queries in any language" and suit mixed-language search — [Immich](https://docs.immich.app/features/searching/)

More on EmbeddingGemma 2 and Ollama
- Google's post (6 Oct 2026) says it is "released under a commercially permissive Apache 2.0 license", is built on Gemma 4, has an 8K-token context, and needs "as little as ~191MB active RAM for text-only weights and ~567MB for the full multimodal model" on a Pixel 11 Pro with quantisation; day-one runtimes named include Ollama, llama.cpp, LM Studio, sentence-transformers, transformers.js, MLX and LiteRT — [Google blog](https://blog.google/innovation-and-ai/technology/developers-tools/embeddinggemma-2/)
- Model card: images cost 280 tokens each by default (budget 70 to 1,120); images are passed without a prefix, text queries use `task: search result | query: ...`; truncation is near-lossless to 256 dims and "128d is best suited to text-only workloads"; float16 must not be used — [model card](https://huggingface.co/google/embeddinggemma-2)
- Ollama's library lists `embeddinggemma-2` tags `270m` (text, 304 to 378 MB), `440m` (text + image, 671 to 714 MB), `570m` and `740m` (1.3 GB) — [Ollama library](https://ollama.com/library/embeddinggemma-2)
- Ollama's API reference in the repository says of `/api/embed` `input`: "To embed media (images or audio) alongside text on models that accept multimodal embeddings, each entry may instead be an object with any of `text` (string), `image` (base64-encoded bytes), `audio` (base64-encoded bytes)", with an example `"input": {"text": "a cat sitting on a windowsill", "image": "iVBORw0KGgo..."}`; video is not accepted — [docs/api.md](https://github.com/ollama/ollama/blob/main/docs/api.md)
- Conflict: the hosted API page still describes `input` as "Text or array of texts" with no image field — [docs.ollama.com](https://docs.ollama.com/api/embed)
- Ollama's embedding catalogue contains no CLIP or SigLIP model; `embeddinggemma-2` is the only one tagged for vision — [Ollama embedding models](https://ollama.com/search?c=embedding)
- Ollama's latest release is v0.40.20 (28 Nov 2026), MIT licence — [Ollama releases](https://github.com/ollama/ollama/releases), [API](https://api.github.com/repos/ollama/ollama)

CPU latency evidence
- Raspberry Pi 5 (4 cores, 8 GB), OpenAI CLIP ViT-B/32 with INT8 vision encoder and FP32 text encoder on ExecuTorch + XNNPACK: p50 95.5 ms against a 298.2 ms baseline; peak memory 200.9 MB against 484.2 MB; model file 327.4 MB; MIT. Arm labels it a reference implementation, not a supported product — [Arm AI portal](https://developer.arm.com/ai/models/hugging-face/Arm/clip-vit-base-patch32-int8-xnnpack-executorch/clip-vit-b32-int8-pte)
- Immich's execution times (table above) were measured "without acceleration on a 7800x3D processor running bare metal Linux" at f32 — [Immich](https://docs.immich.app/features/searching/)

### Inferences
- English-only CLIP text towers are useless for Devanagari queries (recall@1 of 0.000 to 0.001 across every English-only model in OpenCLIP's table). Even the best permissive multilingual options only reach roughly a third of their English recall in Hindi. Hinglish is not measured anywhere. So text-to-photo search in Hindi cannot be the primary path.
- The reliable route to "search my photos by words" in Hindi and Hinglish is to have the vision LLM (already present through Ollama) write a caption, name and tags at capture time in English, Devanagari and romanised Hindi, and to search that text. Image embeddings are then needed mainly for "find similar items" (image-to-image), which works with any CLIP-class vision tower and needs no text tower at all.
- EmbeddingGemma 2 is attractive because it removes a whole runtime: Ollama is already installed, one call embeds text or images, both land in one 768-dim space, and the licence is Apache-2.0. It is eight weeks old, has no published per-language image-retrieval numbers and no CPU latency figures, so it needs a short bake-off before it becomes the default.
- The proven conservative choice is CLIP ViT-B/32 as ONNX through fastembed: MIT weights, about 0.6 GB for both towers, about 1 GB of process memory in Immich's test, and no PyTorch.
- SigLIP 2 base is the quality pick for English, but about 3 GB of process memory is hard to justify on an 8 GB machine that also runs a vision LLM.

### Gaps
- No CPU latency per image was found for most models on laptop-class or Pi-class hardware. Immich's column does not say which tower it times. I did not download models to measure this.
- Embedding dimensions marked UNVERIFIED were not stated on the pages fetched today.
- EmbeddingGemma 2: image-retrieval quality in Hindi, CPU speed on a laptop or Pi 5, and the minimum Ollama version for image inputs are all unknown. The Ollama release that added image embedding was not identified.
- TinyCLIP accuracy figures and ONNX availability were not captured.
- Whether PE-Core's text tower handles non-English text is not stated on its card.

---

## 4. Local text embedding models (Ollama, sentence-transformers, ONNX, fastembed, static models)

### Takeaway
For Hindi-capable text embeddings with clean licences the candidates are Qwen3-Embedding-0.6B (Apache-2.0, 639 MB in Ollama, highest multilingual MTEB score of the small models at 64.3), bge-m3 (MIT, 1.2 GB, the best published Hindi retrieval evidence among sub-1B models: 46.2 nDCG@10 on Hindi-BEIR), EmbeddingGemma 2 text-only (Apache-2.0, 270 M params, 61.4) and, for small machines, multilingual-e5-small (MIT, 118 M, 384 dims) or granite-embedding-97m-multilingual-r2 (Apache-2.0, 97 M, 384 dims). nomic-embed-text v1.5, all-MiniLM-L6-v2 and granite v1 do not cover Hindi; EmbeddingGemma v1 is under Google's custom Gemma terms; Jina v3, v4 and v5 are non-commercial or research-only. No benchmark of any of these on romanised Hindi (Hinglish) was found.

### Cited Findings

Runtimes
- Ollama `POST /api/embed` takes a string or a list of strings, returns L2-normalised vectors, and supports `truncate`, `dimensions` and `keep_alive` (default 5 minutes) — [embeddings guide](https://docs.ollama.com/capabilities/embeddings), [docs/api.md](https://github.com/ollama/ollama/blob/main/docs/api.md)
- sentence-transformers 6.3.0 (11 Nov 2026): Apache-2.0; requires `torch>=2.2` and `transformers>=5` — [PyPI](https://pypi.org/project/sentence-transformers/)
- fastembed's published model list has 25 dense text models. Multilingual ones listed: `paraphrase-multilingual-MiniLM-L12-v2` (384 dims, 0.22 GB), `paraphrase-multilingual-mpnet-base-v2` (768, 1.0 GB), `intfloat/multilingual-e5-large` (1024, 2.24 GB). multilingual-e5-small, bge-m3 and EmbeddingGemma are not on that page — [fastembed models](https://qdrant.github.io/fastembed/examples/Supported_Models/)
- model2vec 0.11.0 (27 Nov 2026): MIT; depends on numpy, tokenizers, safetensors, huggingface-hub (no PyTorch) — [PyPI](https://pypi.org/project/model2vec/)

Comparison table. MTEB figures come from different model cards and may use different versions of the multilingual benchmark, so compare across rows loosely.

| Model | Licence (weights) | Params; dims | Size and how to run locally | Multilingual quality | Hindi | Sources |
|---|---|---|---|---|---|---|
| Qwen3-Embedding-0.6B | Apache-2.0 | 0.6 B; up to 1024, user-selectable 32 to 1024 | Ollama `qwen3-embedding:0.6b`, 639 MB; 32K context | MTEB multilingual mean 64.33, retrieval 64.64 | "100+ languages"; no Hindi-specific figure | [model card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B), [Ollama](https://ollama.com/library/qwen3-embedding) |
| bge-m3 | MIT | about 567 M; 1024 | Ollama `bge-m3`, 1.2 GB; ONNX in repo (2.27 GB); 8,192 tokens | MTEB multilingual mean 59.56, retrieval 54.60 (as listed on the Qwen3 card); MIRACL 69.20 (as listed on the Nomic v2 card) | Hindi-BEIR average nDCG@10 46.18 | [model card](https://huggingface.co/BAAI/bge-m3), [Ollama](https://ollama.com/library/bge-m3), [Hindi-BEIR paper](https://arxiv.org/html/2409.05401v3) |
| EmbeddingGemma 2 (text-only use) | Apache-2.0 | 270 M text; 768, Matryoshka to 128 | Ollama `embeddinggemma-2:270m`, 304 to 378 MB; 8K context | MTEB multilingual v2 61.36 | "100+ languages"; card warns performance varies by language | [model card](https://huggingface.co/google/embeddinggemma-2), [Ollama](https://ollama.com/library/embeddinggemma-2) |
| EmbeddingGemma (v1, 300m) | **Flag (custom licence)**: Gemma terms; Hugging Face repo is gated (log in and accept) | 308 M; 768, Matryoshka to 128 | Ollama `embeddinggemma`; 2K context; "less than 200MB of RAM with quantization"; "<15ms ... (256 input tokens) on EdgeTPU" | MTEB multilingual v2 61.15 (60.62 at Q4_0) | "100+ languages" | [model card](https://huggingface.co/google/embeddinggemma-300m), [Google blog, 4 Sep 2025](https://developers.googleblog.com/en/introducing-embeddinggemma/) |
| nomic-embed-text-v2-moe | Apache-2.0 | 475 M total, 305 M active; 768, Matryoshka to 256 | Ollama `nomic-embed-text-v2-moe`; 512 tokens; needs `search_query:` / `search_document:` prefixes | BEIR 52.86; MIRACL 65.80 | About 100 languages, Hindi in the language list | [model card](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe), [Ollama list](https://ollama.com/search?c=embedding) |
| nomic-embed-text v1.5 | Apache-2.0 | 137 M; 768 | Ollama `nomic-embed-text`; ONNX int8 137 MB; in fastembed | English benchmarked | **English only** | [model card](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5), [fastembed models](https://qdrant.github.io/fastembed/examples/Supported_Models/) |
| snowflake-arctic-embed v2 | Apache-2.0 | m-v2.0: 305 M (113 M non-embedding), 768; l-v2.0: 568 M | Ollama `snowflake-arctic-embed2` (568m); ONNX int8 311 MB (m) | m-v2.0: BEIR 55.4, MIRACL (4 languages) 55.2 | 74 languages, Hindi in the list | [m-v2.0 card](https://huggingface.co/Snowflake/snowflake-arctic-embed-m-v2.0), [l-v2.0 card](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) |
| granite-embedding multilingual R2 (IBM) | Apache-2.0 | 97 M, 384 dims; 311 M, 768 dims | Released 29 Apr 2026; ONNX in repo (97m: 390 MB, int8 98 MB); GGUF-compatible | 97m: 60.3 on Multilingual MTEB Retrieval (18 tasks), claimed best under 100 M params | "enhanced support for 52 languages", Hindi in the list | [97m card](https://huggingface.co/ibm-granite/granite-embedding-97m-multilingual-r2), [311m card](https://huggingface.co/ibm-granite/granite-embedding-311m-multilingual-r2) |
| granite-embedding v1 (107m, 278m multilingual) | Apache-2.0 | 107 M and 278 M | Ollama `granite-embedding` tags `30m` (English) and `278m` | Not captured | 12 languages in metadata; **Hindi not among them** | [278m card](https://huggingface.co/ibm-granite/granite-embedding-278m-multilingual), [Ollama list](https://ollama.com/search?c=embedding) |
| multilingual-e5-small / base / large | MIT | 118 M, 384 dims (12 layers) / 278 M / 560 M | ONNX in repo: small 470 MB, int8 118 MB; needs `query: ` / `passage: ` prefixes | MIRACL: base 62.30, large 66.50 (as listed on the Nomic v2 card) | 100 languages; Hindi-BEIR: base 40.57, large 44.37 | [e5-small card](https://huggingface.co/intfloat/multilingual-e5-small), [e5-base](https://huggingface.co/intfloat/multilingual-e5-base), [Hindi-BEIR paper](https://arxiv.org/html/2409.05401v3) |
| paraphrase-multilingual-MiniLM-L12-v2 | Apache-2.0 | 118 M; 384 | In fastembed (0.22 GB); ONNX int8 118 MB | Not captured | 50 languages, Hindi in the list | [model card](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2), [fastembed models](https://qdrant.github.io/fastembed/examples/Supported_Models/) |
| all-MiniLM-L6-v2 | Apache-2.0 | 22.7 M; 384 | Ollama `all-minilm`; ONNX int8 23 MB | English benchmarked | **English only** | [model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) |
| gte-multilingual-base | Apache-2.0 | 305 M | 611 MB | MIRACL 63.40 (as listed on the Nomic v2 card) | 75 languages, Hindi in the list | [model card](https://huggingface.co/Alibaba-NLP/gte-multilingual-base) |
| jina-embeddings-v3 | **Avoid (licence)**: CC-BY-NC-4.0 | 572 M | ONNX in repo | Not captured | 94 languages | [model card](https://huggingface.co/jinaai/jina-embeddings-v3) |
| jina-embeddings-v4 | **Avoid (licence)**: card states "The correct license is the Qwen Research License" | 3.75 B; 2048 | Too large for the target hardware | Not captured | Multilingual | [model card](https://huggingface.co/jinaai/jina-embeddings-v4) |
| jina-embeddings-v5-text small / nano (Jan 2026) | **Avoid (licence)**: CC-BY-NC-4.0 | 596 M / 212 M | Not checked | Not captured | Not captured | [small](https://huggingface.co/jinaai/jina-embeddings-v5-text-small), [nano](https://huggingface.co/jinaai/jina-embeddings-v5-text-nano) |
| potion-multilingual-128M (model2vec, static) | MIT | 128 M; 256 | 512 MB; NumPy-only inference; distilled from bge-m3 | MTEB multilingual mean 47.31, retrieval 37.86 | 101 languages, Hindi in the list | [model card](https://huggingface.co/minishlab/potion-multilingual-128M) |
| static-similarity-mrl-multilingual-v1 (static) | Apache-2.0 | 1024, Matryoshka | 434 MB; int8 ONNX 108 MB; "100x to 400x faster" on CPU than multilingual-e5-small | Mean 47.24, retrieval 41.21 (as listed on the potion card); authors say it "is not intended for retrieval use cases" | 50 languages, Hindi in the list | [model card](https://huggingface.co/sentence-transformers/static-similarity-mrl-multilingual-v1), [potion card](https://huggingface.co/minishlab/potion-multilingual-128M) |
| LaBSE | Apache-2.0 | 471 M | 1.9 GB | Mean 52.07, retrieval 33.17 (as listed on the potion card) | Hindi-BEIR 19.66 | [model card](https://huggingface.co/sentence-transformers/LaBSE), [Hindi-BEIR paper](https://arxiv.org/html/2409.05401v3) |
| Vyakyarth (Krutrim) | **Flag (custom licence)**: "krutrim-community-license-agreement-version-1.0" | 278 M | 1.1 GB | Not captured | Indic-focused | [model card](https://huggingface.co/krutrim-ai-labs/Vyakyarth) |
| l3cube indic-sentence-similarity-sbert | CC-BY-4.0 (attribution required) | Not captured | 950 MB | Not captured | 12 Indic languages incl. Hindi | [model card](https://huggingface.co/l3cube-pune/indic-sentence-similarity-sbert) |

Hindi and Hinglish evidence
- Hindi-BEIR (15 datasets, average nDCG@10): NLLB-E5 (3.3 B params) 48.57, BGE-M3 46.18, mE5-large 44.37, mE5-base 40.57, BM25 35.65, LaBSE 19.66. The paper evaluates neither code-mixed nor romanised queries — [Hindi-BEIR paper (IBM Research, v3 of 21 Jun 2025)](https://arxiv.org/html/2409.05401v3)
- "One Meaning, Many Romanizations" (MRL workshop, Oct 2026) builds a 4,000-set benchmark for Bengali, Hindi, Tamil and Telugu with native-script, human-romanised and human-attested views, tests twelve models, and argues that "Existing evaluations typically use one canonical transliteration and may therefore overestimate robustness" — [ACL Anthology](https://aclanthology.org/2026.mrl-1.29/)
- Ollama's embedding catalogue on 30 Nov 2026: embeddinggemma-2, nomic-embed-text-v2-moe, nomic-embed-text, qwen3-embedding (0.6b, 4b, 8b), mxbai-embed-large, bge-m3, embeddinggemma, all-minilm, snowflake-arctic-embed, paraphrase-multilingual (278m), snowflake-arctic-embed2, granite-embedding, bge-large, and one third-party model — [Ollama embedding models](https://ollama.com/search?c=embedding)

### Inferences
- Item records are short (name, tags, location, a caption), so embedding cost per item is small for every model here; throughput matters only during bulk re-indexing.
- The strongest direct Hindi evidence is for bge-m3. Qwen3-Embedding-0.6B scores higher on the broad multilingual benchmark and is half the download, but has no Hindi-specific figure. Both are safe licence-wise.
- If EmbeddingGemma 2 is adopted for images, using its text side too means one model, one vector space and one index for text and photos.
- Published scores say nothing about Hinglish. The romanisation paper suggests robustness is weaker than single-spelling tests imply. Do not rely on embeddings to connect "chawal" with "चावल"; handle that lexically (section 6) and measure any embedding benefit on an in-house query set.
- Models that need prefixes or instructions (e5, Nomic, EmbeddingGemma, Qwen3) silently lose quality if the prefix is omitted, so the prefix belongs in one helper function.
- Vectors from different models are incompatible. Store the model name and dimension with each vector so a model change is a background re-embed.

### Gaps
- No per-language (Hindi) scores were found today for Qwen3-Embedding-0.6B, EmbeddingGemma 1 or 2, Nomic v2, Arctic v2 or Granite R2.
- A search snippet claimed BGE-M3 performs poorly on romanised queries, citing an unnamed study; I did not open that study. UNVERIFIED.
- No CPU throughput numbers (sentences per second on a laptop or Pi 5) were found for the transformer models; the only speed claims are Google's EdgeTPU figure and the static-model "100x to 400x" claim.
- Whether Granite R2 multilingual is in Ollama's official library is UNVERIFIED (not in the catalogue page fetched).
- Ollama's `paraphrase-multilingual:278m` is presumably the mpnet-base variant. UNVERIFIED.
- Whether `ollama pull embeddinggemma` needs any account (the Hugging Face repo is gated) is UNVERIFIED.

---

## 5. SQLite FTS5: availability, tokenizers, Devanagari, BM25, hybrid patterns

### Takeaway
FTS5 is part of the SQLite amalgamation and was present in the tested Python build, but the default `unicode61` tokenizer breaks Devanagari words at vowel signs, so a search for दाल also returned दिल and दूल्हा in a local test. Declaring `tokenize="unicode61 remove_diacritics 2 categories 'L* N* Co Mn Mc'"` fixes this, a second trigram-tokenized table gives substring matching in both scripts, BM25 ranking is built in, and the standard hybrid pattern is reciprocal rank fusion (constant 60) of the FTS5 and vector result lists.

### Cited Findings

Availability
- FTS5 is included in the SQLite amalgamation since 3.9.0; other builds enable it with `SQLITE_ENABLE_FTS5` or `--enable-fts5`; it can also be built as a loadable extension — [FTS5 docs](https://sqlite.org/fts5.html)
- Python's `sqlite3` documentation does not mention or guarantee FTS5; the module "requires the third-party SQLite library", so availability depends on the linked library — [Python sqlite3 docs](https://docs.python.org/3/library/sqlite3.html)
- LOCAL TEST: the stock Linux Python 3.12.3 (SQLite 3.45.1) reported `ENABLE_FTS5`; `sqlean.py` 3.54.1 also has FTS5.

Tokenizers
- `unicode61` (default): token characters are Unicode categories starting with "L" or "N" plus "Co"; everything else separates tokens. Options: `categories` (default `"L* N* Co"`), `tokenchars`, `separators`, `remove_diacritics` (default 1; 2 handles all Latin diacritics; 0 off) — [FTS5 docs](https://sqlite.org/fts5.html)
- `porter` wraps another tokenizer and stems; "The porter stemmer algorithm is designed for use with English language terms only" — [FTS5 docs](https://sqlite.org/fts5.html)
- `trigram` indexes every 3-character sequence for substring matching; `case_sensitive` defaults to 0; `remove_diacritics` defaults to 0; "Substrings consisting of fewer than 3 unicode characters do not match any rows when used with a full-text query"; `LIKE` and `GLOB` can use the index — [FTS5 docs](https://sqlite.org/fts5.html)
- Prefix queries (`abc*`) work by default and are sped up by the `prefix` option; external-content tables (`content=`) index text held in another table; contentless tables store only the index — [FTS5 docs](https://sqlite.org/fts5.html)

Ranking
- `bm25()` returns lower (more negative) values for better matches, with k1 = 1.2 and b = 0.75 fixed; optional arguments weight columns; the `rank` column defaults to `bm25()` — [FTS5 docs](https://sqlite.org/fts5.html)

Devanagari behaviour: LOCAL TEST (no URL)
- Devanagari vowel signs and the virama are Unicode categories Mc and Mn (for example U+093E "ा" is Mc, U+0941 "ु" and U+094D "्" are Mn), which the default tokenizer treats as separators.
- With the default tokenizer, "चावल रसोई की अलमारी में है" was indexed as fragments such as `च`, `वल`, `रस`, `ई`, `क`, `अलम`. Whole-word queries still match (as a phrase of fragments), but precision is lost: a query for `दाल` matched `दाल`, `दिल` and `दूल्हा`, and the single consonant `च` matched चावल.
- With `tokenize="unicode61 categories 'L* N* Co Mn Mc'"` the vocabulary held whole words (`चावल`, `अलमारी`, `जैकेट`, `काग़ज़`) and `दाल` matched only `दाल`. Prefix search `चाव*` worked.
- `tokenize="unicode61 remove_diacritics 2 categories 'L* N* Co Mn Mc'"` with `prefix='2 3'`, an external-content table and triggers worked; `cafe` matched `café`.
- `tokenize='trigram'` matched Devanagari and Latin substrings of 3 or more code points (`चाव`, `लमा`, `awal`, `jack`); the 2-code-point query `चा` matched nothing, as documented.
- `porter unicode61` produced the same broken Hindi fragments as the default and only stemmed English (`wardrobe` to `wardrob`).
- Unicode normalisation is not done by FTS5. Python's `unicodedata.normalize("NFC", ...)` maps the precomposed U+095B "ज़" to U+091C + U+093C, so NFC gives one consistent form. A query for कागज (no nukta) matched काग़ज़ only after the app stripped the nukta (U+093C) from both the indexed text and the query.
- Lower-casing a whole query string turns the FTS5 operator `OR` into the plain word `or` (an implicit AND), which silently returned no rows; normalise terms first, then build the MATCH expression.

Hybrid patterns
- The sqlite-vec author's post (2 Oct 2024) describes three: keyword-first (FTS5 results, then vector results appended), reciprocal rank fusion, and re-rank-by-semantics (FTS5 candidates reordered by vector distance). In its RRF query each list contributes `1 / (rrf_k + rank)` with `rrf_k` = 60 and weights of 1.0, built from two CTEs joined with a full outer join — [hybrid search post](https://alexgarcia.xyz/blog/2024/sqlite-vec-hybrid-search/index.html)
- The same post recommends keyword-first where "what you search is what you get" matters most, and RRF where exact names and semantic matches both matter — [hybrid search post](https://alexgarcia.xyz/blog/2024/sqlite-vec-hybrid-search/index.html)

### Inferences
- The default FTS5 configuration is unsafe for Hindi: it throws away vowel signs, and Hindi words that differ only in vowels are common (दाल / दिल, कम / काम). This is the single most important FTS5 setting for this app.
- Use two FTS5 tables over the same rows: a word index (the fixed `unicode61`) for BM25 and prefix search, and a trigram index over names and aliases for substrings and small typos. At 20,000 short rows both are tiny.
- No stemmer exists for Hindi in FTS5; prefix queries and the trigram table cover most inflection (कपड़ा / कपड़े).
- Weight columns in BM25 so that item name and aliases outrank description and location, for example `bm25(item_fts, 10.0, 5.0, 1.0)` (this call form ran in the local test).
- RRF is easiest done in Python: take the ranked id lists from FTS5, trigram, fuzzy and vector search, add `weight / (60 + rank)` per list, sort. That works identically with sqlite-vec or NumPy and avoids `FULL OUTER JOIN` (which needs a recent SQLite; UNVERIFIED minimum version).
- For "where is X" questions an exact name or alias hit should always outrank semantic neighbours, so give the keyword lists higher weight or use keyword-first with vectors as the fallback when keywords return nothing.

### Gaps
- No official SQLite statement about Indic scripts and `unicode61` was found; the behaviour above is from my local test on SQLite 3.45.1 and follows from the documented category rule.
- FTS5 and trigram availability on the Pythons shipped with Raspberry Pi OS, Windows and macOS was not tested.
- The SQLite version that introduced the trigram tokenizer was not confirmed today.

---

## 6. Fuzzy matching and transliteration for Hinglish

### Takeaway
rapidfuzz (MIT) with rule-based romanisation from indic-transliteration (MIT) is practical and light: after simple normalisation, 26 of 33 common Hinglish spellings scored 80 or more against the romanised Devanagari word in a local test, 31 of 33 matched by score or by consonant skeleton, and a fuzzy scan of 20,000 strings took 23 ms. AI4Bharat IndicXlit is MIT and learned, but its Python package dates from 2022 and depends on fairseq, and rule-based Latin-to-Devanagari is simply wrong ("chawal" became "चवल्"), so romanised aliases should be generated when an item is saved, not by transliterating the query.

### Cited Findings

| Tool | Version and date | Licence | What it does | Practical notes | Sources |
|---|---|---|---|---|---|
| rapidfuzz | 3.14.6, 30 Aug 2026 | MIT | Fast string similarity (ratio, partial, token, weighted) and `process.extract` over a list | No dependencies; wheels for manylinux and musllinux aarch64, x86_64, macOS, Windows incl. ARM64 | [PyPI](https://pypi.org/project/rapidfuzz/), [LICENSE](https://github.com/rapidfuzz/RapidFuzz/blob/main/LICENSE) |
| indic-transliteration | 2.3.83, 26 Nov 2026 | MIT | Rule-based conversion between Indic scripts and roman schemes (ITRANS, IAST, HK and others) | Pure Python; small dependencies (regex, typer, toml, roman, tqdm) | [PyPI](https://pypi.org/project/indic-transliteration/), [repository](https://github.com/indic-transliteration/indic_transliteration_py) |
| AI4Bharat IndicXlit | Repo last pushed 13 Oct 2023; PyPI `ai4bharat-transliteration` 1.1.3, 14 Sep 2022 | MIT for code and models | Transformer (about 11 M params) for roman-to-native and native-to-roman in 21 Indic languages | Hindi top-1 accuracy: Dakshina English-to-Hindi 60.56; Aksharantar native words 55.59 (to Hindi) and 52.30 (to roman). The PyPI package requires fairseq, flask, gevent, urduhack, pandas and more. Checkpoints are about 136 to 138 MB each | [README](https://github.com/AI4Bharat/IndicXlit), [PyPI](https://pypi.org/project/ai4bharat-transliteration/), [model files](https://huggingface.co/ai4bharat/IndicXlit) |
| jellyfish | 1.3.0, 16 Oct 2026 | MIT | Phonetic and distance algorithms | Wheels for aarch64 and armv7l | [PyPI](https://pypi.org/project/jellyfish/) |
| SQLite spellfix1 | In the SQLite source tree | Not stated on the page | Fuzzy vocabulary table with `editdist3` and a phonetic hash | "a loadable extension", not in the amalgamation; `spellfix1_phonehash` works on pure ASCII; script detection covers only Latin, Cyrillic and Greek | [spellfix1 docs](https://sqlite.org/spellfix1.html) |
| indic-nlp-library | 0.92, 15 May 2023 | MIT | Indic text utilities incl. script conversion | Pulls in pandas, morfessor and Sphinx packages | [PyPI](https://pypi.org/project/indic-nlp-library/) |
| anyascii | 0.3.3, 29 Jun 2025 | ISC | Any Unicode to ASCII | No dependencies | [PyPI](https://pypi.org/project/anyascii/) |
| aksharamukha | 2.3, 14 Oct 2024 | **Avoid (licence)**: GNU AGPL 3.0 | Script conversion | Not usable with an MIT app | [PyPI](https://pypi.org/project/aksharamukha/) |
| Unidecode | 1.4.0, 24 Apr 2025 | **Avoid (licence)**: GPL | Unicode to ASCII | Use anyascii instead | [PyPI](https://pypi.org/project/Unidecode/) |
| abydos | 0.5.0, 11 Jan 2020 | **Avoid (licence)**: GPLv3+ | Phonetic algorithms | Also stale | [PyPI](https://pypi.org/project/abydos/) |

LOCAL TEST: Devanagari to roman with indic-transliteration, then fuzzy match with rapidfuzz 3.14.6 (no URL)
- Method: convert the Devanagari word to ITRANS, lower-case it, collapse long vowels (`aa` to `a`, `ii` to `i`, `uu` to `u`), map anusvara to `n`, drop a final inherent `a`. Compare with what a user would type using `fuzz.ratio`. A second key removes vowels and maps `w` to `v` (a consonant skeleton).
- Examples (score out of 100): चावल gives `chaval`: chawal 83, chaval 100, chawl 73. दाल gives `dal`: dal 100, daal 86. जैकेट gives `jaiket`: jacket 83, jaket 91. अलमारी gives `alamari`: almari 92, almaari 86, almirah 57. चीनी gives `chini`: chini 100, cheeni 73. आटा gives `ata`: atta 86, aata 86. घी gives `ghi`: ghi 100, ghee 57. पासपोर्ट gives `pasaport`: passport 88. नीली gives `nili`: nili 100, neeli 67.
- Totals over 18 words and 33 spellings: 26 scored 80 or more; 28 had an identical consonant skeleton; 31 passed one test or the other. The two misses were `almirah` (an English-derived variant) and `kammbal`.
- Reverse direction fails with rules: ITRANS-to-Devanagari turned `chawal` into `चवल्`, `daal` into `दाल्` and `almari` into `अल्मरि`.
- Speed: `process.extract` with `WRatio` over 20,018 strings took 23 ms per query.

### Inferences
- Do the script bridging at index time. When an item is saved, store three name forms: English, Devanagari and romanised Hindi. The vision LLM can propose all three; the rule-based romaniser adds a deterministic key for any Devanagari text. A Hinglish query then matches through plain FTS5 or the trigram table, with rapidfuzz as the safety net for spelling variation.
- A consonant-skeleton key is a cheap phonetic match that suits Hinglish, where vowel spelling varies most (chawal / chaawal / chawl). English phonetic algorithms such as Soundex and Metaphone are built for English spelling, so a custom key is the better fit (UNVERIFIED for jellyfish specifically; its algorithm list was not reviewed today).
- IndicXlit is the only option that can turn a romanised query into Devanagari candidates, but about 55 to 61% top-1 accuracy, a 2022 package and a fairseq dependency make it a poor default. It would have to be re-exported to ONNX to be maintainable (no such export was found; UNVERIFIED).
- A small synonym table is still needed for words that are not transliterations of each other (rice / chawal / चावल, cupboard / almirah / अलमारी). The LLM-generated aliases cover this.
- Stripping conversational filler ("kaha hai", "where is my", "कहाँ है") before search is a short stop-list, not an ML problem.

### Gaps
- The local test is a smoke test on 18 words I chose, not a benchmark. Real household vocabulary and regional spellings need a proper test list.
- No maintained, permissively licensed Hinglish spelling-normalisation library or benchmark was found.
- IndicXlit on Python 3.11+ and on ARM64 was not tested; the package age suggests installation trouble. UNVERIFIED.
- uroman (1.3.1.1, Jun 2024) is another romaniser, but its licence field is a custom copyright notice that I did not review — [PyPI](https://pypi.org/project/uroman/)

---

## 7. Ranked recommendation and the simplest robust search design for 1,000 to 20,000 items

### Takeaway
Keep everything in one SQLite file and make lexical search the backbone: two FTS5 tables (a Devanagari-safe word index and a trigram index) over names stored in English, Devanagari and romanised Hindi, with rapidfuzz as a typo net; add embeddings as an optional layer fused by reciprocal rank fusion, stored as float32 BLOBs and searched exactly by brute force. For the embedding layer the provisional best default is EmbeddingGemma 2 through Ollama for both text and photos (pending a short bake-off), with CLIP ViT-B/32 as ONNX plus an Ollama text model as the proven fallback, and a text-only small model on a Raspberry Pi 5.

### Cited Findings
- Brute force at this scale is fast: sqlite-vec's author reports under 75 ms for 100,000 vectors up to 1024 dims on a Mac M1 mini — [v0.1.0 post](https://alexgarcia.xyz/blog/2024/sqlite-vec-stable-release/index.html); LOCAL TEST gave 12.8 ms (NumPy) and 23 ms (sqlite-vec) at 20,000 x 512 on a laptop.
- sqlite-vec is pre-v1 ("expect breaking changes"), with its last push on 18 May 2026 — [README](https://github.com/asg017/sqlite-vec), [GitHub API](https://api.github.com/repos/asg017/sqlite-vec)
- Python builds may lack loadable-extension support — [Python sqlite3 docs](https://docs.python.org/3/library/sqlite3.html)
- FTS5's default tokenizer treats only L, N and Co categories as token characters — [FTS5 docs](https://sqlite.org/fts5.html); LOCAL TEST confirmed this splits Devanagari words and that `categories 'L* N* Co Mn Mc'` fixes it.
- RRF with constant 60 is the documented way to merge FTS5 and vector results in SQLite — [hybrid search post](https://alexgarcia.xyz/blog/2024/sqlite-vec-hybrid-search/index.html)
- English-only CLIP text towers score 0.000 to 0.001 recall@1 on Hindi; the best MIT or Apache-licensed model in that table (XLM-R large + ViT-H/14) reaches 0.215 — [OpenCLIP multilingual CSV](https://github.com/mlfoundations/open_clip/blob/main/docs/openclip_multilingual_retrieval_results.csv)
- EmbeddingGemma 2 is Apache-2.0, embeds text and images into one 768-dim space, and Ollama's `/api/embed` accepts base64 images for such models — [Google blog](https://blog.google/innovation-and-ai/technology/developers-tools/embeddinggemma-2/), [docs/api.md](https://github.com/ollama/ollama/blob/main/docs/api.md)
- On a Raspberry Pi 5, CLIP ViT-B/32 with an INT8 vision encoder ran at about 95 ms p50 and 201 MB peak memory — [Arm AI portal](https://developer.arm.com/ai/models/hugging-face/Arm/clip-vit-base-patch32-int8-xnnpack-executorch/clip-vit-b32-int8-pte)
- SigLIP 2 base used about 3,038 MiB of process memory in Immich's test, against about 1,000 MiB for CLIP ViT-B/32 — [Immich](https://docs.immich.app/features/searching/)
- Apple's model licence limits use to "Research Purposes", which "does not include any commercial exploitation, product development or use in any commercial product or service" — [LICENSE_MODELS](https://github.com/apple/ml-mobileclip/blob/main/LICENSE_MODELS)

### Inferences

The design (all inferences from the findings above)

1. **One SQLite file.** An `item` table holds name, Hindi name, romanised name, aliases, tags, caption, location and photo path. Normalise text on write and on query: NFC, lower-case, strip the nukta, map chandrabindu to anusvara.
2. **Aliases at save time.** The vision LLM already running in Ollama proposes the name, tags and caption in English, Devanagari and romanised Hindi. The app adds a rule-based romanised key for every Devanagari string (indic-transliteration). The user can edit all of it.
3. **Word index.** FTS5 external-content table with `tokenize="unicode61 remove_diacritics 2 categories 'L* N* Co Mn Mc'"` and `prefix='2 3'`, ranked by `bm25()` with name and alias columns weighted highest.
4. **Substring index.** A second FTS5 table with `tokenize='trigram'` over name and aliases.
5. **Typo net.** If the first two return little, run rapidfuzz over the alias vocabulary (20,000 items times a few aliases is tens of milliseconds) and a consonant-skeleton key.
6. **Embeddings as an optional layer.** A plain `embedding(item_id, kind, model, dim, vec BLOB)` table is the source of truth. Search is exact brute force. Text-query vectors search text and caption embeddings; a photo query searches image embeddings for "find similar items".
7. **Fusion.** Reciprocal rank fusion in Python (`weight / (60 + rank)` per list), with keyword lists weighted above vector lists so an exact name hit always wins. If embeddings are missing or the model is not installed, search still works.
8. **Offline.** Nothing above calls the network at query time. Model files need one download (`ollama pull`, or a Hugging Face fetch for ONNX files), so the installer needs a first-run download step or an offline bundle. No option here needs an API key or payment.

Ranked recommendation

**1. Best default (laptop, 8 to 16 GB RAM, CPU only)**
- Keyword layer exactly as above (FTS5 word index, trigram index, tri-script aliases, rapidfuzz). This is the part that answers "chawal kaha hai" and it has no ML dependency.
- Vector storage: float32 BLOBs in SQLite, exact search with NumPy. It was the fastest option measured at this size, needs no loadable extension, and has no pre-1.0 dependency. This is a judgement call: **sqlite-vec 0.1.9 (pinned) is a sound alternative** if KNN inside SQL, metadata filters in one statement, or lower RAM use is preferred; it worked with SQLAlchemy and SQLModel in the local test. Keeping the BLOB table as source of truth makes the two interchangeable.
- Embedding model, provisional first choice: **EmbeddingGemma 2 through Ollama** (`embeddinggemma-2:440m`, text and image, Apache-2.0), because it adds no new runtime and gives one index for text and photos. Condition: it must pass a one-day bake-off on about 50 real queries (English, Hindi, Hinglish) and 50 photos, and image embedding through `/api/embed` must work on the target machines.
- Proven fallback if it fails the bake-off: image vectors from **CLIP ViT-B/32 (MIT) as ONNX via fastembed or onnxruntime**, and text vectors from **`qwen3-embedding:0.6b` (Apache-2.0)** or **`bge-m3` (MIT)** through Ollama. bge-m3 has the best published Hindi evidence; Qwen3-0.6B is smaller with a higher general multilingual score.

**2. Lighter fallback for Raspberry Pi 5 (8 or 16 GB)**
- Same keyword layer; it costs almost nothing.
- Text embeddings only by default: `embeddinggemma-2:270m` through Ollama, or without Ollama a 384-dim int8 ONNX model through onnxruntime (aarch64 wheels exist): **multilingual-e5-small (MIT, 118 MB)** or **granite-embedding-97m-multilingual-r2 (Apache-2.0, 98 MB)**. At 20,000 x 384 the whole matrix is about 31 MB.
- Photo similarity: embed images in a background queue, not during search. CLIP ViT-B/32 with an INT8 vision encoder is the realistic choice (about 95 ms per image reported on a Pi 5). On an 8 GB Pi, do not keep an embedding model and the vision LLM loaded together; use Ollama's `keep_alive` and run embedding jobs when idle.
- If RAM is tight, drop image embeddings and use caption-text similarity for "similar items".

**3. Avoid, and why**
- **Licence failures:** Apple MobileCLIP, MobileCLIP2 and DFN weights (research-only); MetaCLIP and MetaCLIP 2, Jina CLIP v2, Jina embeddings v3 and v5, NLLB-CLIP (CC-BY-NC); Jina embeddings v4 (Qwen Research License); Vyakyarth (custom Krutrim licence); EmbeddingGemma v1 (custom Gemma terms and a gated download; v2 is Apache-2.0); aksharamukha (AGPL-3.0); Unidecode (GPL); abydos (GPLv3+).
- **sqlite-vss:** abandoned by its author, depends on Faiss, no ARM builds.
- **vectorlite, hnswlib, FAISS, usearch, sqlite-vec's alpha DiskANN/IVF:** approximate indexes are unnecessary below 50,000 vectors and bring recall loss, native build problems (vectorlite has no Linux ARM64 wheel; hnswlib is source-only on PyPI) or alpha-quality code.
- **A second database (Chroma, LanceDB, Qdrant local mode, DuckDB vss):** two stores to keep in sync and back up; Qdrant local mode warns above 20,000 points; DuckDB's persisted HNSW is experimental with a stated corruption risk; Chroma's dependency tree is heavy.
- **libSQL or Turso instead of SQLite:** replaces the engine and driver under SQLModel for a feature NumPy covers; the `libsql` Python package has no Linux ARM64 wheel and Turso Database is pre-1.0.
- **FTS5 with the default tokenizer for Hindi, and the porter stemmer for Hindi:** vowel signs are dropped, so different words match each other.
- **English-only models for Hindi text:** nomic-embed-text v1.5, all-MiniLM-L6-v2, granite-embedding v1, and any English CLIP text tower.
- **Transliterating the query with rules, or depending on the `ai4bharat-transliteration` package:** rules give wrong Devanagari; the package is from 2022 and needs fairseq.
- **PyTorch-based runtimes on the Pi (open_clip, sentence-transformers):** large installs; prefer Ollama or ONNX Runtime.
- **`pysqlite3-binary` as the extension-loading workaround on a Pi:** x86_64 wheels only; use `sqlean.py` or avoid the extension.

### Gaps
- Nothing was measured on a Raspberry Pi 5. All Pi statements are from published sources or extrapolation.
- EmbeddingGemma 2 is untested here: image-embedding through Ollama on ARM64, CPU latency, and Hindi or Hinglish retrieval quality all need the bake-off before it is written into requirements as the default.
- No public benchmark covers Hinglish queries against any of these models, so embedding quality for romanised Hindi is unknown; the keyword-and-alias layer is designed not to depend on it.
- The NumPy-versus-sqlite-vec choice was decided on laptop timings and dependency risk; if the app later needs multi-process writers or SQL-side filtering, sqlite-vec becomes the better fit.
- Extension loading and FTS5 availability on the specific Python builds the app will ship with (Windows, macOS, Raspberry Pi OS) must be tested during packaging.
