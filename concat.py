import random
from moviepy.editor import VideoFileClip, CompositeVideoClip
import glob
import os

# Vstupní a výstupní adresáře
input_dir = '/home/vojta/Dropbox/HomunculaArt/inbox-video/Midriff denim shorts'
output_dir = '/home/vojta/Downloads'
prefix = 'long'
repeat_count = 999
video_size = (1280, 720)
scroll_speed = -40
randomize = False

# Poloviční velikost videa
# video_size = (video_size[0] // 2, video_size[1] // 2)
# scroll_speed = scroll_speed // 2

clips = []
video_files = glob.glob(f"{input_dir}/*.mp4")
clips_count = len(video_files)  # Nutno spočítat než se na konci přidají první tři videa

# Náhodné promíchání videí
if randomize:
    random.shuffle(video_files)

# Na konec přidáme první tři videa
video_files = video_files + video_files[:3]


def make_position_func(initial_x, speed):
    """ Vrací lambda funkci se "zamrazenou" počáteční x pozici a používá rychlost posouvání """
    return lambda t: (initial_x + speed * t, "center")


x_pos = 0
for video_file in video_files:
    # Vytvoříme lambda funkci s aktuální hodnotou x_pos jako počáteční x pozicí
    position_func = make_position_func(x_pos, scroll_speed)

    # Připravíme video
    new_clip = VideoFileClip(video_file)
    new_clip = new_clip.resize(height=video_size[1])
    new_clip = new_clip.loop(repeat_count)
    new_clip = new_clip.set_position(position_func)

    clips.append(new_clip)

    x_pos += clips[-1].size[0]  # Přičtení šířky videa k x_pos

# Informace o vstupních videích
clips_width = clips[0].size[0]
duration = (clips_count * clips_width) / abs(scroll_speed)
print("clips_count:", clips_count)
print("clips_width:", clips_width)
print("duration:", duration)

# Finalní video
final_clip = CompositeVideoClip(clips, size=video_size).subclip(0, duration)

# Uložení výsledného videa
output_file = f'{output_dir}/{prefix} {clips_count} clips, {video_size[0]}x{video_size[1]} px, {duration} sec.mp4'
print("clips[0].fps", clips[0].fps)

final_clip.write_videofile(
    output_file,
    codec='libx264',
    # fps=clips[0].fps,
    fps=16,
    preset="ultrafast",
    threads=os.cpu_count(),
    audio=False
)
