"""Stage 8 — Read the request body: POST /files/{name} saves the body."""
import os
import random
import tempfile

from harness import server, expect_eq, check
from http_helpers import PORT, request, expect_status


def test_post_creates_file():
    with tempfile.TemporaryDirectory() as d:
        name = f"upload_{random.randint(1000, 9999)}"
        body = ("line one\nline two " + os.urandom(4).hex()).encode()
        with server("--directory", d, port=PORT) as prog:
            resp = request("POST", f"/files/{name}", headers={"Content-Type": "application/octet-stream"},
                           body=body, logs=prog.logs)
            expect_status(resp, 201, "Created", logs=prog.logs)
            path = os.path.join(d, name)
            check(os.path.exists(path), f"Expected the file {name!r} to be created in the --directory folder.",
                  prog.logs())
            with open(path, "rb") as f:
                expect_eq(f.read(), body, "saved file contents", logs=prog.logs())
