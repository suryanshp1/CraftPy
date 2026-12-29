"""Stage 4 — Filesystem isolation: run inside a temporary rootfs snapshot."""
import json
import os
import platform
import sys
import tempfile
from pathlib import Path

from harness import check, expect_eq, run_program


def test_runs_in_isolated_temp_rootfs_copy():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        image_dir = base / "image"
        host_cwd = base / "host"
        image_dir.mkdir()
        host_cwd.mkdir()

        (image_dir / "marker.txt").write_text("inside-container-rootfs", encoding="utf-8")
        (host_cwd / "marker.txt").write_text("host-directory-value", encoding="utf-8")

        probe = (
            "import json, os; from pathlib import Path; "
            "val = Path('marker.txt').read_text(encoding='utf-8'); "
            "Path('marker.txt').write_text('mutated-in-container', encoding='utf-8'); "
            "Path('ephemeral.txt').write_text('only-in-container', encoding='utf-8'); "
            "print(json.dumps({"
            "'marker': val, "
            "'cwd': os.getcwd(), "
            "'byo_rootfs': os.environ.get('BYO_ROOTFS', ''), "
            "'chroot_mode': os.environ.get('BYO_CHROOT_MODE', '')"
            "}))"
        )

        res = run_program("run", str(image_dir), sys.executable, "-c", probe, cwd=host_cwd)
        expect_eq(res.returncode, 0, "exit code of `run <image_dir>`", res.logs)

        info = json.loads(res.stdout)
        expect_eq(info["marker"], "inside-container-rootfs", "marker.txt read inside container", res.logs)
        check(bool(info["byo_rootfs"]), "Expected BYO_ROOTFS env var to be set inside the container.", res.logs)
        check(
            Path(info["byo_rootfs"]).resolve() != image_dir.resolve(),
            "BYO_ROOTFS must point to a temporary copy, not the source image directory.",
            res.logs,
        )
        check(
            Path(info["byo_rootfs"]).resolve() != host_cwd.resolve(),
            "BYO_ROOTFS must be distinct from the caller's working directory.",
            res.logs,
        )
        expect_eq(
            Path(info["cwd"]).resolve(),
            Path(info["byo_rootfs"]).resolve(),
            "container working directory vs BYO_ROOTFS",
            res.logs,
        )

        # Mutations inside the container must NOT leak to the source image or host cwd.
        expect_eq(
            (image_dir / "marker.txt").read_text(encoding="utf-8"),
            "inside-container-rootfs",
            "source image marker.txt must stay unmodified",
            res.logs,
        )
        expect_eq(
            (host_cwd / "marker.txt").read_text(encoding="utf-8"),
            "host-directory-value",
            "host cwd marker.txt must stay unmodified",
            res.logs,
        )
        check(
            not (image_dir / "ephemeral.txt").exists(),
            "Files created inside the container must not appear in the source image directory.",
            res.logs,
        )
        check(
            not (host_cwd / "ephemeral.txt").exists(),
            "Files created inside the container must not appear in the host cwd.",
            res.logs,
        )
        # On non-kernel modes, the temp rootfs directory must be cleaned up on exit.
        if info["chroot_mode"] != "kernel":
            check(
                not Path(info["byo_rootfs"]).exists(),
                f"Expected temporary rootfs {info['byo_rootfs']} to be cleaned up after exit.",
                res.logs,
            )


def test_executes_script_inside_rootfs_and_reports_honest_chroot_mode():
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as tmp:
        image_dir = Path(tmp) / "image"
        image_dir.mkdir()
        (image_dir / "greeting.txt").write_text("hello from rootfs\n", encoding="utf-8")
        script = image_dir / "greet.sh"
        script.write_text("#!/bin/sh\ncat greeting.txt\n", encoding="utf-8")
        script.chmod(0o755)

        res = run_program("run", str(image_dir), "./greet.sh")
        expect_eq(res.returncode, 0, "exit code executing ./greet.sh inside rootfs", res.logs)
        expect_eq(res.stdout, "hello from rootfs\n", "output of ./greet.sh", res.logs)

        # Verify honest mode reporting when --chroot is passed.
        probe = "import os; print(os.environ.get('BYO_CHROOT_MODE', ''))"
        res_flag = run_program("run", "--chroot", str(image_dir), sys.executable, "-c", probe)
        expect_eq(res_flag.returncode, 0, "exit code with --chroot", res_flag.logs)
        mode = res_flag.stdout.strip()
        is_linux_root = platform.system() == "Linux" and hasattr(os, "geteuid") and os.geteuid() == 0
        if not is_linux_root:
            expect_eq(
                mode,
                "simulated",
                "BYO_CHROOT_MODE on non-root / non-Linux systems (must not fake kernel chroot)",
                res_flag.logs,
            )
        else:
            check(mode in ("kernel", "simulated"), f"Unexpected BYO_CHROOT_MODE: {mode!r}", res_flag.logs)
