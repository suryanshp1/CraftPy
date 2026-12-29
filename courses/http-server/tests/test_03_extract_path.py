"""Stage 3 — Extract URL path: 200 for "/", 404 for anything else."""
import random
import string

from harness import server
from http_helpers import PORT, request, expect_status


def test_root_is_200_and_unknown_is_404():
    with server(port=PORT) as prog:
        expect_status(request("GET", "/", logs=prog.logs), 200, "OK", logs=prog.logs)
        junk = "".join(random.choices(string.ascii_lowercase, k=8))
        expect_status(request("GET", f"/{junk}", logs=prog.logs), 404, "Not Found", logs=prog.logs)
