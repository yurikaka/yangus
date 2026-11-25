#!/usr/bin/env python3
"""Send named key presses to an X11 window through XTest.

This is a small local test harness for PCSX2 runs in WSL/X11 environments where
xdotool is unavailable. It focuses the requested window, sends key press and
release events, and exits. It does not read or modify emulator memory.
"""
import argparse
import ctypes
import time

X11 = ctypes.CDLL("libX11.so.6")
XTST = ctypes.CDLL("libXtst.so.6")

X11.XOpenDisplay.argtypes = [ctypes.c_char_p]
X11.XOpenDisplay.restype = ctypes.c_void_p
X11.XCloseDisplay.argtypes = [ctypes.c_void_p]
X11.XStringToKeysym.argtypes = [ctypes.c_char_p]
X11.XStringToKeysym.restype = ctypes.c_ulong
X11.XKeysymToKeycode.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
X11.XKeysymToKeycode.restype = ctypes.c_uint
X11.XRaiseWindow.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
X11.XSetInputFocus.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
X11.XFlush.argtypes = [ctypes.c_void_p]
X11.XSync.argtypes = [ctypes.c_void_p, ctypes.c_int]
XTST.XTestFakeKeyEvent.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_int, ctypes.c_ulong]

REVERT_TO_PARENT = 2
CURRENT_TIME = 0


def keycode(display, name):
    keysym = X11.XStringToKeysym(name.encode("ascii"))
    if keysym == 0:
        raise ValueError(f"unknown X11 key name: {name}")
    code = X11.XKeysymToKeycode(display, keysym)
    if code == 0:
        raise ValueError(f"X11 key has no keycode: {name}")
    return code


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("window", help="X11 window ID, decimal or 0x hexadecimal")
    parser.add_argument("keys", nargs="+", help="X11 key names such as F8, Return, K, Up")
    parser.add_argument("--delay", type=float, default=0.12, help="seconds between press and release")
    parser.add_argument("--interval", type=float, default=0.25, help="seconds between key presses")
    args = parser.parse_args()
    if args.delay < 0 or args.interval < 0:
        raise ValueError("delay and interval must be non-negative")
    window = int(args.window, 0)

    display = X11.XOpenDisplay(None)
    if not display:
        raise RuntimeError("cannot open X11 display")
    try:
        X11.XRaiseWindow(display, window)
        X11.XSetInputFocus(display, window, REVERT_TO_PARENT, CURRENT_TIME)
        X11.XSync(display, 0)
        time.sleep(0.1)
        for name in args.keys:
            code = keycode(display, name)
            XTST.XTestFakeKeyEvent(display, code, 1, CURRENT_TIME)
            X11.XFlush(display)
            time.sleep(args.delay)
            XTST.XTestFakeKeyEvent(display, code, 0, CURRENT_TIME)
            X11.XFlush(display)
            time.sleep(args.interval)
        X11.XSync(display, 0)
    finally:
        X11.XCloseDisplay(display)


if __name__ == "__main__":
    main()
