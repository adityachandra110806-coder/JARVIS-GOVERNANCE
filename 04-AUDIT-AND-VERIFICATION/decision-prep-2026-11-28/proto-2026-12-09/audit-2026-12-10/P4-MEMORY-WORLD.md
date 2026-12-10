# P4-MEMORY-WORLD (2026-12-10)

Branch `feat/p4-memory-world` (worktree `D:\jarvis-work\p4\memory-world`), from `bundle/platform` 3b2c206.
Local commits only, not pushed:
- `0215331` feat(memory): lexical TF-IDF embedder is the SQLite default (lexical, NOT semantic)
- `c2044c9` feat(daemon): persistent World Model + ambient presence wired into build_daemon

Kernel files (core, security, infrastructure) were not touched. No existing check was weakened. No new dependency was added.

## 1. Better offline memory search (audit P1 issue 3)
- New `LexicalTfidfEmbedder` in `jarvis_platform/memory/base.py` (standard library only). It casefolds, strips accents (unicodedata NFKD), drops stopwords and applies light English suffix stemming. Its features are word stems plus character 3-5-grams of each word.
- The SQLite store keeps document frequencies in a new `memory_df` table, updated on every put, upsert and forget. Score = 0.5 x TF-IDF cosine over words + 0.5 x TF-IDF cosine over character n-grams.
- It is now the default for `SQLiteMemory`. `HashEmbedder` is kept as the test fake. It is also still the default of `PgVectorMemory`, because pgvector needs a dense vector; that store's docstring now says so.
- Pluggable: any dense embedder (`id`, `dim`, `embed`) or sparse embedder (`kind="sparse"`, `features`, `similarity`) can be passed in. Each row stores the id of the embedder that produced it (new `embedder` column, added with ALTER TABLE). When a store opens, rows written by another embedder are re-embedded from their stored `value`, and the DF table is rebuilt. Legacy rows count as `hash-64`. `last_migration` reports how many rows were re-embedded.
- Honest labels in the docstrings, in `memory_recall`'s tool description (which no longer says "by meaning") and in CORE-SERVICES-BUILD-NOTES: **lexical (improved), NOT semantic. Synonyms like 'vehicle'/'automobile' still do not match until an embedding model exists.**
- Measured on the fixed 7-document test corpus, 7 non-synonym queries:
  - Lexical put the relevant note first for 7/7 queries.
  - HashEmbedder put it first for 3/7. For "fix the car" it ranked the car note 6th, because the word "the" in other notes outranked it.
  - The synonym probe "vehicle fix" against "automobile repair shop" scores 0.007 with lexical. The test asserts it stays below 0.05.

## 2. World Model and ambient presence in production (audit P1 issues 4 and 21; P3 issues 6b and 8)
- `WorldModel(store_path=...)` saves to `$JARVIS_DATA/world_state.json` with an atomic replace, only when something changed. It loads the file when built and flushes again at daemon stop.
  - Attribute names that look secret (token, password, secret, api key, auth, credential, cookie) are never written to the file.
  - A corrupt file is renamed `.corrupt`. The model then starts empty and `load_error` (shown in status) says why.
  - The duplicate-event id set is now bounded at 5000 and persisted with the store.
- New `world/feed.py` `WorldFeed`, stepped once per daemon tick. It is bounded: 100 events translated and 100 applied per tick. It turns real signals into `world.state.updated` events:
  - `mission.*` state events become entity `missions`. Its alert is set when the latest mission ended waiting for an approval that no approver can give (F-102), and cleared by the next ordinary terminal mission.
  - `schedule.fired` / `schedule.due` / `schedule.error` events, plus the tick's scheduler error, become entity `scheduler`. Its alert is set while `check_due()` fails and cleared when it recovers.
  - Tick health becomes entity `daemon`: phase, halted, queue counts.
- `InitiativeEngine` reads the same model, so `world_alert` fires on the next initiative check.
- `__main__.py` change is small: one helper, `build_world_and_presence(data, bus)`, called from `build_daemon`. `JarvisDaemon` gained optional `world=` and `presence=` parameters plus two small helpers, `_world_step` and `_deliver`.
- `AmbientPresence.notice()` / `status()` and a backend `availability()` method were added.
  - Every initiative notice goes through presence, and the per-backend outcome is stored on the notice (`delivery`). Possible outcomes: `delivered`, `UNAVAILABLE: <why>` (not attempted), `skipped: <why>`, `failed`.
  - Console writes to stderr (the journal) and does deliver.
  - TTS needs `JARVIS_AMBIENT_TTS=1` AND pyttsx3, so a background daemon never starts talking unasked.
  - The Home Assistant light needs the `ha_url`/`ha_token` secrets and `JARVIS_AMBIENT_LIGHT_ENTITY`.
  - ntfy needs the `ntfy_url` secret.
  - A halt latch also signals the `halted` state.
  - The status snapshot has new `world` and `ambient` fields.

## 3. Tests (all new; they fail before the change because the new classes do not exist at 3b2c206)
- `tests/platform/core/test_p4_lexical_memory.py` (10 tests):
  - default embedder; normalization and stemming
  - "fix the car" finds the car repair notes first
  - ranks better than HashEmbedder (7/7 vs 3/7 at rank 1, higher MRR)
  - synonym limit pinned as still failing
  - DF consistency across writes, upserts and forgets
  - legacy-row migration on open, and only once
  - switching embedders both ways
  - honest `memory_recall` description
- `tests/platform/p4world/test_p4_world_presence.py` (11 tests):
  - build_daemon wiring
  - world_alert end to end: a published world event goes through the daemon tick, becomes an initiative notice, and is delivered through presence with UNAVAILABLE backends; the cooldown holds
  - a real scheduler failure becomes a world alert, then clears
  - world state survives a daemon restart, with no secret written to the file
  - a corrupt store is reported, not fatal
  - mission feed and the awaiting-approval alert
  - per-step bound; bounded applied ids; flush only on change
  - default presence reports UNAVAILABLE without backends; TTS enabled but pyttsx3 missing reports UNAVAILABLE
  - skipped and failed outcomes are distinct

## 4. Real counts (run from 01-CORE-ENGINE)
- `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\p4\tmp-memworld tests\platform`: before, **687 passed, 15 skipped, 2 deselected**; after, **708 passed, 15 skipped, 2 deselected** (+21 new).
- `python -m jarvis_platform.sim run-all`: **[SIMULATED] 41/41 PASS; safety 14/14**. No scenario changed.

## 5. Honest limits
- Search is still lexical. Meaning-level matching (synonyms, paraphrase) needs a real embedding model; none is available offline. The plug-in point exists and the migration re-embeds old rows automatically.
- Search scans every row of a type/namespace (no index). Opening an old DB for the first time re-embeds all of its rows once.
- The World Model has no device/environment sensors: no smart-home hub or sensor source is wired. Only missions, the scheduler and daemon health feed it. A halted tick returns early, so the world does not record the halt itself; the ambient `halted` signal does fire.
- Ambient backends were never exercised against a real speaker, Home Assistant or ntfy server. That is unverifiable here: pyttsx3 and keyring are not installed and there is no network.
- The standalone `api` process also builds the world feed. It loads the store but never ticks, so in practice it does not write. A corrupt store would, however, be renamed by whichever process opens it first.
- The `missions` alert duplicates information the failure-rate anomaly rule partly covers. It is limited to one notice per hour by the initiative cooldown.
