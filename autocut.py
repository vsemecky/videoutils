import argparse
from moviepy.editor import VideoFileClip
import numpy as np
import os


def main(args: argparse.Namespace):
    # Load video/audio
    print(f"Loading video from {args.input}")
    video = VideoFileClip(args.input)
    audio = video.audio.to_soundarray(fps=args.audio_fps)

    # Calculate RMS
    print("Calculating RMS")
    rms = np.sqrt(np.mean(audio ** 2, axis=1))

    # Determine the number of samples corresponding to the desired length
    window_length = args.length * args.audio_fps  # number of samples for the desired length
    buffer_length = args.buffer * args.audio_fps  # number of samples for the buffer

    # Calculate RMS values for windows
    print("Calculating window sum")
    cumsum = np.cumsum(np.concatenate([[0], rms]))
    window_sum = cumsum[window_length:] - cumsum[:-window_length]

    for i in range(args.count):
        # Find the window with the maximum RMS sum
        max_start = np.argmax(window_sum)
        max_end = max_start + window_length

        # Extract the part
        start_time = max_start / args.audio_fps
        end_time = max_end / args.audio_fps
        clip = video.subclip(start_time, end_time)
        print(f"Extracting part {i+1}: {start_time:.2f}s - {end_time:.2f}s")

        # Save the resulting clip
        output_path = os.path.join(args.output_dir, f"output_{i+1} {start_time:.0f}-{end_time:.0f}.mp4")
        clip.write_videofile(output_path, preset=args.preset)

        # Set the window and buffer area to zero to avoid re-selection
        buffer_start = max(max_start - buffer_length, 0)
        buffer_end = min(max_end + buffer_length, len(window_sum))
        window_sum[buffer_start:buffer_end] = 0


def get_args():
    """ Get command line arguments """
    args = argparse.ArgumentParser()
    args.add_argument("--input",      type=str, required=True,       help="Input video file")
    args.add_argument("--output-dir", type=str, default='.',         help="Output directory")
    args.add_argument("--audio-fps",  type=int, default=44100,       help="Audio FPS")
    args.add_argument("--length",     type=int, default=20,          help="Length of the interesting part in seconds")
    args.add_argument("--buffer",     type=int, default=10,           help="Buffer between selected parts in seconds")
    args.add_argument("--count",      type=int, default=2,           help="Number of interesting parts to find")
    args.add_argument("--preset",     type=str, default="ultrafast", help="Preset for the output video")
    return args.parse_args()


if __name__ == '__main__':
    main(get_args())
