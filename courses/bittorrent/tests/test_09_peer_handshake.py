"""Stage 9 — Perform the 68-byte BitTorrent peer handshake."""
import tempfile
from pathlib import Path

from harness import check, expect_eq, run_program
from bt_helpers import MockPeer, PSTR, deterministic_bytes, make_torrent, parse_kv_output


def test_peer_handshake():
    data = deterministic_bytes(16384, seed=9)
    peer_id = bytes.fromhex("0123456789abcdef0123456789abcdef00112233")
    t = make_torrent(data, "http://127.0.0.1:9999/announce", piece_length=16384, name="hs.bin")
    with MockPeer(t["info_hash"], peer_id=peer_id, file_data=data, support_extensions=False) as peer:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hs.torrent"
            path.write_bytes(t["torrent_bytes"])
            res = run_program("handshake", str(path), peer.addr)
            expect_eq(res.returncode, 0, "exit code", res.logs)
            kv = parse_kv_output(res.stdout, res.logs)
            expect_eq(kv.get("peer id"), peer_id.hex(), "Peer ID", res.logs)

            check(peer.wait_for(lambda: len(peer.handshakes) == 1), "Mock peer did not receive handshake.", res.logs)
            hs = peer.handshakes[0]
            expect_eq(hs["pstrlen"], 19, "handshake pstrlen", res.logs)
            expect_eq(hs["pstr"], PSTR, "handshake protocol string", res.logs)
            expect_eq(hs["info_hash"], t["info_hash"], "handshake info_hash", res.logs)
            expect_eq(len(hs["peer_id"]), 20, "handshake peer_id length", res.logs)
