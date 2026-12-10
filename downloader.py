from tkinter import Tk, filedialog, Frame, Label, Entry, Button
import os, sys, subprocess, threading
from pytubefix import YouTube, Playlist


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        base_path = sys._MEIPASS  # PyInstaller sets this temp path
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

# ---------- MAIN WINDOW ----------
root = Tk()
root.iconbitmap(resource_path("icon.ico"))
root.title("YouTube Downloader")
root.geometry("650x420")
root.config(bg="#edf2f7")  # soft modern background
root.resizable(False, False)

# ---------- COLORS ----------
BG_COLOR = "#edf2f7"
CARD_BG = "#ffffff"
PRIMARY = "#23c483"
PRIMARY_HOVER = "#1fa572"
TEXT_DARK = "#1e1e1e"
TEXT_LIGHT = "#555"

# ---------- FUNCTIONS ----------
def get_ffmpeg_path():
    """Detect ffmpeg path (works for both .py and .exe builds)."""
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, "ffmpeg.exe")


def clean_filename(name: str) -> str:
    """Sanitize filenames for Windows."""
    for c in '\\/:*?"<>|':
        name = name.replace(c, '_')
    return name


def merge_video_audio(video_path, audio_path, output_path, ffmpeg_path):
    """Merge downloaded video and audio into one file."""
    subprocess.run([
        ffmpeg_path, "-y", "-i", video_path, "-i", audio_path,
        "-c:v", "copy", "-c:a", "aac", output_path
    ], stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)


def select_download_folder():
    """Open folder picker dialog."""
    try:
        folder = filedialog.askdirectory(title="📁 Choose download folder")
        if folder:
            message_label.config(text=f"📂 Saving to: {folder}", fg=TEXT_LIGHT)
        return folder
    except Exception:
        message_label.config(text="⚠️ Folder selection failed!", fg="red")


def download_single_video(url, path, ffmpeg_path):
    """Download single video."""
    try:
        yt = YouTube(url)
        title_label.config(text=f"🎬 {yt.title}", fg=TEXT_DARK)
        message_label.config(text="🎶 Fetching best quality streams...", fg=TEXT_LIGHT)
        root.update_idletasks()

        # Get video & audio streams
        video_stream = yt.streams.filter(adaptive=True, file_extension='mp4', only_video=True).order_by('resolution').desc().first()
        audio_stream = yt.streams.filter(adaptive=True, file_extension='mp4', only_audio=True).order_by('abr').desc().first()

        if not video_stream or not audio_stream:
            message_label.config(text="❌ No suitable streams found.", fg="red")
            return

        # Download temporary files
        video_path = video_stream.download(output_path=path, filename="video_temp.mp4")
        audio_path = audio_stream.download(output_path=path, filename="audio_temp.mp4")

        output_name = clean_filename(f"{yt.title}.mp4")
        output_file = os.path.join(path, output_name)

        # Merge audio & video
        message_label.config(text="⚙️ Merging video & audio...", fg=TEXT_LIGHT)
        merge_video_audio(video_path, audio_path, output_file, ffmpeg_path)

        # Cleanup temp files
        for f in [video_path, audio_path]:
            if os.path.exists(f):
                os.remove(f)

        message_label.config(text="✅ Download Complete!", fg="green")
    except Exception as e:
        message_label.config(text=f"❌ Error: {e}", fg="red")


def download_playlist(url, path, ffmpeg_path):
    """Download every video from playlist."""
    try:
        pl = Playlist(url)
        title_label.config(text=f"📜 Playlist: {pl.title}", fg=TEXT_DARK)
        folder_name = clean_filename(pl.title)
        playlist_path = os.path.join(path, folder_name)
        os.makedirs(playlist_path, exist_ok=True)

        for i, video_url in enumerate(pl.video_urls, start=1):
            message_label.config(text=f"📥 Downloading ({i}/{len(pl.video_urls)})...", fg=TEXT_LIGHT)
            root.update_idletasks()
            try:
                download_single_video(video_url, playlist_path, ffmpeg_path)
            except Exception as e:
                print(f"❌ Failed to download video {i}: {e}")

        message_label.config(text="✅ Playlist Downloaded Successfully!", fg="green")
    except Exception as e:
        message_label.config(text=f"❌ Playlist Error: {e}", fg="red")


def main(URL):
    """Main logic - detects type and downloads."""
    path = select_download_folder()
    if not path:
        message_label.config(text="❌ No folder selected.", fg="red")
        return

    ffmpeg_path = get_ffmpeg_path()
    if not os.path.exists(ffmpeg_path):
        message_label.config(text="❌ ffmpeg.exe not found!", fg="red")
        return

    try:
        if "playlist" in URL.lower():
            download_playlist(URL, path, ffmpeg_path)
        else:
            download_single_video(URL, path, ffmpeg_path)

        message_label.config(text="✅ All tasks completed!", fg="green")
    except Exception as e:
        message_label.config(text=f"❌ Error: {e}", fg="red")


def start_download():
    """Run download in background (no UI freeze)."""
    download_url = url_entry.get().strip()
    if not download_url:
        message_label.config(text="⚠️ Please enter a YouTube URL", fg="red")
        return
    threading.Thread(target=main, args=(download_url,), daemon=True).start()


# ---------- UI SETUP ----------
shadow = Frame(root, bg="#cbd5e1")
shadow.place(relx=0.5, rely=0.5, anchor="center", width=505, height=325)

card = Frame(root, bg=CARD_BG)
card.place(relx=0.5, rely=0.5, anchor="center", width=500, height=320)

Label(card, text="🎵  YouTube Downloader", font=("Segoe UI", 17, "bold"), bg=CARD_BG, fg=PRIMARY).pack(pady=(25, 8))
Label(card, text="Paste video / playlist URL", font=("Segoe UI", 10), bg=CARD_BG, fg=TEXT_DARK).pack()

url_entry = Entry(card, width=45, font=("Segoe UI", 11), bg="#f7fafc", fg=TEXT_DARK,
                  relief="flat", highlightthickness=1, highlightbackground="#d0d7de",
                  highlightcolor=PRIMARY, insertbackground=TEXT_DARK)
url_entry.pack(pady=(6, 15))

title_label = Label(card, text="", font=("Segoe UI", 10, "italic"), bg=CARD_BG, fg=TEXT_LIGHT)
title_label.pack(pady=(0, 8))

message_label = Label(card, text="", font=("Segoe UI", 9), bg=CARD_BG, fg=TEXT_LIGHT)
message_label.pack(pady=(0, 18))


def on_enter(e): download_btn.config(bg=PRIMARY_HOVER)
def on_leave(e): download_btn.config(bg=PRIMARY)

download_btn = Button(card, text="DOWNLOAD", font=("Segoe UI", 11, "bold"),
                      bg=PRIMARY, fg="white", activebackground=PRIMARY_HOVER,
                      activeforeground="white", relief="flat", padx=30, pady=8,
                      borderwidth=0, command=start_download)
download_btn.pack()
download_btn.bind("<Enter>", on_enter)
download_btn.bind("<Leave>", on_leave)
download_btn.config(cursor="hand2")

Label(root, text="made with 💖 by Manthan", font=("Segoe UI", 9, "italic"), bg=BG_COLOR, fg="#333").pack(side="bottom", pady=10)

root.mainloop()
