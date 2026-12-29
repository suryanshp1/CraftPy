---
order: 12
id: parse-magnet-link
title: Parse magnet link
difficulty: easy
extension: magnet-links
estimate: 15
concepts:
- magnet URI
- URL parsing
- info hash
test: test_12_magnet_parse.py
hints:
- Use `urllib.parse.urlparse(link)` and `urllib.parse.parse_qs(parsed.query)` to extract URL-decoded `xt`,
  `dn` and `tr` parameters.
- Strip the `urn:btih:` prefix from `xt` and lowercase the 40-character hex info hash.
ref_files:
- app/main.py
---

A **magnet link** lets you share a torrent with a single short URL instead of a `.torrent`
file. It carries the info hash and (optionally) a display name and tracker URL — everything
you need to find peers and ask them for the full `info` dictionary.

## Your task

Implement the `magnet_parse` subcommand:

```bash
python -m app.main magnet_parse <magnet_link>
```

Print:

```text
Tracker URL: <decoded tracker URL>
Info Hash: <40-char lowercase hex info hash>
```

## What you need to know

A typical v1 magnet link looks like:

```text
magnet:?xt=urn:btih:d69f91e6b2ae4c542468d1073a71d4ea13879a7f&dn=sample.gif&tr=http%3A%2F%2F127.0.0.1%3A51413%2Fannounce
```

The query parameters are:

- `xt` (**eXact Topic**) — `urn:btih:<40-hex-chars>` containing the SHA-1 info hash.
- `dn` (**Display Name**, optional) — URL-encoded suggested filename.
- `tr` (**Tracker**, optional) — URL-encoded tracker announce URL.

## Step by step

1. Parse the URI with `urllib.parse.urlparse` and verify `parsed.scheme == "magnet"`.
2. Parse `parsed.query` with `urllib.parse.parse_qs`.
3. Extract `xt`, strip the `urn:btih:` prefix (case-insensitive), and lowercase the hex digest.
4. Print `Tracker URL:` (when `tr` is present) and `Info Hash:`.

## Common mistakes

- **Forgetting to URL-decode `tr`** — `parse_qs` decodes `%3A%2F%2F` into `://` for you.
- **Splitting on `&` and `=` manually** — breaks if parameter values contain encoded `=` or
  unexpected ordering.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 12
python tester.py 12
```

Use `python tester.py -v 12` if you want the full pytest assertion diff.
