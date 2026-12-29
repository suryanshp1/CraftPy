---
order: 7
id: return-a-file
title: Return a file
difficulty: medium
extension: base
estimate: 40
concepts:
  - command-line arguments
  - file I/O
  - path safety
test: test_07_return_file.py
hints:
  - 'Use `argparse`: `parser.add_argument("--directory")`, then `args = parser.parse_args()`. Pass
    `args.directory` to your handler.'
  - 'Build the path with `os.path.join(directory, filename)` and check it with
    `os.path.isfile(...)`. Open files in binary mode: `open(path, "rb")`.'
  - "Use `Content-Type: application/octet-stream` — it means \"raw bytes, don't interpret them\"."
  - |-
    ```python
    if path.startswith("/files/"):
        filename = path[len("/files/"):]
        full_path = os.path.join(directory, filename)
        if os.path.isfile(full_path):
            with open(full_path, "rb") as f:
                body = f.read()
            return response("200 OK", body, "application/octet-stream")
        return response("404 Not Found")
    ```
ref_files:
  - app/main.py
check:
  question: Why must a static file server validate resolved paths against the configured `--directory` root?
  options:
    - To improve gzip compression ratios
    - To block path-traversal requests like `/files/../../etc/passwd` escaping the base folder
    - Because `os.path.join` skips subdirectories
  answer: 1
  explanation: Checking the resolved canonical path stays inside the root directory prevents arbitrary
    file reads.
---

Serving files from disk is what made the web popular in the first place. Your server will do
the same.

## Your task

Your program is now started with a `--directory` flag:

```bash
python -m app.main --directory /tmp/
```

Add a `GET /files/{filename}` endpoint:

- If `{filename}` exists in that directory, respond `200 OK` with
  `Content-Type: application/octet-stream`, the correct `Content-Length`, and the file's bytes
  as the body.
- If it doesn't exist, respond `404 Not Found`.

## Reading command-line arguments

`sys.argv` holds the raw arguments, but `argparse` from the standard library is easier to read
and gives you `--help` for free:

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--directory", default=".")
args = parser.parse_args()
print(args.directory)
```

## A word on security

What happens if a client asks for `/files/../../etc/passwd`? A naive `os.path.join` would
happily read a file *outside* your directory. This attack is called **path traversal**.

The tests don't check it, but a good engineer guards against it anyway:

```python
base = os.path.realpath(directory)
full = os.path.realpath(os.path.join(base, filename))
if not full.startswith(base + os.sep):
    return response("404 Not Found")
```

## Step by step

1. Parse `--directory` with `argparse` and pass it to your handler.
2. Match paths starting with `/files/` and extract the file name.
3. Return the file's bytes or a 404.

## Try it yourself

```bash
echo "hello world" > /tmp/hello.txt
python -m app.main --directory /tmp/
curl -i http://localhost:4221/files/hello.txt
curl -i http://localhost:4221/files/missing.txt
```

To pass arguments when debugging in your IDE, use the **Run my program (app.main)** launch
configuration and type `--directory /tmp/` when it asks.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Opening files in text mode (`"r"`) instead of binary (`"rb"`)** — binary payloads or `\r\n` translation corrupt `Content-Length`.
- **Skipping path-traversal checks** — verify the resolved path stays inside `--directory` so `../` cannot leak host files.
- **Blocking on a single client or forgetting `SO_REUSEADDR`** — spawn a worker per connection and ensure clean restarts on port 4221 for `command-line arguments, file I/O, path safety`.
