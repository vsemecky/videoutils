import os
import gc
import argparse
import numpy as np
from termcolor import colored
from moviepy import VideoFileClip
from functions import *

"""
- TODO: paralel processing
- TODO: add progress bar
- TODO: Skip if there is same clip (filename and timing) in `negative` folder
"""

negative_keywords = ["Films", "Compilations", "Guide"]



def video2clips(input_file: str, output_dir: str, length: int, buffer: int, count: int, preset: str, skip: int):
    try:

        # original filename without extension
        filename_slug = os.path.splitext(os.path.basename(input_file))[0]

        # Skip if there are more than `count` existing file, starting with filename_slug
        existing_files = [f for f in os.listdir(output_dir) if f.startswith(f"{filename_slug} ") and f.endswith(".mp4")]
        if len(existing_files) >= count:
            print(colored("SKIPPING:", 'yellow'), f"{len(existing_files)} clips exists")
            return

        ranges = get_interesting_video_parts(input_file=input_file, length=length, buffer=buffer, count=count, skip=skip)

        if not ranges:
            print(colored("NO INTERESTING PARTS FOUND", 'yellow'))
            return

        video = VideoFileClip(input_file)

        for start_time, end_time in ranges:
            output_path = os.path.join(
                output_dir,
                f"{filename_slug} {video.w}x{video.h}x{int(video.fps)} {int(start_time):03}-{int(end_time):03}s.mp4"
            )
            print("\n", colored(output_path, 'white'))

            # Path to same file but in negative folder
            negative_file_path = os.path.join(negative_folder, os.path.basename(output_path))

            if os.path.exists(output_path):
                print(colored(f"Skipping {output_path}, file already exists", 'yellow'))
            elif os.path.exists(negative_file_path):
                print(colored(f"Skipping {output_path}, file exists in NEGATIVE folder", 'light_yellow'))
            else:
                video.subclipped(start_time, end_time).write_videofile(output_path, preset=preset)

    except Exception as e:
        print(colored("Error:", 'red'), f"Error processing {input_file}: {e}")

    finally:
        if 'video' in locals():
            video.close()
        gc.collect()


def folder2clips(input_folder: str, output_dir: str, length: int, buffer: int, count: int, preset: str, skip: int):
    # Skip if input_folder contains negative keywords
    if any(keyword.lower() in input_folder.lower() for keyword in negative_keywords):
        print(colored(f"Skipping folder: {input_folder} (contains negative keywords)", 'yellow'))
        return

    os.makedirs(output_dir, exist_ok=True)
    filenames = os.listdir(input_folder)
    counter = 1
    for filename in filenames:
        if any(filename.endswith(ext) for ext in video_exts):
            input_file = os.path.join(input_folder, filename)
            print("Input file '" + input_file + "'")
            print(f"\n{counter}/{len(filenames)}", colored(input_file, 'cyan'), end=" ", flush=True)
            video2clips(input_file, output_dir, length, buffer, count, preset, skip)
            counter += 1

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

        folder2clips(input_folder=subfolder, output_dir=output_dir_relative, length=length,
                     buffer=buffer, count=count, preset=preset, skip=skip)

def get_args():
    """ Get command line arguments """
    parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument("--input", type=str, default=".", help="Input video file OR directory")
    parser.add_argument("--output", type=str, default='./clips', help="Output directory")
    parser.add_argument("--recursive", action='store_true', help="Process all files in subdirectories")
    parser.add_argument("--length", type=int, default=10, help="Length of the interesting part in seconds")
    parser.add_argument("--buffer", type=int, default=30, help="Buffer between selected parts in seconds")
    parser.add_argument("--count", type=int, default=2, help="Number of interesting parts to find")
    parser.add_argument("--preset", type=str, default="medium", help="Preset for the output video")
    parser.add_argument("--skip", type=int, default=30, help="Skip the first N seconds of the video")
    return parser.parse_args()


if __name__ == '__main__':
    args = get_args()

    if os.path.isdir(args.input):
        if args.recursive:
            folder2clips_recursive(input_folder=args.input, output_dir=args.output,
                                   length=args.length, buffer=args.buffer, count=args.count, preset=args.preset,
                                   skip=args.skip)
        else:
            folder2clips(input_folder=args.input, output_dir=args.output, length=args.length,
                        buffer=args.buffer, count=args.count, preset=args.preset, skip=args.skip)
    else:
        video2clips(input_file=args.input, output_dir=args.output, length=args.length,
                    buffer=args.buffer, count=args.count, preset=args.preset, skip=args.skip)
