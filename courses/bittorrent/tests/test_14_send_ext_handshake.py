"""Stage 14 — Send BEP-10 extension handshake with ut_metadata support."""
from harness import check, expect_eq, run_program
from bt_helpers import (
    MockPeer,
    MockTracker,
    deterministic_bytes,
    make_magnet,
    make_torrent,
)


def test_send_extension_handshake():
    data = deterministic_bytes(32768, seed=14)
    t = make_torrent(data, "http://127.0.0.1:9999/announce", piece_length=16384, name="ext_hs.bin")

    with MockPeer(
        t["info_hash"],
        file_data=data,
        piece_length=16384,
        raw_info_bytes=t["raw_info"],
        support_extensions=True,
        ut_metadata_id=23,
    ) as peer:
        with MockTracker([(peer.host, peer.port)]) as tracker:
            link = make_magnet(t["info_hash_hex"], tracker_url=tracker.url, name="ext_hs.bin")
            res = run_program("magnet_handshake", link)
            expect_eq(res.returncode, 0, "exit code", res.logs)

            check(
                peer.wait_for(lambda: len(peer.ext_handshakes) >= 1),
                "Mock peer did not receive a BEP-10 extension handshake (msg id 20, ext id 0).",
                res.logs,
            )
            ext_dict = peer.ext_handshakes[0]
            m_dict = ext_dict.get(b"m")
            check(isinstance(m_dict, dict), f"Extension handshake missing 'm' dict: {ext_dict!r}", res.logs)
            ut_id = m_dict.get(b"ut_metadata")
            check(
                isinstance(ut_id, int) and ut_id > 0,
                f"Expected positive integer 'm.ut_metadata' in extension handshake, got {ut_id!r}.",
                res.logs,
            )
