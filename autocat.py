import argparse
from moviepy.editor import VideoFileClip
import numpy as np
import os


def main(args: argparse.Namespace):
    # Load video/audio
    print(f"Loading video from {args.input}")
    video = VideoFileClip(args.input)
    audio = video.audio.to_soundarray(fps=44100)

    # Calc RMS
    print("Calculating RMS")
    rms = np.sqrt(np.mean(audio ** 2, axis=1))

    # Určení počet vzorků odpovídající 20 sekundám
    window_length = args.length * args.audio_fps  # počet vzorků za 20 sekund

    # Suma RMS hodnot v okně 20 sekund
    print("Calculating window sum")
    cumsum = np.cumsum(np.concatenate([[0], rms]))
    window_sum = cumsum[window_length:] - cumsum[:-window_length]

    # Najít okno s maximální sumou RMS hodnot
    print("Finding max window")
    max_start = np.argmax(window_sum)
    max_end = max_start + window_length

    # Vystřižení nejzajímavější části
    start_time = max_start / args.audio_fps
    end_time = max_end / args.audio_fps
    clip = video.subclip(start_time, end_time)

    # Uložení výsledného klipu
    clip.write_videofile(args.output_dir + "/output.mp4", preset=args.preset)


def get_args():
    """ Get command line arguments """
    args = argparse.ArgumentParser()
    args.add_argument("--input",      type=str, required=True,       help="Input video file", )
    args.add_argument("--output-dir", type=str, default='.',         help="Output video file")
    args.add_argument("--audio-fps",  type=int, default=44100,       help="Audio FPS")
    args.add_argument("--length",     type=int, default=20,          help="Length of the interesting part in seconds")
    args.add_argument("--preset",     type=str, default="ultrafast", help="Preset for the output video")
    return args.parse_args()


if __name__ == '__main__':
    main(get_args())
