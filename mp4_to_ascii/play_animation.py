#!/usr/bin/env python3
"""
Terminal animation player for .frames files.

Plays pre-rendered ANSI-colored ASCII art in a loop using the terminal's alternate
screen buffer. No dependencies beyond the Python standard library.

Usage:
    mp4-to-ascii-play animation.frames         # loop forever
    mp4-to-ascii-play animation.frames --once   # play once

As a background process:
    mp4-to-ascii-play animation.frames &
    ANIM_PID=$!
    # ... do work ...
    kill $ANIM_PID
"""

import argparse
import os
import signal
import sys
import time

FRAME_SEPARATOR = "\x00FRAME\x00"


def load_frames(path):
    with open(path, "r") as f:
        content = f.read()

    parts = content.split(FRAME_SEPARATOR)

    header = parts[0]
    fps = 12
    rows = 40
    for line in header.strip().split("\n"):
        if line.startswith("FPS="):
            fps = int(line.split("=")[1])
        elif line.startswith("ROWS="):
            rows = int(line.split("=")[1])

    frames = parts[1:]
    return frames, fps, rows


def enter_alt_screen():
    """Switch to alternate screen buffer so animation doesn't pollute scrollback."""
    sys.stdout.write("\033[?1049h")
    sys.stdout.write("\033[2J")     # clear the alt screen
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()


def leave_alt_screen():
    """Restore main screen buffer and cursor."""
    sys.stdout.write("\033[?25h")
    sys.stdout.write("\033[0m")
    sys.stdout.write("\033[?1049l")
    sys.stdout.flush()


def cleanup(*_):
    leave_alt_screen()
    sys.exit(0)


def play(frames_path, loop=True):
    frames, fps, rows = load_frames(frames_path)
    if not frames:
        print("No frames found.")
        sys.exit(1)

    delay = 1.0 / fps

    signal.signal(signal.SIGTERM, cleanup)
    signal.signal(signal.SIGINT, cleanup)

    enter_alt_screen()

    try:
        while True:
            for frame in frames:
                sys.stdout.write("\033[H")
                sys.stdout.write(frame)
                sys.stdout.flush()
                time.sleep(delay)
            if not loop:
                break
    finally:
        leave_alt_screen()


def main():
    parser = argparse.ArgumentParser(
        description="Play .frames ASCII art animations in the terminal",
    )
    parser.add_argument("file", help="Path to a .frames file")
    parser.add_argument("--once", action="store_true", help="Play once instead of looping")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"File not found: {args.file}")
        sys.exit(1)

    play(args.file, loop=not args.once)


if __name__ == "__main__":
    main()
