"""
Generates an M3U playlist (with #EXTVLCOPT start-time/stop-time) pointing to the
most interesting parts of videos in a folder, without rendering separate clip files.
"""

import os
import gc
import argparse
from termcolor import colored
from functions import *

negative_keywords = ["Films", "Compilations", "Guide"]


def append_playlist_entries(output_file: str, input_file: str, ranges: list[tuple[float, float]]):
    """ Append M3U entries for the given ranges of input_file to output_file """
    output_dir = os.path.dirname(os.path.abspath(output_file))
    rel_path = os.path.relpath(os.path.abspath(input_file), output_dir)
    filename_slug = os.path.splitext(os.path.basename(input_file))[0]

    with open(output_file, 'a', encoding='utf-8') as f:
        for start_time, end_time in ranges:
            label = f"{filename_slug} {int(start_time):03}-{int(end_time):03}s"
            f.write(f"#EXTINF:0,{label}\n")
            f.write(f"#EXTVLCOPT:start-time={int(start_time)}\n")
            f.write(f"#EXTVLCOPT:stop-time={int(end_time)}\n")
            f.write(f"{rel_path}\n\n")


def video2playlist(input_file: str, output_file: str, length: int, buffer: int, count: int, skip: int):
    try:
        ranges = get_interesting_video_parts(input_file=input_file, length=length, buffer=buffer, count=count, skip=skip)

        if not ranges:
            print(colored("NO INTERESTING PARTS FOUND", 'yellow'))
            return

        append_playlist_entries(output_file, input_file, ranges)

    except Exception as e:
        print(colored("Error:", 'red'), f"Error processing {input_file}: {e}")

    finally:
        gc.collect()


def folder2playlist(input_folder: str, output_file: str, length: int, buffer: int, count: int, skip: int):
    # Skip if input_folder contains negative keywords
    if any(keyword in input_folder for keyword in negative_keywords):
        print(colored(f"Skipping folder: {input_folder} (contains negative keywords)", 'yellow'))
        return

    filenames = os.listdir(input_folder)
    counter = 1
    for filename in filenames:
        if any(filename.endswith(ext) for ext in video_exts):
            input_file = os.path.join(input_folder, filename)
            print(f"\n{counter}/{len(filenames)}", colored(input_file, 'cyan'), end=" ")
            video2playlist(input_file, output_file, length, buffer, count, skip)
            counter += 1


def folder2playlist_recursive(input_folder: str, output_file: str, length: int, buffer: int, count: int, skip: int):
    """ Process all subfolders recursively """
    input_folders = get_all_subfolders_recursive(input_folder, randomize=True)
    input_folders.insert(0, input_folder)

    for subfolder in input_folders:
        print(colored(f"\nProcessing subfolder: {subfolder}", 'blue'))
        folder2playlist(input_folder=subfolder, output_file=output_file, length=length,
                         buffer=buffer, count=count, skip=skip)


def get_args():
    """ Get command line arguments """
    parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument("--input", type=str, default=".", help="Input video file OR directory")
    parser.add_argument("--output", type=str, default=None,
                         help="Output M3U playlist file (default: <parent of input>/<input name>.m3u)")
    parser.add_argument("--recursive", action='store_true', help="Process all files in subdirectories")
    parser.add_argument("--length", type=int, default=10, help="Length of the interesting part in seconds")
    parser.add_argument("--buffer", type=int, default=30, help="Buffer between selected parts in seconds")
    parser.add_argument("--count", type=int, default=10, help="Number of interesting parts to find")
    parser.add_argument("--skip", type=int, default=30, help="Skip the first N seconds of the video")
    return parser.parse_args()


def default_output_path(input_path: str) -> str:
    """ Playlist next to the input, named after it: <parent_dir>/<name>.m3u """
    input_abs = os.path.abspath(input_path)
    name = os.path.basename(input_abs.rstrip(os.sep))
    if os.path.isfile(input_abs):
        name = os.path.splitext(name)[0]
    return os.path.join(os.path.dirname(input_abs), f"{name}.m3u")


if __name__ == '__main__':
    args = get_args()

    if args.output is None:
        args.output = default_output_path(args.input)

    output_dir = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(output_dir, exist_ok=True)
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write("#EXTM3U\n\n")

    if os.path.isdir(args.input):
        if args.recursive:
            folder2playlist_recursive(input_folder=args.input, output_file=args.output,
                                       length=args.length, buffer=args.buffer, count=args.count, skip=args.skip)
        else:
            folder2playlist(input_folder=args.input, output_file=args.output, length=args.length,
                             buffer=args.buffer, count=args.count, skip=args.skip)
    else:
        video2playlist(input_file=args.input, output_file=args.output, length=args.length,
                        buffer=args.buffer, count=args.count, skip=args.skip)

    print(colored(f"\nPlaylist written to {args.output}", 'green'))
