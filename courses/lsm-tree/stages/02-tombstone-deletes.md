---
order: 2
id: tombstone-deletes
title: Tombstone deletes
difficulty: easy
extension: base
estimate: 20
concepts:
- tombstones
- append-only logs
- sentinel objects
- delete semantics
test: test_02_tombstone_deletes.py
hints:
- Use a unique module-level sentinel like `TOMBSTONE = object()` so a deleted key can never be confused with an empty string value `""`.
- 'Append `{"op": "DEL", "key": key}` to `wal.log` instead of editing or removing earlier `PUT` records.'
- During WAL replay, set `self.memtable[key_b] = TOMBSTONE` for `DEL` records; in `get()`, return `None` (`NOT_FOUND`) when the stored value `is TOMBSTONE`.
ref_files:
- app/main.py
check:
  question: Why can't an LSM-Tree simply erase a key from the Memtable when handling `delete`?
  options:
  - Python dicts do not support `del`
  - Older immutable layers (WAL or flushed SSTables) still contain the key, so a tombstone marker is required to shadow them
  answer: 1
  explanation: In an append-only engine, previous values remain in earlier WAL records or SSTables. Without a tombstone, reads would fall through and resurrect deleted data.
---

In an append-only storage engine, you cannot go back and rewrite old bytes on disk when a
user deletes a key. Instead, deletes are recorded as a special mutation called a
**tombstone** — a marker that says "this key was deleted at this point in time."

## Your task

Implement the `delete` subcommand:

```bash
python -m app.main <db_dir> delete <key>
```

- Append a `DEL` tombstone record to `wal.log`, store a tombstone marker in the Memtable,
  and print `OK` to `stdout`.
- `get <key>` must return `NOT_FOUND` after `<key>` has been deleted, even across process
  restarts.
- Deleting a key that does not exist must succeed and print `OK`.
- Calling `put <key> <new_value>` after `delete <key>` must resurrect the key so `get`
  returns `<new_value>`.
- Deleting a key with an empty string value (`""`) or storing `""` as a live value must be
  clearly distinguished — empty string is **not** a tombstone.

## What you need to know

A classic bug is representing a tombstone with `""` or `None` inside a dictionary where
`None` also means "key not found." Using a dedicated sentinel object in Python avoids all
ambiguity:

```python
TOMBSTONE = object()
```

When replaying `wal.log` from start to finish:

1. `PUT("k", "v1")` → `memtable[b"k"] = b"v1"`
2. `DEL("k")` → `memtable[b"k"] = TOMBSTONE`
3. `PUT("k", "v2")` → `memtable[b"k"] = b"v2"`

Later records naturally overwrite earlier ones in memory. In Stage 4, keeping tombstones
in the Memtable (instead of calling `memtable.pop(key)`) becomes essential so flushed
tombstones can shadow older SSTables on disk.

## Step by step

1. Define `TOMBSTONE = object()` at module scope.
2. Extend `_replay_wal()` to handle `op == "DEL"` by setting `self.memtable[key_b] = TOMBSTONE`.
3. Implement `delete(key)` to append `{"op": "DEL", "key": key}` to `wal.log` and store
   `TOMBSTONE` in `self.memtable`.
4. Update `get(key)` to check `if key_b in self.memtable:` and return `None` when the entry
   `is TOMBSTONE`.
5. Wire the `delete` CLI command to print `OK`.

## Try it yourself

```bash
python -m app.main /tmp/lsm-demo put session:42 active
# OK
python -m app.main /tmp/lsm-demo delete session:42
# OK
python -m app.main /tmp/lsm-demo get session:42
# NOT_FOUND
python -m app.main /tmp/lsm-demo put session:42 renewed
# OK
python -m app.main /tmp/lsm-demo get session:42
# renewed
python -m app.main /tmp/lsm-demo delete never-existed
# OK
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Calling `self.memtable.pop(key_b, None)` on delete** — that works only while everything
  is in memory, and silently breaks as soon as SSTables arrive in Stage 4 because older
  values resurface.
- **Using `""` as the tombstone value** — then `put k ""` looks deleted. Use `TOMBSTONE = object()`
  and compare with `is TOMBSTONE`.
- **Failing on deleting a missing key** — deletes must be idempotent and print `OK`.
