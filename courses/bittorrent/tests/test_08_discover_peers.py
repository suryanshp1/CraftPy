"""Stage 8 — Discover peers via HTTP tracker (compact format)."""
import tempfile
from pathlib import Path

from harness import check, expect_eq, run_program
from bt_helpers import MockTracker, deterministic_bytes, make_torrent


def test_discover_peers():
    data = deterministic_bytes(20000, seed=8)
    expected_peers = [("127.0.0.1", 51413), ("10.0.0.7", 6889), ("192.168.1.42", 50001)]
    with MockTracker(expected_peers) as tracker:
        t = make_torrent(data, tracker.url, piece_length=16384, name="peers.bin")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "peers.torrent"
            path.write_bytes(t["torrent_bytes"])
            res = run_program("peers", str(path))
            expect_eq(res.returncode, 0, "exit code", res.logs)
            got = [line.strip() for line in res.stdout.splitlines() if line.strip()]
            expect_eq(got, [f"{ip}:{port}" for ip, port in expected_peers], "discovered peers", res.logs)

            check(len(tracker.requests) == 1, "Expected 1 request to the tracker /announce endpoint.", res.logs)
            req = tracker.requests[0]
            expect_eq(req["raw_params"].get("info_hash"), t["info_hash"], "tracker info_hash param", res.logs)
            expect_eq(req["params"].get("compact"), "1", "tracker compact param", res.logs)
            expect_eq(req["params"].get("left"), str(t["length"]), "tracker left param", res.logs)
            peer_id = req["raw_params"].get("peer_id", b"")
            check(len(peer_id) == 20, f"Expected 20-byte peer_id in tracker request, got {len(peer_id)} bytes.", res.logs)
