"""Stage 7 — Return a file: GET /files/{name} with --directory."""
import os
import random
import tempfile

from harness import server, expect_eq
from http_helpers import PORT, request, expect_status, expect_header


def test_returns_existing_file_and_404_for_missing():
    with tempfile.TemporaryDirectory() as d:
        name = f"notes_{random.randint(1000, 9999)}.txt"
        content = os.urandom(8).hex().encode() + b"\nhello from a file\n"
        with open(os.path.join(d, name), "wb") as f:
            f.write(content)
        with server("--directory", d + os.sep, port=PORT) as prog:
            resp = request("GET", f"/files/{name}", logs=prog.logs)
            expect_status(resp, 200, "OK", logs=prog.logs)
            expect_header(resp, "Content-Type", "application/octet-stream", logs=prog.logs)
            expect_header(resp, "Content-Length", str(len(content)), logs=prog.logs)
            expect_eq(resp.body, content, "file contents", logs=prog.logs())

            missing = request("GET", "/files/does_not_exist_123", logs=prog.logs)
            expect_status(missing, 404, "Not Found", logs=prog.logs)
