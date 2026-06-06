#!/usr/bin/env python3
"""
Convert MP4 videos into pre-rendered ANSI-colored ASCII frame files (.frames).

Each .frames file contains all frames as ANSI escape-coded strings that can be
played back in any terminal with play_animation.py — no dependencies needed at
playback time.

Uses 256-color ANSI with filled Unicode block characters for a pixel-art look.
Based on the rendering approach from https://github.com/joelibaceta/video-to-ascii.
"""

import argparse
import os
import sys
import colorsys

import cv2
from xtermcolor import colorize

CHARS_FILLED = [" ", "░", "▒", "▓", "█"]
FRAME_SEPARATOR = "\x00FRAME\x00"


def rgb_to_ansi(r, g, b):
    """Convert RGB to 256-color ANSI index."""
    r, g, b = int(r), int(g), int(b)
    if r == g and g == b:
        if r < 8:
            return 16
        if r > 248:
            return 230
        return int(round(((r - 8) / 247) * 24) + 232)
    to_ansi = lambda a: int(round(a / 51.0))
    return 16 + (36 * to_ansi(r)) + (6 * to_ansi(g)) + to_ansi(b)


def increase_saturation(r, g, b):
    """Boost saturation for more vivid terminal colors."""
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    s = min(s + 0.3, 1.0)
    return colorsys.hsv_to_rgb(h, s, v)


def brightness(r, g, b):
    return 0.267 * r + 0.642 * g + 0.091 * b


def pixel_to_ascii(pixel):
    """Convert a BGR pixel to a 2-char colored ASCII string."""
    bgr = tuple(float(x) for x in pixel[:3])
    rgb = tuple(reversed(bgr))
    bright = brightness(*rgb)
    rgb_sat = increase_saturation(*rgb)
    idx = int((len(CHARS_FILLED) - 1) * bright / 255)
    char = CHARS_FILLED[idx]
    ansi_color = rgb_to_ansi(*rgb_sat)
    return str(colorize(char * 2, ansi=ansi_color))


def frame_to_ansi(frame, max_cols):
    """Convert an OpenCV frame to an ANSI string."""
    h, w = frame.shape[:2]
    printing_width = min(max_cols // 2, w)
    lines = []
    for j in range(h):
        line = ""
        for i in range(printing_width):
            line += pixel_to_ascii(frame[j][i])
        lines.append(line)
    return "\n".join(lines)


def build_frames_file(mp4_path, output_path, rows, cols, fps, crop):
    cap = cv2.VideoCapture(mp4_path)
    if not cap.isOpened():
        print(f"  ERROR: Cannot open {mp4_path}")
        return

    v_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    v_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    v_fps = cap.get(cv2.CAP_PROP_FPS) or 24
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    cl, cr, ct, cb = crop
    crop_w = v_width - cl - cr
    crop_h = v_height - ct - cb

    if crop_w <= 0 or crop_h <= 0:
        print(f"  ERROR: Crop values exceed video dimensions ({v_width}x{v_height})")
        return

    reduction = float(rows) / crop_h * 100
    new_w = int(crop_w * reduction / 100)
    new_h = int(crop_h * reduction / 100)
    frame_step = max(1, round(v_fps / fps))

    print(f"  Source: {v_width}x{v_height} @ {v_fps:.0f}fps, {total} frames")
    if any(c > 0 for c in crop):
        print(f"  Crop: {crop_w}x{crop_h} (L{cl} R{cr} T{ct} B{cb})")
    print(f"  Output: {new_w}x{new_h} cells, every {frame_step}th frame -> ~{fps}fps")

    ansi_frames = []
    frame_idx = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret or frame is None:
            break
        if frame_idx % frame_step == 0:
            if any(c > 0 for c in crop):
                frame = frame[ct : ct + crop_h, cl : cl + crop_w]
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
            ansi_frames.append(frame_to_ansi(resized, cols))
            if len(ansi_frames) % 20 == 0:
                print(f"    {len(ansi_frames)} frames rendered...")
        frame_idx += 1
    cap.release()

    with open(output_path, "w") as f:
        f.write(f"FPS={fps}\n")
        f.write(f"ROWS={new_h}\n")
        f.write(f"COLS={cols}\n")
        f.write(FRAME_SEPARATOR)
        f.write(FRAME_SEPARATOR.join(ansi_frames))

    size_kb = os.path.getsize(output_path) / 1024
    print(f"  -> {output_path} ({size_kb:.0f} KB, {len(ansi_frames)} frames)")


def parse_crop(value):
    """Parse crop string: 'L,R,T,B' or 'all' or 'LR,TB'."""
    parts = [int(x) for x in value.split(",")]
    if len(parts) == 1:
        return (parts[0], parts[0], parts[0], parts[0])
    elif len(parts) == 2:
        return (parts[0], parts[0], parts[1], parts[1])
    elif len(parts) == 4:
        return tuple(parts)
    else:
        raise argparse.ArgumentTypeError("Crop must be 1, 2, or 4 comma-separated values")


def main():
    parser = argparse.ArgumentParser(
        description="Convert MP4 videos to terminal ASCII art animation files (.frames)",
        epilog="Examples:\n"
               "  mp4-to-ascii-build video.mp4\n"
               "  mp4-to-ascii-build video.mp4 --crop 270,270,25,25\n"
               "  mp4-to-ascii-build video.mp4 --rows 30 --fps 10\n"
               "  mp4-to-ascii-build *.mp4 -o output_dir/\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("files", nargs="*", help="MP4 files to convert (default: all .mp4 in cwd)")
    parser.add_argument("--rows", type=int, default=45, help="Terminal rows for output (default: 45)")
    parser.add_argument("--cols", type=int, default=160, help="Terminal columns for output (default: 160, each cell=2 chars)")
    parser.add_argument("--fps", type=int, default=12, help="Target frames per second (default: 12)")
    parser.add_argument("--crop", type=parse_crop, default=(0, 0, 0, 0),
                        help="Pixels to crop: L,R,T,B or LR,TB or ALL (default: 0)")
    parser.add_argument("-o", "--output-dir", type=str, default=".",
                        help="Output directory for .frames files (default: cwd)")
    args = parser.parse_args()

    mp4_files = args.files or sorted(f for f in os.listdir(".") if f.endswith(".mp4"))
    if not mp4_files:
        print("No MP4 files found. Pass file paths or run from a directory with .mp4 files.")
        sys.exit(1)

    os.makedirs(args.output_dir, exist_ok=True)

    for mp4 in mp4_files:
        base = os.path.splitext(os.path.basename(mp4))[0]
        output = os.path.join(args.output_dir, f"{base}.frames")
        print(f"\n{'=' * 60}")
        print(f"Processing: {mp4}")
        build_frames_file(mp4, output, args.rows, args.cols, args.fps, args.crop)

    print("\nDone! Play with: mp4-to-ascii-play <file.frames>")


if __name__ == "__main__":
    main()
