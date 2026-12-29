"""Stage 19 — Download the whole file from a magnet link."""
import tempfile
from pathlib import Path

from harness import check, expect_eq, run_program
from bt_helpers import (
    MockPeer,
    MockTracker,
    deterministic_bytes,
    make_magnet,
    make_torrent,
)


def test_magnet_download_whole_file():
    piece_length = 32768
    data = deterministic_bytes(piece_length * 3 + 9876, seed=19)
    t = make_torrent(data, "http://127.0.0.1:9999/announce", piece_length=piece_length, name="mag_whole.bin")

    with MockPeer(
        t["info_hash"],
        file_data=data,
        piece_length=piece_length,
        raw_info_bytes=t["raw_info"],
        support_extensions=True,
        ut_metadata_id=29,
    ) as peer:
        with MockTracker([(peer.host, peer.port)]) as tracker:
            link = make_magnet(t["info_hash_hex"], tracker_url=tracker.url, name="mag_whole.bin")
            with tempfile.TemporaryDirectory() as tmp:
                out_path = Path(tmp) / "full.bin"
                res = run_program("magnet_download", "-o", str(out_path), link)
                expect_eq(res.returncode, 0, "exit code", res.logs)
                check(out_path.is_file(), f"Output file {out_path} was not created.", res.logs)
                expect_eq(out_path.read_bytes(), data, "downloaded file contents", res.logs)
