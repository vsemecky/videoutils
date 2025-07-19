import os
import gc
import argparse
import numpy as np
from termcolor import colored
from moviepy import VideoFileClip


# TODO
"""
- paralel processing
- add progress bar
- Skip if there is same clip (filename and timing) in `negative` folder
"""

# Desired output resolution and FPS
# target_width=1920
# target_height=1080
# target_fps=30
negative_folder = "~/SSD2/PROJECTX/data/negative"
negative_keywords = ["Films", "Compilations", "Guide", "inbox", "Inbox"]
video_exts = [".mp4", ".mkv", ".avi", ".mov", ".flv", ".wmv"]


def video2clips(input_file: str, output_dir: str, audio_fps: int, length: int, buffer: int, count: int, preset: str, skip: int):
    try:

        # original filename without extension
        filename_slug = os.path.splitext(os.path.basename(input_file))[0]

        # Skip if there are more than `count` existing file, starting with filename_slug
        existing_files = [f for f in os.listdir(output_dir) if f.startswith(f"{filename_slug} ") and f.endswith(".mp4")]
        if len(existing_files) >= count:
            print(colored("SKIPPING:", 'yellow'), f"{len(existing_files)} clips exists")
            return

        # Load video/audio
        video = VideoFileClip(input_file).subclipped(skip)
        audio = video.audio.to_soundarray(fps=audio_fps)

        # Calculate RMS
        rms = np.sqrt(np.mean(audio ** 2, axis=1))

        # Determine the number of samples corresponding to the desired length
        window_length = length * audio_fps  # number of samples for the desired length
        buffer_length = buffer * audio_fps  # number of samples for the buffer

        # Calculate RMS values for windows
        cumsum = np.cumsum(np.concatenate([[0], rms]))
        window_sum = cumsum[window_length:] - cumsum[:-window_length]

        # Find the interesting parts
        for i in range(count):
            # Find the window with the maximum RMS sum
            max_start = np.argmax(window_sum)
            max_end = max_start + window_length

            # Extract the part
            start_time = max_start / audio_fps + skip
            end_time = max_end / audio_fps + skip
            clip = video.subclipped(max_start / audio_fps, max_end / audio_fps)

            # Convert clip to the desired format
            # clip = clip.resized((target_width, target_height))  # Correct resize method

            # Calculate average audio volume of clip
            audio_clip = clip.audio.to_soundarray(fps=audio_fps)
            avg_volume = np.mean(np.sqrt(np.mean(audio_clip ** 2, axis=1)))
            avg_volume = int(avg_volume * 1000)  # Convert to percentage
            avg_volume = min(max(avg_volume, 0), 100)  # Clamp to [0, 100]

            # Calculate median audio volume of clip
            median_volume = np.median(np.sqrt(np.mean(audio_clip ** 2, axis=1)))
            median_volume = int(median_volume * 1000)  # Convert to percentage
            median_volume = min(max(median_volume, 0), 100)  # Clamp to [0, 100]

            # Define output path
            output_path = os.path.join(output_dir, f"{filename_slug} {int(start_time):03}-{int(end_time):03}s {clip.w}x{clip.h}x{int(clip.fps)} avg{avg_volume} med{median_volume}.mp4")
            print("\n", colored(output_path, 'white'))

            # Skip generation if file already exists
            if os.path.exists(output_path):
                print(colored(f"Skipping {output_path}, file already exists", 'yellow'))
            else:
                # Save the resulting clip
                clip.write_videofile(output_path, preset=preset, fps=video.fps)
            
            # Close the clip to release memory
            clip.close()

            # Set the window and buffer area to zero to avoid re-selection
            buffer_start = max(max_start - buffer_length, 0)
            buffer_end = min(max_end + buffer_length, len(window_sum))
            window_sum[buffer_start:buffer_end] = 0

    except Exception as e:
        print(colored("Error:", 'red'), f"Error processing {input_file}: {e}")
    
    finally:
        # Ensure resources are cleaned up
        if 'video' in locals():
            video.close()
        if 'audio' in locals():
            del audio
        if 'clip' in locals():
            clip.close()
        gc.collect()


def folder2clips(input_folder: str, output_dir: str, audio_fps: int, length: int, buffer: int, count: int, preset: str, skip: int):
    # Skip if input_folder contains negative keywords
    if any(keyword in input_folder for keyword in negative_keywords):
        print(colored(f"Skipping folder: {input_folder} (contains negative keywords)", 'yellow'))
        return

    os.makedirs(output_dir, exist_ok=True)
    filenames = os.listdir(input_folder)
    counter = 1
    for filename in filenames:
        # if filename.endswith(".mp4"):
        if any(filename.endswith(ext) for ext in video_exts):
            input_file = os.path.join(input_folder, filename)
            print(f"\n{counter}/{len(filenames)}", colored(input_file, 'cyan'), end=" ")
            video2clips(input_file, output_dir, audio_fps, length, buffer, count, preset, skip)
            counter += 1


def get_all_subfolders_recursive(input_folder: str):
    """ Recursively get all subfolders in the input folder """
    return [os.path.join(root, d) for root, dirs, _ in os.walk(input_folder) for d in dirs]


def folder2clips_recursive(input_folder: str, output_dir: str, audio_fps: int, length: int, buffer: int, count: int, preset: str, skip: int):
    """ Process all subfolders recursively """
    input_folders = get_all_subfolders_recursive(input_folder)
    np.random.shuffle(input_folders)

    for subfolder in input_folders:
        print(colored(f"\nProcessing subfolder: {subfolder}", 'blue'))

        # Prepare output directory relative to the input folder
        subfolder_relative = os.path.relpath(subfolder, input_folder)
        output_dir_relative = os.path.join(output_dir, subfolder_relative)

        folder2clips(input_folder=subfolder, output_dir=output_dir_relative, audio_fps=audio_fps, length=length,
                     buffer=buffer, count=count, preset=preset, skip=skip)

def get_args():
    """ Get command line arguments """
    parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument("--input", type=str, default=".", help="Input video file OR directory")
    parser.add_argument("--output", type=str, default='./clips', help="Output directory")
    parser.add_argument("--recursive", action='store_true', help="Process all files in subdirectories")
    parser.add_argument("--audio-fps", type=int, default=44100, help="Audio FPS")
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
            folder2clips_recursive(input_folder=args.input, output_dir=args.output, audio_fps=args.audio_fps,
                                   length=args.length, buffer=args.buffer, count=args.count, preset=args.preset,
                                   skip=args.skip)
        else:
            folder2clips(input_folder=args.input, output_dir=args.output, audio_fps=args.audio_fps, length=args.length,
                        buffer=args.buffer, count=args.count, preset=args.preset, skip=args.skip)
    else:
        video2clips(input_file=args.input, output_dir=args.output, audio_fps=args.audio_fps, length=args.length,
                    buffer=args.buffer, count=args.count, preset=args.preset, skip=args.skip)
