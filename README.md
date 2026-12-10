# YouTube Downloader — Source Code

A small desktop app that downloads YouTube videos and playlists at the best quality the site serves, built with **Python + Tkinter**, **[pytubefix](https://github.com/JuanBindez/pytubefix)** for extraction and **FFmpeg** for muxing.

One window: paste a link, choose a folder, press **DOWNLOAD**.

> **Just want to use the app?**
> **Download:** [github.com/DevManthan/Youtube-Downloader](https://github.com/DevManthan/Youtube-Downloader)
> Direct EXE: [Youtube Downloader.exe](https://github.com/DevManthan/Youtube-Downloader/raw/main/Youtube%20Downloader.exe)

## Features

- **Single videos** — fetches the highest-resolution adaptive MP4 video stream and the best-bitrate audio stream, then merges them into one `.mp4`. Video is stream-copied (`-c:v copy`), so there is no re-encode and no quality loss.
- **Playlists** — if the URL contains `playlist`, every video is downloaded into a folder named after the playlist, with a live `(i/n)` counter.
- **Non-blocking UI** — downloads run on a background thread, so the window never freezes.
- **Folder picker** — choose the destination with the standard Windows dialog.
- **Safe filenames** — Windows-illegal characters in video titles are replaced with `_`.
- **Temp cleanup** — the separate video/audio files are deleted after a successful merge.
- **Portable FFmpeg lookup** — works both when run as a script and when frozen by PyInstaller.

## How it works

1. `pytubefix.YouTube` / `pytubefix.Playlist` resolve the URL.
2. For a video, the two best adaptive MP4 streams (video-only, audio-only) are downloaded as `video_temp.mp4` and `audio_temp.mp4`.
3. FFmpeg muxes them:
   ```bash
   ffmpeg -y -i video_temp.mp4 -i audio_temp.mp4 -c:v copy -c:a aac "<title>.mp4"
   ```
4. Temp files are removed and the UI reports **Download Complete**.

## Requirements

- **Windows** (tested on Windows 11; the code is largely cross-platform but `ffmpeg.exe` and the icon path assume Windows)
- **Python 3.9+** with `tkinter` (included in the standard Windows installer)
- **FFmpeg** — `ffmpeg.exe` must sit next to `downloader.py` (or next to the built EXE)

```bash
pip install -r requirements.txt
```

## Run from source

```bash
# 1. install the one dependency
pip install -r requirements.txt

# 2. put ffmpeg.exe in this folder (download a static build, see below)

# 3. start the app
python downloader.py
```

FFmpeg builds: <https://www.gyan.dev/ffmpeg/builds/> (any static `ffmpeg.exe` works — only the single binary is needed).

## Build a standalone EXE

```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --icon=icon.ico --name "Youtube Downloader" downloader.py
```

The EXE lands in `dist/`. Ship it together with `ffmpeg.exe`.

## Project layout

```
downloader.py     # UI, download logic, FFmpeg mux
icon.ico          # window / app icon
requirements.txt  # pytubefix
README.md
```

Not committed: `build/`, `dist/`, `__pycache__/`, `*.spec`, `ffmpeg.exe` (see `.gitignore` — FFmpeg is a ~200 MB third-party binary, over GitHub's 100 MB per-file limit).

## Known limitations

- **Adaptive MP4 only** — for most videos that caps quality at 1080p. Higher resolutions are usually served as VP9/AV1 in WebM, which this app does not fetch.
- **YouTube changes break extractors** — if downloads suddenly fail, update the library: `pip install -U pytubefix`.
- **No cancel button** and no per-video progress bar for single downloads — status is text only.
- **Playlists are sequential**, one video at a time.
- The EXE is **unsigned**, so Windows SmartScreen may warn on first launch.

## Disclaimer

This project is for personal, educational use. Downloading content may violate YouTube's Terms of Service and copyright law — you are responsible for how you use it. Please respect creators and only download content you have the rights to.

---

**Download the app:** <https://github.com/DevManthan/Youtube-Downloader>
