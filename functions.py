"""
Helper functions and utilities for processing video clips
"""

import os
import numpy as np
from termcolor import colored
from moviepy import VideoFileClip

# Define constants for video processing
video_exts = [".mp4", ".mkv", ".avi", ".mov", ".flv", ".wmv"]
negative_folder = "~/SSD2/PROJECTX/data/negative"
negative_keywords = ["Films", "Compilations", "Guide"]


def get_all_subfolders_recursive(input_folder: str, randomize: bool = True):
    """ Recursively get all subfolders in the input folder """
    folders = [os.path.join(root, d) for root, dirs, _ in os.walk(input_folder) for d in dirs]
    if randomize:
        np.random.shuffle(folders)
    return folders
