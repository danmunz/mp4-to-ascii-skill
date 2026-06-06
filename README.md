# mp4-to-ascii

Convert MP4 videos into colored ASCII art animations that play live in the terminal.

Uses Unicode block characters (`░▒▓█`) with 256-color ANSI to produce a pixel-art
look. Rendering is based on the approach from
[video-to-ascii](https://github.com/joelibaceta/video-to-ascii).

## Quick start

```bash
# Build a .frames file from an MP4
uv run python -m mp4_to_ascii.build_frames video.mp4

# Play it
uv run python -m mp4_to_ascii.play_animation video.frames
```

## Installation

Requires Python 3.10+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone <this-repo> ~/projects/mp4-to-ascii-skill
cd ~/projects/mp4-to-ascii-skill
uv sync
```

Or install as a tool:

```bash
uv tool install .
mp4-to-ascii-build video.mp4
mp4-to-ascii-play video.frames
```

## Usage

### Building frames

```bash
# Basic conversion
uv run python -m mp4_to_ascii.build_frames video.mp4

# Crop to zoom in (left, right, top, bottom pixels)
uv run python -m mp4_to_ascii.build_frames video.mp4 --crop 270,270,25,25

# Custom size and FPS
uv run python -m mp4_to_ascii.build_frames video.mp4 --rows 30 --fps 10

# Batch convert all MP4s in current directory
uv run python -m mp4_to_ascii.build_frames

# Output to a specific directory
uv run python -m mp4_to_ascii.build_frames video.mp4 -o ./output/
```

### Playing animations

```bash
# Loop forever (Ctrl+C to stop)
uv run python -m mp4_to_ascii.play_animation video.frames

# Play once
uv run python -m mp4_to_ascii.play_animation video.frames --once
```

### Background playback

The player is designed to run as a background process:

```bash
uv run python -m mp4_to_ascii.play_animation video.frames &
ANIM_PID=$!

# ... do other work ...

kill $ANIM_PID   # clean shutdown, restores terminal
```

## How it works

1. **Build**: OpenCV reads each video frame, optionally crops it, resizes to fit the
   terminal grid, then converts each pixel to a colored Unicode block character using
   256-color ANSI codes. All frames are serialized into a single `.frames` text file.

2. **Play**: The player reads the `.frames` file, switches to the terminal's alternate
   screen buffer, and renders frames at the specified FPS using cursor-home positioning.
   No dependencies beyond Python's standard library.

## Options reference

### build_frames

| Flag | Default | Description |
|------|---------|-------------|
| `--rows` | 45 | Terminal rows for output |
| `--cols` | 160 | Terminal columns (2 chars per cell = 80 cells) |
| `--fps` | 12 | Target frames per second |
| `--crop` | 0 | Pixels to crop: `ALL`, `LR,TB`, or `L,R,T,B` |
| `-o` | `.` | Output directory |

### play_animation

| Flag | Default | Description |
|------|---------|-------------|
| `--once` | false | Play once instead of looping |

## Credits

Pixel-to-ASCII rendering approach adapted from
[video-to-ascii](https://github.com/joelibaceta/video-to-ascii) by Joel Ibaceta (MIT).
