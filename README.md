# videoutils

A set of standalone Python scripts for working with video, built on [moviepy](https://zulko.github.io/moviepy/) and [ffmpeg](https://ffmpeg.org/).
They find the most interesting (loudest) parts of videos, export them as clips or as a VLC playlist, join clips together, and find duplicate videos.
A small script for merging PDFs is included as well.

## Requirements

- Python 3
- `ffmpeg` on `PATH` (for `concat.py`)

## Installation

```bash
make venv
source venv/bin/activate
```

`make venv` creates a virtual environment in `venv/` and installs the packages from `requirements.txt`.
`make clean` removes it. `make` without a target does both: removes the old `venv/` and creates a new one.

## Scripts

| Script | Purpose |
|--------|---------|
| `autocut.py` | Finds the loudest parts of each video and exports them as `.mp4` clips. |
| `playlist.py` | Finds the same parts but writes an `.m3u` playlist with VLC start/stop times instead of exporting clips. |
| `concat.py` | Joins clips in random or alphabetical order without re-encoding (clips must share codec and resolution). With `--transcoding`, first converts them to one resolution and frame rate. |
| `scroll.py` | Puts several clips side by side and scrolls them horizontally. |
| `duplicities.py` | Finds duplicate videos in a folder tree by name or by content. Works with any files and needs no extra packages. |
| `pdfconcat.py` | Merges all PDFs in the current folder, in alphabetical order, into one file named after the folder and saved in its parent folder. |

## Usage

```bash
# Export interesting clips from one video or a whole folder tree
python autocut.py --input video.mp4 --output ./clips
python autocut.py --input ./videos --output ./clips --recursive

# Write a VLC playlist instead of exporting clips
# With --recursive, every folder in the tree gets its own playlist
python playlist.py --input ./videos --output ./playlist.m3u --recursive

# Join clips
python concat.py --input ./clips --output ./output.mp4 --sort random
python concat.py --input ./clips --output ./output.mp4 --transcoding --resolution 1920x1080 --framerate 30

# Find duplicate videos by name or by content (--json for JSON output)
python duplicities.py ./videos --ignore-case
python duplicities.py ./videos --by-content

# Merge all PDFs in the current folder
python /path/to/videoutils/pdfconcat.py
```

`scroll.py` has its input and output paths hard-coded; edit them before running.

### Options for autocut.py and playlist.py

| Option | Default | Meaning |
|--------|---------|---------|
| `--length` | 10 | Length of each part in seconds |
| `--buffer` | 30 | Minimum gap between parts in seconds |
| `--count` | 2 (`playlist.py`: 10) | Maximum number of parts per video |
| `--skip` | 30 | Seconds skipped at the start of each video |
| `--preset` | medium | ffmpeg encoding preset (`autocut.py` only) |
| `--recursive` | off | Process all subfolders |

Folders whose path contains `Films`, `Compilations` or `Guide` (case-insensitive) are skipped.

## How clip selection works

The audio track is extracted and its loudness (RMS) is computed for every sample.
A sliding window then picks the loudest non-overlapping stretches of the chosen length, keeping at least `--buffer` seconds between them.

Exported clips are named `{source} {width}x{height}x{fps} {start}-{end}s.mp4`, for example `MyVideo 1920x1080x30 045-055s.mp4`.
`autocut.py` uses these names to skip videos that already have enough clips.

## License

[MIT](LICENSE)
