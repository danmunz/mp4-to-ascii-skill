---
name: mp4-to-ascii
description: >-
  Convert MP4 video files into colored ASCII art animations that play live in the
  terminal. Use when the user wants to convert a video to ASCII art, create terminal
  animations from video, or play ASCII animations. Handles the full pipeline: probing
  video dimensions, previewing, building pre-rendered frame files, and playing them back.
---

# MP4-to-ASCII Skill

Convert MP4 videos into terminal ASCII art animations using colored Unicode block
characters (░▒▓█) with 256-color ANSI. Produces `.frames` files that can be played
back in any terminal with zero dependencies.

Supports MP4, MOV, AVI, WEBM, MKV, M4V, and other formats OpenCV can read.

## Tools

This skill's scripts live in `~/projects/mp4-to-ascii-skill/`.

### Probing video dimensions

Check a video's dimensions and get crop suggestions before building:

```bash
cd ~/projects/mp4-to-ascii-skill
uv run python -m mp4_to_ascii.build_frames <video> --probe
```

### Previewing

Render a single frame to test crop/size settings before the full build:

```bash
cd ~/projects/mp4-to-ascii-skill
uv run python -m mp4_to_ascii.build_frames <video> --preview --crop L,R,T,B
```

### Building frames

Convert a video to a `.frames` file:

```bash
cd ~/projects/mp4-to-ascii-skill
uv run python -m mp4_to_ascii.build_frames <video> [options]
```

Options:
- `--rows N` — terminal rows (default: 45)
- `--cols N` — terminal columns (default: 160; each cell = 2 chars, so 80 cells)
- `--fps N` — target FPS (default: 12)
- `--crop L,R,T,B` — crop pixels from each edge before rendering (zoom effect)
- `-o DIR` — output directory (default: same directory as input file)
- `--preview` — render one frame and display it instead of building the full file
- `--probe` — print video dimensions and crop suggestions, then exit

### Playing animations

Play a `.frames` file in the terminal:

```bash
cd ~/projects/mp4-to-ascii-skill
uv run python -m mp4_to_ascii.play_animation <file.frames> [--once]
```

The player uses the terminal's alternate screen buffer so it won't pollute scrollback.
It responds to SIGTERM/SIGINT for clean shutdown.

### As a background animation

```bash
cd ~/projects/mp4-to-ascii-skill
uv run python -m mp4_to_ascii.play_animation animation.frames &
ANIM_PID=$!
# ... do work ...
kill $ANIM_PID
```

## Workflow

1. User provides a video file path
2. **Probe** the video with `--probe` to see dimensions and get crop suggestions
3. **Preview** with `--preview` (and optional `--crop`) to test the look with a single frame
4. **Build** the full `.frames` file once the settings look good
5. **Play** with `play_animation`

## Tips

- Always probe first — the crop suggestions save guesswork
- Preview before building — rendering 120 frames takes a minute, preview is instant
- Cropping before rendering effectively zooms in, giving more detail on the subject
- The `--crop` flag accepts 1 value (all sides), 2 values (LR,TB), or 4 values (L,R,T,B)
- Lower `--fps` (8-10) reduces file size; higher (15-24) is smoother
- The `.frames` files are self-contained text — the player needs only Python stdlib
- Output looks best on dark terminal backgrounds
- The `.frames` file is saved next to the input video by default
