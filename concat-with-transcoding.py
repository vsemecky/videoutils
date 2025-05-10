import os
import random
import argparse
import subprocess
import tempfile
import shutil

def get_args():
    parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument("--input", type=str, default=".", help="Input directory with video clips")
    parser.add_argument("--output", type=str, default="./output.mp4", help="Output video file")
    parser.add_argument("--resolution", type=str, default="1920x1080", help="Target resolution (e.g. 1920x1080)")
    parser.add_argument("--framerate", type=int, default=30, help="Target framerate")
    return parser.parse_args()

def parse_resolution(res_str):
    try:
        width, height = map(int, res_str.lower().split('x'))
        return width, height
    except:
        raise ValueError("Resolution must be in format WIDTHxHEIGHT, e.g., 1920x1080")

def transcode_clip(input_path, output_path, width, height, fps):
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-vf", f"scale={width}:{height}",
        "-r", str(fps),
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        output_path
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def main():
    args = get_args()
    width, height = parse_resolution(args.resolution)

    print(f"Loading video files from {args.input}...")
    video_files = [f for f in os.listdir(args.input) if f.lower().endswith(('.mp4', '.mov', '.avi', '.mkv'))]
    if not video_files:
        print("V adresáři nejsou žádné video soubory.")
        return

    random.shuffle(video_files)

    print(f"Found {len(video_files)} video files. Transcoding to {args.resolution} at {args.framerate} fps...")
    with tempfile.TemporaryDirectory() as tempdir:
        print(f"Using temporary directory: {tempdir}")
        concat_list_path = os.path.join(tempdir, "concat.txt")
        with open(concat_list_path, "w") as concat_file:
            for i, filename in enumerate(video_files):
                print(f"- {filename} [{i + 1}/{len(video_files)}]")
                input_path = os.path.join(args.input, filename)
                output_path = os.path.join(tempdir, f"clip_{i:04d}.mp4")
                transcode_clip(input_path, output_path, width, height, args.framerate)
                concat_file.write(f"file '{output_path}'\n")

        print("Concatenating clips...")
        subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list_path,
            "-c", "copy", args.output
        ])

if __name__ == "__main__":
    main()
