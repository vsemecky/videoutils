import os
import random
import argparse
import subprocess
import tempfile

def get_args():
    parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument("--input", type=str, default=".", help="Input directory with video clips")
    parser.add_argument("--output", type=str, default="./output.mp4", help="Output video file")
    return parser.parse_args()

def main():
    args = get_args()

    print(f"Loading video files from {args.input}...")
    video_files = [f for f in os.listdir(args.input) if f.lower().endswith(('.mp4', '.mov', '.avi', '.mkv'))]
    if not video_files:
        print("V adresáři nejsou žádné video soubory.")
        return

    random.shuffle(video_files)

    print(f"Found {len(video_files)} video files. Concatenating them in random order...")
    with tempfile.TemporaryDirectory() as tempdir:
        concat_list_path = os.path.join(tempdir, "concat.txt")
        with open(concat_list_path, "w") as concat_file:
            for filename in video_files:
                input_path = os.path.abspath(os.path.join(args.input, filename))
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
