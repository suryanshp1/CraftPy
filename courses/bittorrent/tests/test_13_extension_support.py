"""Stage 13 — Announce BEP-10 extension support in the base handshake."""
from harness import check, expect_eq, run_program
from bt_helpers import (
    EXT_FLAG_BIT,
    EXT_FLAG_BYTE_INDEX,
    MockPeer,
    MockTracker,
    deterministic_bytes,
    make_magnet,
    make_torrent,
    parse_kv_output,
)


def test_magnet_handshake_extension_bit():
    data = deterministic_bytes(32768, seed=13)
    peer_id = bytes.fromhex("aabbccddeeff00112233445566778899aabbccdd")
    t = make_torrent(data, "http://127.0.0.1:9999/announce", piece_length=16384, name="ext.bin")

    with MockPeer(
        t["info_hash"],
        peer_id=peer_id,
        file_data=data,
        piece_length=16384,
        raw_info_bytes=t["raw_info"],
        support_extensions=True,
        ut_metadata_id=16,
    ) as peer:
        with MockTracker([(peer.host, peer.port)]) as tracker:
            link = make_magnet(t["info_hash_hex"], tracker_url=tracker.url, name="ext.bin")
            res = run_program("magnet_handshake", link)
            expect_eq(res.returncode, 0, "exit code", res.logs)
            kv = parse_kv_output(res.stdout, res.logs)
            expect_eq(kv.get("peer id"), peer_id.hex(), "Peer ID", res.logs)

            check(peer.wait_for(lambda: len(peer.handshakes) == 1), "Mock peer did not receive handshake.", res.logs)
            reserved = peer.handshakes[0]["reserved"]
            check(
                bool(reserved[EXT_FLAG_BYTE_INDEX] & EXT_FLAG_BIT),
                f"Expected BEP-10 extension bit (reserved[5] & 0x10) to be set, got reserved={reserved.hex()}.",
                res.logs,
            )
