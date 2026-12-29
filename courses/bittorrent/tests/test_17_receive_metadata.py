"""Stage 17 — Receive BEP-9 metadata and print torrent info."""
from harness import expect_eq, run_program
from bt_helpers import (
    MockPeer,
    MockTracker,
    deterministic_bytes,
    make_magnet,
    make_torrent,
    parse_kv_output,
    parse_piece_hashes,
)


def test_receive_metadata():
    piece_length = 32768
    data = deterministic_bytes(piece_length * 2 + 12345, seed=17)
    t = make_torrent(data, "http://127.0.0.1:9999/announce", piece_length=piece_length, name="meta.bin")

    with MockPeer(
        t["info_hash"],
        file_data=data,
        piece_length=piece_length,
        raw_info_bytes=t["raw_info"],
        support_extensions=True,
        ut_metadata_id=27,
    ) as peer:
        with MockTracker([(peer.host, peer.port)]) as tracker:
            link = make_magnet(t["info_hash_hex"], tracker_url=tracker.url, name="meta.bin")
            res = run_program("magnet_info", link)
            expect_eq(res.returncode, 0, "exit code", res.logs)

            kv = parse_kv_output(res.stdout, res.logs)
            expect_eq(kv.get("tracker url"), tracker.url, "Tracker URL", res.logs)
            expect_eq(kv.get("length"), str(t["length"]), "Length", res.logs)
            expect_eq(kv.get("info hash"), t["info_hash_hex"], "Info Hash", res.logs)
            expect_eq(kv.get("piece length"), str(t["piece_length"]), "Piece Length", res.logs)
            expect_eq(parse_piece_hashes(res.stdout), t["piece_hashes_hex"], "Piece Hashes", res.logs)
