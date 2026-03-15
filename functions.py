"""
Helper functions and utilities for processing video clips
"""

import os
import numpy as np
from termcolor import colored
from moviepy import VideoFileClip

# Define constants for video processing
video_exts = [".mp4", ".mkv", ".avi", ".mov", ".flv", ".wmv"]
negative_folder = "/home/vojta/SSD2/PROJECTX/data/negative"


# def is_negative_file(filename: str) -> bool:
#     """Check if the file is in the negative folder"""
#     filename_without_path = os.path.basename(filename)



#     return False

def get_all_subfolders_recursive(input_folder: str, randomize: bool = True):
    """ Recursively get all subfolders in the input folder """
    folders = [os.path.join(root, d) for root, dirs, _ in os.walk(input_folder) for d in dirs]
    if randomize:
        np.random.shuffle(folders)
    return folders

def get_interesting_video_parts(input_file: str, length: int, buffer: int, count: int, skip: int) -> list[tuple[float, float]]:
    """Vrátí seznam časových rozsahů (start, end) nejzajímavějších částí podle audio RMS, začíná od `skip`."""
    audio_fps = 44100

    audio = VideoFileClip(input_file).subclipped(skip).audio.to_soundarray(fps=audio_fps)

    rms = np.sqrt(np.mean(audio ** 2, axis=1))

    window_length = length * audio_fps
    buffer_length = buffer * audio_fps

    cumsum = np.cumsum(np.concatenate([[0], rms]))
    window_sum = cumsum[window_length:] - cumsum[:-window_length]

    ranges = []
    for _ in range(count):
        if np.max(window_sum) == 0:
            break

        max_start = np.argmax(window_sum)
        max_end = max_start + window_length

        start_time = max_start / audio_fps + skip
        end_time = max_end / audio_fps + skip
        ranges.append((int(start_time), int(end_time)))

        buffer_start = max(max_start - buffer_length, 0)
        buffer_end = min(max_end + buffer_length, len(window_sum))
        window_sum[buffer_start:buffer_end] = 0

    print(colored(f"{len(ranges)} interesting parts:", 'green'), ranges)

    return ranges
