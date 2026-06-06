# MP4-to-ASCII

Convert MP4 videos into terminal ASCII art animations using colored Unicode block
characters (░▒▓█) with 256-color ANSI. Produces `.frames` files that can be played
back in any terminal with zero dependencies.

## Commands

### Build frames from an MP4

```bash
cd ~/projects/mp4-to-ascii-skill
uv run python -m mp4_to_ascii.build_frames <video.mp4> [options]
```

Options:
- `--rows N` — terminal rows (default: 45)
- `--cols N` — terminal columns (default: 160; each cell = 2 chars, so 80 cells)
- `--fps N` — target FPS (default: 12)
- `--crop L,R,T,B` — crop pixels from each edge before rendering (zoom effect)
- `-o DIR` — output directory

### Play a .frames file

```bash
cd ~/projects/mp4-to-ascii-skill
uv run python -m mp4_to_ascii.play_animation <file.frames> [--once]
```

The player uses the terminal's alternate screen buffer so it won't pollute scrollback.
It responds to SIGTERM/SIGINT for clean shutdown.

### Background playback

```bash
cd ~/projects/mp4-to-ascii-skill
uv run python -m mp4_to_ascii.play_animation animation.frames &
ANIM_PID=$!
# ... do work ...
kill $ANIM_PID
```

## Workflow

1. User provides an MP4 file path
2. Ask if they want to crop/zoom (helps resolution on small subjects)
3. Build the `.frames` file with `build_frames`
4. Offer to play it with `play_animation`

## Tips

- Cropping before rendering effectively zooms in, giving more detail on the subject
- The `--crop` flag accepts 1 value (all sides), 2 values (LR,TB), or 4 values (L,R,T,B)
- Lower `--fps` (8-10) reduces file size; higher (15-24) is smoother
- The `.frames` files are self-contained text — the player needs only Python stdlib
- Output looks best on dark terminal backgrounds
