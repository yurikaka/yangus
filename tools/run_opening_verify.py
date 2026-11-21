#!/usr/bin/env python3
"""Cold-boot verification of a Yangus translation ISO in PCSX2.

Follows the approach documented in pcsx2_local_testing.md: an isolated Xvfb
display, xdotool keyboard input (hold ~0.3s), and xwd root-window captures
converted to PNG with Pillow. This script only automates a fixed input
sequence and screenshots; it does not inspect emulator memory.

Usage:
    python3 tools/run_opening_verify.py <iso-path> <outdir> [--watch-prologue]
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("/home/yurikaka/dev/yangus")
DQ8_EMU = Path("/home/yurikaka/dev/dq8/build/emu/usr")
XVFB = DQ8_EMU / "bin/Xvfb-local"
XDOTOOL = DQ8_EMU / "bin/xdotool"
XWD = DQ8_EMU / "bin/xwd"
EMU_LIBS = DQ8_EMU / "lib/x86_64-linux-gnu"
PCSX2 = ROOT / "build/squashfs-root/usr/bin/pcsx2-qt"
PCSX2_LIBS = ROOT / "build/squashfs-root/usr/lib"
CONFIG_ROOT = ROOT / "build/pcsx2"
DISPLAY = ":97"

LD_PATH = ":".join([
    str(PCSX2_LIBS),
    str(EMU_LIBS),
    str(EMU_LIBS / "libproxy"),
])


def base_env():
    return {
        "PATH": "/usr/bin:/bin",
        "HOME": str(Path.home()),
        "DISPLAY": DISPLAY,
        "LD_LIBRARY_PATH": LD_PATH,
    }


def emu_env():
    env = base_env()
    env["QT_QPA_PLATFORM"] = "xcb"
    env["XDG_CONFIG_HOME"] = str(CONFIG_ROOT)
    return env


def run(cmd, env, **kwargs):
    return subprocess.run(cmd, env=env, capture_output=True, text=True, **kwargs)


def find_window(env):
    """Return the PCSX2 window ID on the Xvfb display, or None."""
    out = run([str(XDOTOOL), "search", "--onlyvisible", "--name", "."], env)
    if out.returncode != 0:
        return None
    candidates = [line.strip() for line in out.stdout.splitlines() if line.strip()]
    for win in candidates:
        name = run([str(XDOTOOL), "getwindowname", win], env).stdout.strip()
        if "PCSX2" in name or "Yangus" in name or "pcsx2" in name.lower():
            return win
    return candidates[-1] if candidates else None


def send_key(env, window, key, hold=0.3):
    run([str(XDOTOOL), "windowfocus", window], env)
    run([str(XDOTOOL), "keydown", key], env)
    time.sleep(hold)
    run([str(XDOTOOL), "keyup", key], env)


def capture(env, outdir, name):
    # Pillow's XWD plugin rejects these dumps, so parse the header manually.
    # XWD fields are big-endian u32: header_size, version, format, depth,
    # width, height, ... ncolors at offset 76. Pixel data (ZPixmap, 32bpp
    # BGRX on this display) starts at header_size + ncolors * 12.
    import struct
    from PIL import Image

    xwd_path = outdir / f"{name}.xwd"
    with open(xwd_path, "wb") as fh:
        subprocess.run([str(XWD), "-root", "-silent"], env=env, stdout=fh, check=True)
    raw = xwd_path.read_bytes()
    header_size, _version, _fmt, _depth, width, height = struct.unpack(">6I", raw[:24])
    ncolors = struct.unpack(">I", raw[76:80])[0]
    pixels = raw[header_size + ncolors * 12:]
    img = Image.frombytes("RGB", (width, height), pixels, "raw", "BGRX")
    img.save(outdir / f"{name}.png")
    xwd_path.unlink()
    return outdir / f"{name}.png"


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    watch = len(sys.argv) == 4 and sys.argv[3] == "--watch-prologue"
    iso = Path(sys.argv[1]).resolve()
    outdir = Path(sys.argv[2]).resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    log = {"iso": str(iso), "steps": []}

    xvfb = subprocess.Popen(
        [str(XVFB), DISPLAY, "-screen", "0", "1024x768x24", "-nolisten", "tcp", "-ac"],
        env=base_env(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pcsx2 = None
    try:
        time.sleep(2)
        pcsx2 = subprocess.Popen(
            [str(PCSX2), "-batch", "-fastboot", "--", str(iso)],
            env=emu_env(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        env = emu_env()
        time.sleep(35)
        shot = capture(env, outdir, "01_boot")
        log["steps"].append({"t": 35, "action": "capture", "file": shot.name})

        window = find_window(env)
        log["window"] = window
        if not window:
            raise RuntimeError("no visible PCSX2 window found")

        # Title screen: Start to enter, then Cross to confirm a new game.
        send_key(env, window, "Return")
        time.sleep(4)
        log["steps"].append({"t": 39, "action": "key", "key": "Return"})
        shot = capture(env, outdir, "02_after_start")
        log["steps"].append({"action": "capture", "file": shot.name})

        send_key(env, window, "k")
        time.sleep(4)
        log["steps"].append({"action": "key", "key": "k"})
        shot = capture(env, outdir, "03_after_cross")
        log["steps"].append({"action": "capture", "file": shot.name})

        # Phase 1: skip the intro movie with Cross presses. The title screen
        # only responds to Start and returns to the attract loop after ~20s
        # idle, so this phase must not overshoot much past the movie end.
        for i in range(1, 29):
            send_key(env, window, "k")
            time.sleep(3)
            log["steps"].append({"action": "key", "key": "k", "phase": "movie", "step": i})
            if i % 4 == 0:
                shot = capture(env, outdir, f"movie_{i:02d}")
                log["steps"].append({"action": "capture", "file": shot.name})

        # Phase 2: Start on the title screen, then Cross to confirm.
        send_key(env, window, "Return")
        time.sleep(4)
        log["steps"].append({"action": "key", "key": "Return", "phase": "title"})
        shot = capture(env, outdir, "title_after_start")
        log["steps"].append({"action": "capture", "file": shot.name})

        if watch:
            # Prologue is an auto-playing subtitled video: capture on a timer
            # without pressing buttons so the subtitles are not skipped.
            for i in range(1, 27):
                time.sleep(3)
                shot = capture(env, outdir, f"prologue_{i:02d}")
                log["steps"].append({"action": "capture", "file": shot.name, "phase": "prologue"})
            with open(outdir / "verify_log.json", "w", encoding="utf-8") as fh:
                json.dump(log, fh, ensure_ascii=False, indent=2)
            print(f"done; screenshots in {outdir}")
            return

        # Phase 3: advance the opening event dialogue.
        for i in range(1, 31):
            send_key(env, window, "k")
            time.sleep(3)
            log["steps"].append({"action": "key", "key": "k", "phase": "dialogue", "step": i})
            shot = capture(env, outdir, f"dialog_{i:02d}")
            log["steps"].append({"action": "capture", "file": shot.name})
    finally:
        if pcsx2 is not None:
            pcsx2.terminate()
            try:
                pcsx2.wait(timeout=10)
            except subprocess.TimeoutExpired:
                pcsx2.kill()
        xvfb.terminate()
        try:
            xvfb.wait(timeout=5)
        except subprocess.TimeoutExpired:
            xvfb.kill()
        with open(outdir / "verify_log.json", "w", encoding="utf-8") as fh:
            json.dump(log, fh, ensure_ascii=False, indent=2)
    print(f"done; screenshots in {outdir}")


if __name__ == "__main__":
    main()
