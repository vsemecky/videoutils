"""
Generates XSPF (XML Shareable Playlist Format) playlists from a given folder containing video files.

- TODO: paralel processing
- TODO: add progress bar
- TODO: Skip if there is same clip (filename and timing) in `negative` folder
"""

import os
import gc
import argparse
import numpy as np
from termcolor import colored
from moviepy import VideoFileClip
from functions import *

def video2clips(input_file: str, output_dir: str, length: int, buffer: int, count: int, preset: str, skip: int):         
    try:

        ranges = get_interesting_video_parts(input_file=input_file, length=length, buffer=buffer, count=count, skip=skip)

        if not ranges:
            print(colored("NO INTERESTING PARTS FOUND", 'yellow'))
            return


    except Exception as e:
        print(colored("Error:", 'red'), f"Error processing {input_file}: {e}")

    finally:
        gc.collect()




def folder2clips_recursive(input_folder: str, output_dir: str, length: int, buffer: int, count: int, preset: str, skip: int):
    """ Process all subfolders recursively """
    input_folders = get_all_subfolders_recursive(input_folder, randomize=True)

    # Append output_dir as a first to input_folders
    input_folders.insert(0, input_folder)

    for subfolder in input_folders:
        print(colored(f"\nProcessing subfolder: {subfolder}", 'blue'))

        # Prepare output directory relative to the input folder
        subfolder_relative = os.path.relpath(subfolder, input_folder)
        output_dir_relative = os.path.join(output_dir, subfolder_relative)

        # Skip if input_folder contains negative keywords
        if any(keyword in input_folder for keyword in negative_keywords):
            print(colored(f"Skipping folder: {input_folder} (contains negative keywords)", 'yellow'))
            return

        os.makedirs(output_dir, exist_ok=True)
        filenames = os.listdir(input_folder)
        counter = 1
        for filename in filenames:
            if any(filename.endswith(ext) for ext in video_exts):
                input_file = os.path.join(input_folder, filename)
                print(f"\n{counter}/{len(filenames)}", colored(input_file, 'cyan'), end=" ")
                video2clips(input_file, output_dir, length, buffer, count, preset, skip)
                counter += 1


def get_args():
    """ Get command line arguments """
    parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument("--input", type=str, default=".", help="Input directory")
    parser.add_argument("--output", type=str, default='./clips', help="Output directory")
    parser.add_argument("--length", type=int, default=10, help="Length of the interesting part in seconds")
    parser.add_argument("--buffer", type=int, default=30, help="Buffer between selected parts in seconds")
    parser.add_argument("--skip", type=int, default=30, help="Skip the first N seconds of the video")
    parser.add_argument("--count", type=int, default=2, help="Number of interesting parts to find")
    parser.add_argument("--preset", type=str, default="medium", help="Preset for the output video")
    return parser.parse_args()


if __name__ == '__main__':
    args = get_args()
    folder2clips_recursive(input_folder=args.input, output_dir=args.output, 
                                length=args.length, buffer=args.buffer, count=args.count, preset=args.preset,
                                skip=args.skip)
