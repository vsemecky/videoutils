# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Setup

```bash
make venv              # creates venv/ and installs requirements.txt (make clean removes it, plain make = clean + venv)
source venv/bin/activate
# video/concat.py requires ffmpeg on PATH; video/functions.py uses moviepy's bundled binary (moviepy.config.FFMPEG_BINARY)
```

## Running the scripts

```bash
# Find duplicate files by name or content (stdlib only)
python duplicities.py [dir] [--by-content] [--ignore-case] [--json]

# Merge all PDFs in the current directory into ../<directory name>.pdf (needs PyPDF2)
python pdfconcat.py

# Extract interesting clips from a single video or directory
python video/autocut.py --input video.mp4 --output ./clips
python video/autocut.py --input ./videos --output ./clips --recursive

# Generate an M3U playlist (VLC start/stop times) from a folder, without exporting clips
python video/playlist.py --input ./videos --output ./playlist.m3u --recursive

# Concatenate clips in random or alphabetical order (no re-encoding, clips must share codec/resolution)
python video/concat.py --input ./clips --output ./output.mp4 [--sort random|alpha]

# Concatenate clips with transcoding to a uniform resolution/framerate
python video/concat.py --input ./clips --output ./output.mp4 --transcoding --resolution 1920x1080 --framerate 30

# Create a horizontally scrolling composite video from multiple clips
# scroll.py has hardcoded input/output paths — edit them directly before running
python video/scroll.py
```

## Architecture

The codebase is a collection of standalone CLI scripts. General utilities (`duplicities.py`, `pdfconcat.py`) are in the root; their UI strings and comments are in Czech. Video processing scripts built on **moviepy** and **ffmpeg** are in `video/`.

### Core module

**`video/functions.py`** — shared utilities imported by `autocut.py` and `playlist.py`:
- `get_interesting_video_parts()` — the main algorithm: extracts audio as a waveform, computes per-sample RMS, then uses a sliding-window cumulative sum to find the N loudest non-overlapping windows. Returns `(start, end)` tuples in seconds. The `buffer` param prevents selected windows from being too close together.
- `get_all_subfolders_recursive()` — folder walker used for recursive processing.
- `video_exts` — shared list of supported extensions.
- `negative_folder` — hardcoded path to a folder of rejected clips; clips already present there are skipped during export.

### Script responsibilities

| Script | Purpose |
|--------|---------|
| `duplicities.py` | Find duplicate files in a directory tree by name or by SHA-256 content (only files of equal size are hashed). |
| `pdfconcat.py` | Merge all PDFs in the current directory alphabetically into one file, saved to the parent directory. |
| `video/autocut.py` | Full pipeline: find interesting parts → export clips as `.mp4` files. Skips files that already have enough clips in output dir or exist in the negative folder. |
| `video/playlist.py` | Like `autocut.py` but instead of exporting `.mp4` clips, writes an `.m3u` playlist with `#EXTVLCOPT:start-time`/`stop-time` entries pointing at the source files. With `--recursive`, writes a playlist for every folder in the tree (`<parent>/<folder>.m3u`, root goes to `--output`) containing all videos in its subtree; each video is analyzed once. |
| `video/concat.py` | Sort (random or alpha) + concat clips via ffmpeg `-c copy` (lossless, requires matching codec). With `--transcoding`, transcodes each clip to a uniform `--resolution`/`--framerate` first. |
| `video/scroll.py` | Composite multiple clips side-by-side and animate them scrolling horizontally. Paths are hardcoded. |

### Output filename convention (autocut.py)

Clips are named: `{source_filename} {width}x{height}x{fps} {start:03}-{end:03}s.mp4`

Example: `MyVideo 1920x1080x30 045-055s.mp4`

This encoding allows `autocut.py` to detect existing clips and skip re-processing a source file that already has `count` clips exported.

### Key parameters (autocut.py / playlist.py)

| Param | Default | Meaning |
|-------|---------|---------|
| `--length` | 10 | Duration of each extracted clip (seconds) |
| `--buffer` | 30 | Minimum gap between clip start points |
| `--count` | 2 | Max number of clips to extract per source file |
| `--skip` | 30 | Seconds to skip at the start of each source file |
| `--preset` | medium | ffmpeg encoding preset |

## Committing to Git
- Use commit messages in the same style as those in the Git history
- Use brief, clear, one line commit messages in English
- Commit changes in logical chunks that are related to each other.
- Split unrelated changes into multiple commits.
- Commit messages should be approved manually
