# mp4-to-ascii

Convert MP4 videos into colored ASCII art animations that play live in the terminal.

Uses Unicode block characters (`░▒▓█`) with 256-color ANSI to produce a pixel-art
look. Rendering is based on the approach from
[video-to-ascii](https://github.com/joelibaceta/video-to-ascii).

Supports MP4, MOV, AVI, WEBM, MKV, M4V, and other formats OpenCV can read.

## Quick start

```bash
# Probe the video to see dimensions and get crop suggestions
uv run python -m mp4_to_ascii.build_frames video.mp4 --probe

# Preview a single frame to test settings (instant)
uv run python -m mp4_to_ascii.build_frames video.mp4 --preview --crop 270,270,25,25

# Build the full .frames file
uv run python -m mp4_to_ascii.build_frames video.mp4 --crop 270,270,25,25

# Play it
uv run python -m mp4_to_ascii.play_animation video.frames
```

## Installation

Requires Python 3.10+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/danmunz/mp4-to-ascii-skill.git
cd mp4-to-ascii-skill
uv sync
```

Or install as a tool:

```bash
uv tool install .
mp4-to-ascii-build video.mp4
mp4-to-ascii-play video.frames
```

## Usage

### Probing video dimensions

Check a video's dimensions and get crop suggestions before building:

```bash
uv run python -m mp4_to_ascii.build_frames video.mp4 --probe
```

Output:
```
  video.mp4
    Dimensions: 1280x720
    FPS: 24, Frames: 240, Duration: 10.0s
    Center crop suggestions:
      Light:  --crop 160,160,90,90  -> 960x540
      Medium: --crop 320,320,90,90  -> 640x540
      Heavy:  --crop 426,426,180,180  -> 428x360
```

### Previewing

Render a single frame to test crop/size settings instantly:

```bash
uv run python -m mp4_to_ascii.build_frames video.mp4 --preview
uv run python -m mp4_to_ascii.build_frames video.mp4 --preview --crop 270,270,25,25
uv run python -m mp4_to_ascii.build_frames video.mp4 --preview --crop 270,270,25,25 --rows 30
```

### Building frames

```bash
# Basic conversion
uv run python -m mp4_to_ascii.build_frames video.mp4

# Crop to zoom in (left, right, top, bottom pixels)
uv run python -m mp4_to_ascii.build_frames video.mp4 --crop 270,270,25,25

# Custom size and FPS
uv run python -m mp4_to_ascii.build_frames video.mp4 --rows 30 --fps 10

# Batch convert all videos in current directory
uv run python -m mp4_to_ascii.build_frames

# Output to a specific directory
uv run python -m mp4_to_ascii.build_frames video.mp4 -o ./output/
```

The `.frames` file is saved next to the input video by default.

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
| `-o` | input dir | Output directory |
| `--probe` | — | Print video dimensions and crop suggestions |
| `--preview` | — | Render one frame to test settings |

### play_animation

| Flag | Default | Description |
|------|---------|-------------|
| `--once` | false | Play once instead of looping |

## AI CLI skill

This repo includes skill definitions for multiple AI CLI agents:

| File | CLI |
|------|-----|
| `skill.md` | GitHub Copilot CLI |
| `CLAUDE.md` | Claude Code |
| `GEMINI.md` | Gemini CLI |

## Credits

Pixel-to-ASCII rendering approach adapted from
[video-to-ascii](https://github.com/joelibaceta/video-to-ascii) by Joel Ibaceta (MIT).
