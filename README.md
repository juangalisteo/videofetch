<p align="center">
  <img src="docs/banner.svg" alt="VideoFetch · Your videos, on your computer" width="100%">
</p>

<p align="center">
  <b>English</b> · <a href="README.es.md">Español</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-2.1.4-FF5A1F?style=flat-square&labelColor=121214" alt="Version 2.1.4">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-FF5A1F?style=flat-square&labelColor=121214" alt="Windows 10 and 11">
  <img src="https://img.shields.io/badge/Python-3.13-FF5A1F?style=flat-square&labelColor=121214" alt="Python 3.13">
  <img src="https://img.shields.io/badge/license-GPL--3.0-FF5A1F?style=flat-square&labelColor=121214" alt="GPL-3.0 license">
</p>

<p align="center">
  <b>A desktop video downloader for Windows, with its own window.</b><br>
  Paste your links, pick a format and quality, and press <b>Download</b>.<br>
  No ads and no sign-ups: files are saved straight to your computer.
</p>

<p align="center">
  <img src="docs/screenshot.png" alt="VideoFetch window" width="420">
  <img src="docs/screenshot-reduce.png" alt="VideoFetch Reduce size screen" width="420">
</p>

---

## Contents

- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Tests](#tests)
- [How to use it](#how-to-use-it)
- [File names](#file-names)
- [If a download fails](#if-a-download-fails)
- [Project structure](#project-structure)
- [Tech stack](#tech-stack)
- [Design](#design)
- [Roadmap](#roadmap)
- [Responsible use](#responsible-use)
- [Authors](#authors)
- [License](#license)

---

## Features

| | |
|---|---|
| **Sites** | YouTube, TikTok, Instagram, X, Facebook, Vimeo, Twitch and every site supported by [yt-dlp](https://github.com/yt-dlp/yt-dlp). |
| **Several links at once** | One link per line. Duplicates are downloaded only once. |
| **Playlists** | **Playlist** toggle next to quality: downloads every video in a playlist. Off (default), only the linked video is downloaded. |
| **Format** | **MP4** (video with audio) or **MP3** (audio only, with the thumbnail as cover art). |
| **Quality** | **720p**, **1080p** or **Best** (4K if the video has it). Works the same for horizontal and vertical videos. |
| **Ready to edit** | MP4 files always come out as **H.264 + AAC**, the format Sony Vegas, Premiere and DaVinci Resolve open, and the one Windows shows thumbnails for. If the site serves another format, it is converted at the end (using an NVIDIA, Intel or AMD graphics card when available). |
| **Subtitles (SRT)** | With the **SRT** button on, you also get `name.srt` in the language chosen with the small **ES / EN** selector next to it (the window language by default). The **Fast / Normal / Accurate** selector picks the AI model. It uses the site's subtitles when there are any (YouTube, including its automatic translation, and TikTok); if not (Instagram, X…), it **creates them with AI (Whisper)** on your computer and translates them if needed (the translation uses Google Translate, so only the subtitle text is sent over the Internet). |
| **Reduce size** | The *Reduce size* button compresses a video you already have, so it takes up less space and looks the same. Drag it in or choose it, pick **Compatible (H.264)** or **Maximum saving (H.265)**, the resolution (**Original**, **1080p** or **720p**) and see the estimated size before starting. It saves `name_reduced.mp4` next to it and **never deletes the original**. |
| **A single audio track** | If the video has several audio tracks, only the main one is kept. |
| **Language** | The window comes in **English** or **Spanish**: **ES / EN** buttons at the top, next to the version. On first launch it follows the Windows language, then remembers your choice. |
| **Themes** | **Light**, **Dark** (the original) and **AMOLED** (true black). Pick it in **Settings**; it is remembered. |
| **Activity** | The *Show activity* button displays progress, speed, remaining time, the resolution obtained and any warnings. **Tools** writes the versions of yt-dlp, FFmpeg, ffprobe and Node. You can stop at any time. |
| **Updates** | **Check for updates** and **Update yt-dlp** buttons in the header. The check is manual and only asks GitHub for the latest published version; no computer data is sent. |
| **Destination folder** | `DOWNLOADS\` by default; use **Change folder** to pick another one, remembered for next time. The **Open when done** toggle opens the folder when it finishes. |
| **History** | **History** button with the last 50 downloads: open their folder or put the link back in the list. Stored only on your computer. |

## Portable EXE (Windows)

Download **`VideoFetch-2.1.4-windows-x64.zip`** from [Releases](../../releases), unzip the folder and run **`VideoFetch.exe`**.

It includes Python, yt-dlp, FFmpeg/ffprobe and Node: no Python installation or `02_ACTUALIZAR.cmd` needed. Settings, history and activity live in `APP\` beside the exe and downloads go to `DOWNLOADS\`. The exe is not code-signed, so SmartScreen may ask for confirmation (**More info → Run anyway**).

## Requirements

- **Windows 10 or 11**
- **[Python 3.13](https://www.python.org/downloads/)** (tick *Add Python to PATH* when installing it)
- **[FFmpeg](https://ffmpeg.org/download.html)** (with `ffprobe`) on the PATH
- **[Node.js](https://nodejs.org/)** on the PATH (yt-dlp uses it for some YouTube videos)
- An Internet connection
- *(SRT button)* `02_ACTUALIZAR.cmd` installs Whisper; the AI model downloads the first time it is used: Fast ~150 MB, Normal ~500 MB, Accurate ~1.5 GB. An NVIDIA card makes it much faster, but it is not required.

## Installation

1. Download the project: green **Code → Download ZIP** button, or the latest version under **[Releases](../../releases)**.
2. Unzip it wherever you like. The folder can be moved: every path is relative.
3. Run **`02_ACTUALIZAR.cmd`** once. It installs yt-dlp and its parts into the `SISTEMA\` folder.
4. Run **`01_DESCARGAR.cmd`** and the window will open.
5. *(Optional)* Run **`03_CREAR_ACCESO_DIRECTO.cmd`** to get a VideoFetch shortcut with its icon on your desktop.

> [!TIP]
> If you skip step 3, `01_DESCARGAR.cmd` notices that yt-dlp is missing and offers to install it for you.

> [!NOTE]
> The launcher files and folders keep their original Spanish names (`DESCARGAR` = download, `ACTUALIZAR` = update, `CREAR_ACCESO_DIRECTO` = create shortcut, `SISTEMA` = system) so that existing installations keep working.

## Tests

The tests use only the Python standard library and need `yt-dlp` installed:

```bat
python -m pip install yt-dlp
python -m unittest discover -s tests -v
```

GitHub Actions runs them on Windows and Linux for every change.

## How to use it

1. **01 · Links**: paste one link per line or press **Load file** to read them from a `.txt`. Inside the box you have the *paste* and *clear* icons.
2. **02 · Format**: MP4 or MP3.
3. **03 · Quality**: 720p, 1080p or Best (MP4 only). The small **SRT** button next to it: green = also save subtitles as `.srt`; the **ES / EN** selector picks their language. The **Playlist** toggle downloads every video in a playlist.
4. **04 · File name** *(optional)*: one box per link. Empty = automatic name.
5. **05 · Destination**: `DOWNLOADS\` by default; press **Change folder** to choose another one. It is remembered.
6. Press **Download** (or `Ctrl + Enter`). When it finishes, **Open folder** takes you to the files.
7. **ES / EN** (top right) switches the language instantly, without losing what you typed. The window remembers its size and position. At the bottom of the card you pick the **Light / Dark / AMOLED** theme.
8. **History** (bottom) shows the last downloads saved on your computer.

It also works from the console:

```bat
python APP\descargador.py --lang en
python APP\descargador.py --srt --srt-lang en --whisper-model medium
python APP\descargador.py --playlist
python APP\descargador.py --output "D:\Videos"
```

Useful options: `--output FOLDER` (destination), `--srt-lang es|en`, `--whisper-model base|small|medium` and `--playlist`.

## File names

| Site | Name | Example |
|---|---|---|
| YouTube and others | Video title | `My video.mp4` |
| TikTok, Instagram, X, Facebook | Username with @ | `@username.mp4` |

- **Never overwrites**: if the name already exists, the first file becomes `_01` and new ones are `_02`, `_03`…
- The MP3 and the MP4 of the same video can share a name.
- Subtitles use the same name as the video: `My video.mp4` + `My video.srt`.

## If a download fails

VideoFetch retries on its own, in this order:

1. **Normal**, without cookies.
2. **Incognito mode** (social media): no stored data, and imitating Chrome with `curl_cffi`.
3. **With your browser session** (Firefox or Chrome, chosen in **Settings → Cookies**): for age-restricted or members-only videos, or live streams that just ended. Choose **Don't use cookies** to skip this step.

VideoFetch never stores or sends passwords: it only uses the session already open on your computer. If YouTube changes something and it stops working, run `02_ACTUALIZAR.cmd`.

If some link in a batch fails, the ones already downloaded are removed from the list and only the failed ones remain so you can retry them.

If the window ever hits an error, it is written to `APP\videofetch_errores.log`.

## Project structure

```
VIDEOFETCH
├── 00_LEEME.txt                  Quick guide (Spanish)
├── 00_README_EN.txt              Quick guide (English)
├── 01_DESCARGAR.cmd              Opens the window
├── 02_ACTUALIZAR.cmd             Installs / updates yt-dlp in SISTEMA\
├── 03_CREAR_ACCESO_DIRECTO.cmd   Desktop shortcut
├── APP\
│   ├── interfaz.py               Window (Tkinter)
│   ├── descargador.py            Download logic (also console mode)
│   ├── idiomas.py                Every text in Spanish and English
│   └── videofetch.ico            Icon
├── DOWNLOADS\                    Downloaded videos go here
├── SISTEMA\                      yt-dlp, Whisper and dependencies (created by 02_ACTUALIZAR)
│   └── modelos_ia\               AI subtitle model (downloaded the first time)
├── docs\                         README images
├── tests\                        Automated tests
├── .github\workflows\tests.yml   Tests in GitHub Actions
├── README.md / README.es.md      This document (English / Spanish)
├── CHANGELOG.md / CHANGELOG.es.md
├── requirements.txt
└── LICENSE
```

## Android

Native Kotlin + Jetpack Compose + Material 3 app using `youtubedl-android` and bundled FFmpeg (v2.1.4). Includes sharing/pasting links, editor-ready MP4 (H.264 + AAC), MP3, 720p/1080p/Best, playlists, SRT subtitles ES/EN, foreground downloads, unique names, failed-link retry, in-app yt-dlp update and Light/Dark/AMOLED/Dynamic (Material You) themes with a full Material 3 redesign, floating bottom navigation, grouped Settings, cookies.txt import, Outfit/Roboto Mono Google Fonts, silent yt-dlp auto-update on launch and history. Every release includes a signed APK per architecture (`arm64-v8a` for almost every phone, `x86_64` for emulators and Intel/AMD devices) and a debug APK. Local Whisper AI is not available yet.

Code, status and build: [`android/README.md`](android/README.md).

## Tech stack

| | |
|---|---|
| **Python 3.13** | Programming language |
| **Tkinter** | Desktop window, with a custom design |
| **yt-dlp** | Downloads from hundreds of sites |
| **FFmpeg** | Merges, converts and scales video and audio |
| **curl_cffi** | "Incognito mode" that imitates Chrome |
| **faster-whisper** | Speech-to-text AI (Whisper) for the subtitles |
| **deep-translator** | Translation of the subtitles |

## Design

Windows follows **Microsoft Fluent 2** guidelines inside Tkinter: left NavigationView sidebar, page headers with Segoe UI Variable, 8 px cards, Fluent switches, choice dialogs and visible keyboard focus rings. Android uses Material 3 with Outfit.

Three themes: **Dark** (original graphite), **Light** and **AMOLED** (true black), with a single signal colour, orange `#FF5A1F` (accessible dark variant for light-theme text). AA contrast for text and visible focus rings.

| Colour | Use |
|---|---|
| ![#0B0B0C](https://img.shields.io/badge/%20-0B0B0C-0B0B0C?style=flat-square) `#0B0B0C` | Background |
| ![#121214](https://img.shields.io/badge/%20-121214-121214?style=flat-square) `#121214` | Cards |
| ![#F4F4F5](https://img.shields.io/badge/%20-F4F4F5-F4F4F5?style=flat-square) `#F4F4F5` | Text |
| ![#A1A1AA](https://img.shields.io/badge/%20-A1A1AA-A1A1AA?style=flat-square) `#A1A1AA` | Secondary text |
| ![#FF5A1F](https://img.shields.io/badge/%20-FF5A1F-FF5A1F?style=flat-square) `#FF5A1F` | Accent: *Download* button and selected options |

## Roadmap

- [x] English window and README (v1.1.0)
- [x] Code comments in English
- [x] SRT subtitles, with AI (Whisper) when the site has none (v1.2.0)
- [x] *Reduce size*: compress videos you already have (v1.3.0)
- [x] Updates, history, playlists, configurable subtitles and console options (v1.4.0)
- [x] Native Android app, Light/Dark/AMOLED themes and Material 3 / Fluent improvements (v2.1.4)
- [ ] GIF of the app in action
- [ ] `.exe` version that does not need Python installed
- [x] Automated tests (file names, duplicates, quality selection)
- [x] New-version notice and update yt-dlp from the window
- [x] Playlists (Playlist toggle)

## Responsible use

VideoFetch is a tool for saving **your own videos or videos you have permission to download**.
Respect copyright and each site's terms. The project **does not bypass DRM protection**
or access restrictions: if a video is protected, it tells you and does not download it.

## Authors

| | Role | GitHub |
|---|---|---|
| **Juan Bautista Galisteo Marqués** | Author and project lead | [@juangalisteo](https://github.com/juangalisteo) |
| **Juan Manuel Casado Triguero** | Collaborator | [@juanmacasado](https://github.com/juanmacasado) |

## License

Released under the **GNU General Public License v3.0** (GPL-3.0-or-later). See the [LICENSE](LICENSE) file.

You may use, study, share and modify VideoFetch. If you distribute a modified version,
it must also be released under the GPL with its source code.

Copyright © 2026 Juan Bautista Galisteo Marqués and Juan Manuel Casado Triguero.
Versions 1.0.0 and 1.1.0 were released under the MIT license.

<p align="center"><sub>VideoFetch v2.1.4 · Juan Bautista Galisteo Marqués and Juan Manuel Casado Triguero</sub></p>
