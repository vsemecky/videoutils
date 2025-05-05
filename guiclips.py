import os
import sys
import vlc
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

class VideoPlayerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Video Player")
        self.root.configure(bg="black")
        self.root.attributes("-fullscreen", True)
        
        self.output_dir = "./clips"
        self.video_files = self.get_video_files()
        if not self.video_files:
            print("No video files found in the current directory.")
            sys.exit(1)
        
        self.current_index = 0
        self.vlc = vlc.Instance()
        self.player = self.vlc.media_player_new()
        
        self.create_ui()
        self.load_video(self.current_index)
        self.bind_keys()
        self.update_slider()
    
    def get_video_files(self):
        supported_formats = (".mp4", ".avi", ".mkv", ".mov", ".flv", ".wmv", ".webm")
        return [f for f in sorted(os.listdir(".")) if f.endswith(supported_formats)]
    
    def create_ui(self):
        self.video_panel = tk.Frame(self.root, bg="black")
        self.video_panel.pack(fill=tk.BOTH, expand=True)
        
        self.status_bar = tk.Frame(self.root, bg="black")
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.filename_label = tk.Label(self.status_bar, text="", fg="white", bg="black", anchor="w")
        self.filename_label.pack(side=tk.LEFT, padx=10)
        
        self.index_label = tk.Label(self.status_bar, text="", fg="white", bg="black", anchor="e")
        self.index_label.pack(side=tk.RIGHT, padx=10)
        
        self.time_slider = ttk.Scale(self.root, from_=0, to=100, orient=tk.HORIZONTAL, command=self.seek_video)
        self.time_slider.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.root.update_idletasks()
        self.root.update()
        self.video_window_id = self.video_panel.winfo_id()
        self.player.set_xwindow(self.video_window_id)
    
    def load_video(self, index):
        if 0 <= index < len(self.video_files):
            self.current_index = index
            media = self.vlc.media_new(self.video_files[self.current_index])
            self.player.set_media(media)
            self.player.play()
            self.update_status()
    
    def update_status(self):
        filename = os.path.basename(self.video_files[self.current_index])
        self.filename_label.config(text=filename)
        self.index_label.config(text=f"{self.current_index + 1}/{len(self.video_files)}")
    
    def update_slider(self):
        if self.player.get_length() > 0:
            position = self.player.get_time() / self.player.get_length() * 100
            self.time_slider.set(position)
        # self.root.after(500, self.update_time_slider)
    
    def bind_keys(self):
        self.root.bind("<Escape>", lambda e: self.root.quit())
        self.root.bind("<Next>", lambda e: self.next_video())
        self.root.bind("<Prior>", lambda e: self.previous_video())
        self.root.bind("<Left>", lambda e: self.seek_relative(-1))
        self.root.bind("<Right>", lambda e: self.seek_relative(1))
        self.root.bind("<Shift-Left>", lambda e: self.seek_relative(-3))
        self.root.bind("<Shift-Right>", lambda e: self.seek_relative(3))
        self.root.bind("<Control-Left>", lambda e: self.seek_relative(-60))
        self.root.bind("<Control-Right>", lambda e: self.seek_relative(60))
        self.root.bind("<space>", lambda e: self.toggle_pause())
        self.root.bind("<F1>", lambda e: self.create_clip(2, 2))
        self.root.bind("<F2>", lambda e: self.create_clip(2, 3))
        self.root.bind("<F12>", lambda e: self.concat_clips_randomly())

    def next_video(self):
        if self.current_index < len(self.video_files) - 1:
            self.load_video(self.current_index + 1)
    
    def previous_video(self):
        if self.current_index > 0:
            self.load_video(self.current_index - 1)
    
    def seek_relative(self, seconds):
        current_time = self.player.get_time()
        self.player.set_time(max(0, current_time + seconds * 1000))
        self.update_slider()
    
    def seek_video(self, val):
        duration = self.player.get_length()
        if duration > 0:
            new_time = int(float(val) / 100 * duration)
            self.player.set_time(new_time)
    
    def toggle_pause(self):
        if self.player.is_playing():
            self.player.pause()
            self.update_slider()
        else:
            self.player.play()
    
    def create_clip(self, before=5, after=5):
        
        current_time = self.player.get_time() / 1000
        start_time = max(0, current_time - before)
        end_time = current_time + after
       
        input_file = self.video_files[self.current_index]
        output_file = f"{self.output_dir}/{input_file} -- {start_time:.0f} {before}-{after}.mp4"
        
        os.makedirs(self.output_dir, exist_ok=True)
        cmd = f'ffmpeg -i "{input_file}" -ss {start_time} -to {end_time} -c copy "{output_file}"'
        os.system(cmd)
        print(f"Clip saved: {output_file}")

    def concat_clips_randomly(self):
        clips = [f for f in sorted(os.listdir(self.output_dir)) if f.endswith(".mp4")]
        if len(clips) < 2:
            messagebox.showerror("Error", "At least 2 clips are needed to concatenate.")
            return

        output_file = os.path.join(self.output_dir, "concatenated.mp4")
        list_file = os.path.join(self.output_dir, "list.txt")

        with open(list_file, "w", encoding="utf-8") as f:
            for clip in clips:
                clip_path = os.path.abspath(os.path.join(self.output_dir, clip))  
                safe_clip_path = clip_path.replace("'", "'\\''")  # Escapování apostrofů
                f.write(f"file '{safe_clip_path}'\n")

        cmd = f'ffmpeg -f concat -safe 0 -i "{list_file}" -c copy "{output_file}"'
        os.system(cmd)
        print(f"Clips concatenated: {output_file}")



if __name__ == "__main__":
    root = tk.Tk()
    app = VideoPlayerApp(root)
    root.mainloop()
