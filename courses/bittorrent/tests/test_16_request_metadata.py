"""Stage 16 — Send a BEP-9 metadata request using the peer's ut_metadata ID."""
from harness import check, expect_eq, run_program
from bt_helpers import (
    MockPeer,
    MockTracker,
    deterministic_bytes,
    make_magnet,
    make_torrent,
)


def test_request_metadata():
    data = deterministic_bytes(32768, seed=16)
    peer_ut_id = 19
    t = make_torrent(data, "http://127.0.0.1:9999/announce", piece_length=16384, name="req_meta.bin")

    with MockPeer(
        t["info_hash"],
        file_data=data,
        piece_length=16384,
        raw_info_bytes=t["raw_info"],
        support_extensions=True,
        ut_metadata_id=peer_ut_id,
    ) as peer:
        with MockTracker([(peer.host, peer.port)]) as tracker:
            link = make_magnet(t["info_hash_hex"], tracker_url=tracker.url, name="req_meta.bin")
            res = run_program("magnet_info", link)
            expect_eq(res.returncode, 0, "exit code", res.logs)

            check(
                peer.wait_for(lambda: len(peer.metadata_requests) >= 1),
                f"Mock peer did not receive a BEP-9 metadata request on ext_id={peer_ut_id}.",
                res.logs,
            )
            req = peer.metadata_requests[0]
            expect_eq(req["ext_id"], peer_ut_id, "metadata request extension message ID", res.logs)
            expect_eq(req["dict"].get(b"msg_type"), 0, "metadata request msg_type", res.logs)
            expect_eq(req["dict"].get(b"piece"), 0, "metadata request piece index", res.logs)
