import os
import random
import argparse
import subprocess
import tempfile

def parse_resolution(value):
    try:
        width, height = map(int, value.lower().split("x"))
    except ValueError:
        raise argparse.ArgumentTypeError("must be in format WIDTHxHEIGHT, e.g. 1920x1080")
    return width, height

def get_args():
    parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument("--input", type=str, default=".", help="Input directory with video clips")
    parser.add_argument("--output", type=str, default="./output.mp4", help="Output video file")
    parser.add_argument("--sort", type=str, default="random", choices=["random", "alpha"], help="Sort order for clips")
    parser.add_argument("--transcoding", action="store_true", help="Transcode clips to a uniform resolution and framerate before concatenating")
    parser.add_argument("--resolution", type=parse_resolution, default="1920x1080", help="Target resolution, only with --transcoding")
    parser.add_argument("--framerate", type=int, default=30, help="Target framerate, only with --transcoding")
    return parser.parse_args()

def transcode_clip(input_path, output_path, width, height, fps):
    result = subprocess.run([
        "ffmpeg", "-y", "-i", input_path,
        "-vf", f"scale={width}:{height}",
        "-r", str(fps),
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        output_path
    ], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return result.returncode == 0

def main():
    args = get_args()

    print(f"Loading video files from {args.input}...")
    video_files = [f for f in os.listdir(args.input) if f.lower().endswith(('.mp4', '.mov', '.avi', '.mkv'))]
    if not video_files:
        print("V adresáři nejsou žádné video soubory.")
        return

    if args.sort == "alpha":
        video_files.sort()
    else:
        random.shuffle(video_files)

    print(f"Found {len(video_files)} video files. Concatenating them in {args.sort} order:")
    for i, f in enumerate(video_files, 1):
        print(f"  {i}. {f}")
    with tempfile.TemporaryDirectory() as tempdir:
        concat_list_path = os.path.join(tempdir, "concat.txt")
        with open(concat_list_path, "w") as concat_file:
            for i, filename in enumerate(video_files, 1):
                input_path = os.path.abspath(os.path.join(args.input, filename))
                if args.transcoding:
                    print(f"Transcoding {filename} [{i}/{len(video_files)}]")
                    output_path = os.path.join(tempdir, f"clip_{i:04d}.mp4")
                    if not transcode_clip(input_path, output_path, *args.resolution, args.framerate):
                        print(f"Transcoding failed, skipping {filename}")
                        continue
                    input_path = output_path
                # escape 'single quotes in filenames for ffmpeg
                input_path = input_path.replace("'", "'\\''")
                concat_file.write(f"file '{input_path}'\n")

        print("Concatenating clips...")
        result = subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list_path,
            "-c", "copy", args.output
        ], text=True, capture_output=True)

    if result.returncode != 0:
        print("Chyba při spouštění ffmpeg:")
        print(result.stderr)
    else:
        print(f"Video bylo úspěšně vytvořeno: {args.output}")

if __name__ == "__main__":
    main()
