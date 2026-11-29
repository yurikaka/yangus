#!/usr/bin/env python3
"""Cold-read save 1 from an isolated copy, then capture a PCSX2 screenshot."""
import argparse
import shutil
import subprocess
import time
from pathlib import Path
import run_opening_verify as base


def main():
    p = argparse.ArgumentParser()
    p.add_argument('iso', type=Path)
    p.add_argument('outdir', type=Path)
    p.add_argument('--config-template', type=Path, required=True)
    args = p.parse_args()
    out = args.outdir.resolve()
    out.mkdir(parents=True, exist_ok=False)
    base.DISPLAY = ':96'
    base.CONFIG_ROOT = out / 'config'
    shutil.copytree(args.config_template, base.CONFIG_ROOT)
    ini = base.CONFIG_ROOT / 'PCSX2/inis/PCSX2.ini'
    config = ini.read_text(encoding='utf-8').replace('Backend = Cubeb', 'Backend = Null')
    ini.write_text(config, encoding='utf-8')
    env = base.emu_env()
    env['PULSE_SERVER'] = '127.0.0.1:9'
    xvfb = subprocess.Popen([str(base.XVFB), base.DISPLAY, '-screen', '0', '1024x768x24',
                             '-nolisten', 'tcp', '-ac'], env=base.base_env(),
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pcsx = None
    try:
        time.sleep(2)
        log = (out / 'process.log').open('w')
        pcsx = subprocess.Popen([str(base.PCSX2), '-batch', '-fastboot', '--', str(args.iso.resolve())],
                                env=env, stdout=log, stderr=subprocess.STDOUT)
        time.sleep(65)
        win = base.find_window(env)
        if not win:
            raise RuntimeError('PCSX2 window not found')
        listing = base.run([str(base.XDOTOOL), 'search', '--onlyvisible', '--name', '.'], env)
        ids = [v for v in listing.stdout.splitlines() if v.strip()]
        names = [(v, base.run([str(base.XDOTOOL), 'getwindowname', v], env).stdout.strip()) for v in ids]
        (out / 'windows.txt').write_text(repr(names) + '\n', encoding='utf-8')
        games = [v for v, name in names if 'Yangus' in name or 'ヤンガス' in name]
        if games:
            win = games[-1]
        base.capture(env, out, '00_boot')
        # Skip opening movie, open title menu, select continue/book 1.
        base.send_key(env, win, 'Return')
        for _ in range(10):
            time.sleep(2)
            base.send_key(env, win, 'k')
        time.sleep(10)
        base.capture(env, out, '00_title')
        listing = base.run([str(base.XDOTOOL), 'search', '--onlyvisible', '--name', '.'], env)
        names = [(v, base.run([str(base.XDOTOOL), 'getwindowname', v], env).stdout.strip())
                 for v in listing.stdout.splitlines() if v.strip()]
        (out / 'title-windows.txt').write_text(repr(names) + '\n', encoding='utf-8')
        games = [v for v, name in names if 'Yangus' in name or 'ヤンガス' in name]
        if games:
            win = games[-1]
        base.send_key(env, win, 'Return')
        time.sleep(3)
        for i in range(3):
            base.send_key(env, win, 'l')
            time.sleep(3)
            base.capture(env, out, f'0{i+1}_confirm')
        base.send_key(env, win, 'Return')
        time.sleep(4)
        base.capture(env, out, '04_menu')
        for i in range(3):
            base.send_key(env, win, 'l')
            time.sleep(3)
            base.capture(env, out, f'05_read{i}')
        time.sleep(10)
        base.capture(env, out, '06_result')
    finally:
        if pcsx:
            pcsx.terminate()
            try:
                pcsx.wait(timeout=8)
            except subprocess.TimeoutExpired:
                pcsx.kill()
                pcsx.wait()
        xvfb.terminate()
        xvfb.wait(timeout=8)


if __name__ == '__main__':
    main()
