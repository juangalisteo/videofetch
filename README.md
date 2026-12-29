<p align="center">
  <img src="docs/banner.svg" alt="VideoFetch · Your videos, on your device" width="100%">
</p>

<p align="center">
  <b>English</b> · <a href="README.es.md">Español</a>
</p>

<p align="center">
  <a href="../../releases/latest"><img src="https://img.shields.io/badge/version-2.1.5-FF5A1F?style=flat-square&labelColor=121214" alt="Version 2.1.5"></a>
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-FF5A1F?style=flat-square&labelColor=121214" alt="Windows 10 and 11">
  <img src="https://img.shields.io/badge/Android-7%20or%20later-FF5A1F?style=flat-square&labelColor=121214" alt="Android 7 or later">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-FF5A1F?style=flat-square&labelColor=121214" alt="GPL-3.0 license"></a>
</p>

<p align="center">
  <b>A video downloader for Windows and Android.</b><br>
  Paste your links, pick a format and quality, and press <b>Download</b>.<br>
  Free, with no ads and no sign-ups: files are saved straight to your device.
</p>

<p align="center">
  <a href="../../releases/download/v2.1.5/VideoFetch-2.1.5-windows-x64.zip"><img src="https://img.shields.io/badge/Download%20for-Windows-FF5A1F?style=for-the-badge&labelColor=121214" alt="Download for Windows"></a>
  <a href="../../releases/download/v2.1.5/VideoFetch-2.1.5-android-arm64-v8a-release.apk"><img src="https://img.shields.io/badge/Download%20for-Android-FF5A1F?style=for-the-badge&labelColor=121214" alt="Download for Android"></a>
</p>

<p align="center">
  <img src="docs/screenshot.png" alt="VideoFetch Download page" width="48%">&nbsp;
  <img src="docs/screenshot-reduce.png" alt="VideoFetch Reduce size page" width="48%">
</p>

## Contents

[Installation](#installation) · [Features](#features) · [How to use it](#how-to-use-it) · [File names](#file-names) · [If a download fails](#if-a-download-fails) · [Updating](#updating) · [For developers](#for-developers) · [Roadmap](#roadmap) · [Responsible use](#responsible-use) · [Authors](#authors) · [License](#license)

## Installation

There is nothing else to install: Python, yt-dlp and FFmpeg are already included.

### Windows

1. Download [`VideoFetch-2.1.5-windows-x64.zip`](../../releases/download/v2.1.5/VideoFetch-2.1.5-windows-x64.zip) (248 MB).
2. Unzip it wherever you like.
3. Open **`VideoFetch.exe`**.

You need 64-bit Windows 10 or 11 and about 650 MB of free space.

> [!NOTE]
> The program is not code-signed, so Windows may warn you the first time. Press **More info → Run anyway**.

### Android

1. Download [`VideoFetch-2.1.5-android-arm64-v8a-release.apk`](../../releases/download/v2.1.5/VideoFetch-2.1.5-android-arm64-v8a-release.apk) (57 MB) on your phone.
2. Open it and, if Android asks, allow installing apps from that source.

You need Android 7 or later and a 64-bit processor, like almost every phone. For emulators and Intel or AMD devices there is an `x86_64` APK in [the latest release](../../releases/latest).

## Features

### On Windows and Android

| | |
|---|---|
| **Sites** | YouTube, TikTok, Instagram, X, Facebook, Vimeo, Twitch and the others supported by [yt-dlp](https://github.com/yt-dlp/yt-dlp). |
| **Several links at once** | One link per line. Duplicates are downloaded only once. |
| **Playlists** | Download every video in a playlist, or only the linked one. |
| **Format and quality** | **MP4** in 720p, 1080p or Best (4K if the video has it), or **MP3** with just the audio. |
| **Search** | Find YouTube videos without leaving VideoFetch and add them to the download. |
| **Subtitles** | Saves the site's subtitles as an `.srt` file, in Spanish or English. |
| **History** | What you have downloaded, stored only on your device. |
| **Look** | In English or Spanish, with Light, Dark and AMOLED themes. |

### Windows only

| | |
|---|---|
| **Ready to edit** | MP4 files always come out as **H.264 + AAC**, the format Sony Vegas, Premiere and DaVinci Resolve open. If the site serves another one, VideoFetch converts it, using your graphics card if it is compatible. |
| **AI subtitles** | If the site has no subtitles, it creates them on your computer with Whisper and translates them if needed. |
| **Reduce size** | Compresses a video you already have, so it takes up less space and looks the same. You see the estimated size before starting and it **never deletes the original**. |
| **Your own names** | One box per link to choose the name of each file. |

### Android only

| | |
|---|---|
| **Share** | Send a link to VideoFetch from YouTube, TikTok or another app with the Share button. |
| **Player** | Watch the video before downloading it. |
| **Background downloads** | The download continues even if you close the app, with its progress in a notification. |
| **Dynamic theme** | Uses your wallpaper colours on Android 12 or later. |

> [!NOTE]
> The AI model for subtitles is downloaded the first time you use it: Fast, about 150 MB; Normal, about 500 MB; Accurate, about 1.5 GB. The video never leaves your computer. If a translation is needed, only the text is sent to Google Translate.

## How to use it

### Windows

1. In **Download**, paste one link per line, or press **Load file** to read them from a `.txt`.
2. In **Settings**, choose the format, quality and subtitles. They are remembered for next time.
3. Press **Download** or `Ctrl + Enter`.
4. When it finishes, **Open folder** takes you to the files. They are in `DOWNLOADS`, next to the program, unless you choose another folder.

**Show activity** displays the progress in detail, and **Stop** ends the download whenever you want.

### Android

1. Share a link with VideoFetch, paste it in **Download** or find it in **Search**.
2. In **Settings**, choose the format, quality and subtitles.
3. Press **Download**.

Videos are saved in `Movies/VideoFetch`, music in `Music/VideoFetch` and subtitles in `Download/VideoFetch`.

## File names

On Android, the file is named after the video title. On Windows it depends on the site, unless you type a name yourself:

| Site | Name | Example |
|---|---|---|
| YouTube and others | Video title | `My video.mp4` |
| TikTok, Instagram, X, Facebook | Username with @ | `@username.mp4` |

VideoFetch **never overwrites** a file. On Windows, if the name already exists, the first file becomes `_01` and new ones are `_02`, `_03`… Subtitles use the same name as the video.

## If a download fails

VideoFetch retries on its own in other ways. If it still cannot do it, try this:

- **YouTube limits the connection or asks to confirm you are not a bot:** this often happens with a VPN. Disconnect it or wait a while.
- **The video is age-restricted or members-only:** your session is needed.
  - On Windows, VideoFetch uses the one open in Firefox or Chrome. You choose it in **Settings → Cookies**, and with **Don't use cookies** it never uses it.
  - On Android, import a `cookies.txt` file in **Settings**.
- **A site has stopped working:** press **Update yt-dlp** in **Settings**.

VideoFetch never stores or sends passwords. If some links in a batch fail, only those stay in the list so you can retry them.

Still not working? [Tell us](../../issues) the link and the message you see.

## Updating

- **Windows:** in **Settings**, **Check for updates** tells you if there is a new version. Unzip it into another folder and copy the `APP` and `DOWNLOADS` folders from the old one into it to keep your settings and videos.
- **Android:** install the new APK over the old one. Your settings and history are kept.

The changes in each version are in the [CHANGELOG](CHANGELOG.md).

## For developers

<details>
<summary><b>Run the Windows program from source</b></summary>

<br>

Only in this case do you need [Python 3.13](https://www.python.org/downloads/), [FFmpeg](https://ffmpeg.org/download.html) (with `ffprobe`) and [Node.js](https://nodejs.org/), all three on the PATH.

1. Download the code: **Code → Download ZIP** or `git clone`.
2. Run **`02_ACTUALIZAR.cmd`** once. It installs yt-dlp, Whisper and the other parts into `SISTEMA\`.
3. Run **`01_DESCARGAR.cmd`**.
4. *(Optional)* **`03_CREAR_ACCESO_DIRECTO.cmd`** creates a desktop shortcut.

The files and folders keep their Spanish names so that existing installations keep working: `DESCARGAR` = download, `ACTUALIZAR` = update, `CREAR_ACCESO_DIRECTO` = create shortcut, `SISTEMA` = system.

</details>

<details>
<summary><b>Use it from the console</b></summary>

<br>

```bat
python APP\descargador.py --lang en
python APP\descargador.py --quality 1080 --output "D:\Videos" LINK
python APP\descargador.py --mp3 LINK
python APP\descargador.py --srt --srt-lang en --whisper-model medium LINK
python APP\descargador.py --playlist LINK
python APP\descargador.py --help
```

</details>

<details>
<summary><b>Tests</b></summary>

<br>

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install yt-dlp -c windows/constraints.txt
python -m unittest discover -s tests -v
```

GitHub Actions runs them on Windows and Linux for every change, and the Android ones when the app changes.

</details>

<details>
<summary><b>Project structure</b></summary>

<br>

```
VIDEOFETCH
├── APP\                          Windows program
│   ├── interfaz.py               Window
│   ├── descargador.py            Downloads and console mode
│   └── idiomas.py                Texts in Spanish and English
├── android\                      Android app
├── windows\                      Packs the Windows ZIP
├── tests\                        Tests for the Windows program
├── docs\                         Images for this page
├── .github\workflows\            Tests and release builds
├── 01_DESCARGAR.cmd              Opens the window from source
├── 02_ACTUALIZAR.cmd             Installs or updates the parts in SISTEMA\
├── 03_CREAR_ACCESO_DIRECTO.cmd   Desktop shortcut
└── 00_README_EN.txt              Quick guide
```

</details>

<details>
<summary><b>Tech stack and design</b></summary>

<br>

| | Windows | Android |
|---|---|---|
| **Language** | Python 3.13 | Kotlin |
| **Window** | Tkinter, following Fluent 2 | Jetpack Compose, with Material 3 |
| **Downloads** | yt-dlp and curl_cffi | yt-dlp with `youtubedl-android` |
| **Video and audio** | FFmpeg | FFmpeg |
| **AI subtitles** | faster-whisper and deep-translator | — |

A single signal colour, orange `#FF5A1F`, on a graphite background, `#0B0B0C`.

</details>

To build the Android app, see [`android/README.md`](android/README.md).

## Roadmap

- [ ] AI subtitles on Android
- [ ] *Reduce size* on Android
- [ ] GIF of the app in action

## Responsible use

VideoFetch is a tool for saving **your own videos or videos you have permission to download**.
Respect copyright and each site's terms. The project **does not bypass DRM protection**
or access restrictions: if a video is protected, it does not download it.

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

<p align="center"><sub>VideoFetch v2.1.5 · Juan Bautista Galisteo Marqués and Juan Manuel Casado Triguero</sub></p>
