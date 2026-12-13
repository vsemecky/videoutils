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


def write_entries(output_file: str, input_file: str, ranges: list[tuple[float, float]], initialized: set):
    """ Write entries to output_file, creating it with the M3U header on the first write """
    if output_file not in initialized:
        os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("#EXTM3U\n\n")
        initialized.add(output_file)
    append_playlist_entries(output_file, input_file, ranges)


def video2playlist(input_file: str, length: int, buffer: int, count: int, skip: int) -> list[tuple[float, float]]:
    """ Return the interesting ranges of input_file (empty list on error or nothing found) """
    try:
        ranges = get_interesting_video_parts(input_file=input_file, length=length, buffer=buffer, count=count, skip=skip)
        if not ranges:
            print(colored("NO INTERESTING PARTS FOUND", 'yellow'))
            return []
        return ranges

    except Exception as e:
        print(colored("Error:", 'red'), f"Error processing {input_file}: {e}")
        return []

    finally:
        gc.collect()


def get_video_files(input_folder: str) -> list[str]:
    """ Video files directly in input_folder """
    return [os.path.join(input_folder, filename) for filename in os.listdir(input_folder)
            if any(filename.endswith(ext) for ext in video_exts)]


def is_negative_folder(folder: str) -> bool:
    if any(keyword.lower() in folder.lower() for keyword in negative_keywords):
        print(colored(f"Skipping folder: {folder} (contains negative keywords)", 'yellow'))
        return True
    return False


def folder2playlist(input_folder: str, output_file: str, length: int, buffer: int, count: int, skip: int):
    if is_negative_folder(input_folder):
        return

    input_files = get_video_files(input_folder)
    for counter, input_file in enumerate(input_files, 1):
        print(f"\n{counter}/{len(input_files)}", colored(input_file, 'cyan'), end=" ", flush=True)
        ranges = video2playlist(input_file, length, buffer, count, skip)
        if ranges:
            append_playlist_entries(output_file, input_file, ranges)


def playlist_paths_for_folder(folder: str, root_folder: str, root_output: str) -> list[str]:
    """ Playlists of folder and all its ancestors up to root_folder (root uses root_output) """
    folder = os.path.abspath(folder)
    root_folder = os.path.abspath(root_folder)
    paths = []
    while folder != root_folder:
        paths.append(default_output_path(folder))
        folder = os.path.dirname(folder)
    paths.append(root_output)
    return paths


def folder2playlist_recursive(input_folder: str, output_file: str, length: int, buffer: int, count: int, skip: int):
    """ Create a playlist for every folder in the tree, containing all videos in its subtree """
    input_folders = get_all_subfolders_recursive(input_folder, randomize=True)
    input_folders.insert(0, input_folder)
    initialized = set()

    for subfolder in input_folders:
        if is_negative_folder(subfolder):
            continue
        print(colored(f"\nProcessing subfolder: {subfolder}", 'blue'))
        input_files = get_video_files(subfolder)
        playlists = playlist_paths_for_folder(subfolder, input_folder, output_file)
        for counter, input_file in enumerate(input_files, 1):
            print(f"\n{counter}/{len(input_files)}", colored(input_file, 'cyan'), end=" ", flush=True)
            ranges = video2playlist(input_file, length, buffer, count, skip)
            if ranges:
                for playlist in playlists:
                    write_entries(playlist, input_file, ranges, initialized)

    return initialized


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

    if os.path.isdir(args.input) and args.recursive:
        written = folder2playlist_recursive(input_folder=args.input, output_file=args.output,
                                            length=args.length, buffer=args.buffer, count=args.count, skip=args.skip)
        print(colored(f"\n{len(written)} playlists written:", 'green'))
        for playlist in sorted(written):
            print(colored(f"  {playlist}", 'green'))
    else:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write("#EXTM3U\n\n")

        if os.path.isdir(args.input):
            folder2playlist(input_folder=args.input, output_file=args.output, length=args.length,
                            buffer=args.buffer, count=args.count, skip=args.skip)
        else:
            ranges = video2playlist(input_file=args.input, length=args.length,
                                    buffer=args.buffer, count=args.count, skip=args.skip)
            if ranges:
                append_playlist_entries(args.output, args.input, ranges)

        print(colored(f"\nPlaylist written to {args.output}", 'green'))
