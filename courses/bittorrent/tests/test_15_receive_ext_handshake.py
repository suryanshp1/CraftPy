"""Stage 15 — Receive peer's BEP-10 extension handshake and print ut_metadata ID."""
from harness import expect_eq, run_program
from bt_helpers import (
    MockPeer,
    MockTracker,
    deterministic_bytes,
    make_magnet,
    make_torrent,
    parse_kv_output,
)


def test_receive_extension_handshake():
    data = deterministic_bytes(32768, seed=15)
    peer_id = bytes.fromhex("102030405060708090a0b0c0d0e0f00102030405")
    peer_ut_id = 42
    t = make_torrent(data, "http://127.0.0.1:9999/announce", piece_length=16384, name="recv_hs.bin")

    with MockPeer(
        t["info_hash"],
        peer_id=peer_id,
        file_data=data,
        piece_length=16384,
        raw_info_bytes=t["raw_info"],
        support_extensions=True,
        ut_metadata_id=peer_ut_id,
    ) as peer:
        with MockTracker([(peer.host, peer.port)]) as tracker:
            link = make_magnet(t["info_hash_hex"], tracker_url=tracker.url, name="recv_hs.bin")
            res = run_program("magnet_handshake", link)
            expect_eq(res.returncode, 0, "exit code", res.logs)
            kv = parse_kv_output(res.stdout, res.logs)
            expect_eq(kv.get("peer id"), peer_id.hex(), "Peer ID", res.logs)
            expect_eq(
                kv.get("peer metadata extension id"),
                str(peer_ut_id),
                "Peer Metadata Extension ID",
                res.logs,
            )
