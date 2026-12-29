VIDEOFETCH v2.1.4 - VIDEO DOWNLOADER
(Español: lee 00_LEEME.txt)

GETTING STARTED
1. Unzip the VideoFetch folder wherever you like. Do not open it from inside the ZIP.
2. Open VideoFetch.exe.
There is nothing else to install: Python, yt-dlp, FFmpeg and Node are already included.
You need 64-bit Windows 10 or 11, about 650 MB of free space and an Internet connection.

If Windows says it does not recognise the program, press "More info" and then
"Run anyway". This happens because the program is not code-signed.

DOWNLOADING
1. In Download, paste one full link per line or press Load file (Ctrl + O) to read them
   from a .txt. Inside the box, the clipboard icon pastes and the bin icon clears.
2. In Settings, choose the format (MP4 or MP3), the quality (720p, 1080p or Best), the
   subtitles and whether to download full playlists. It is remembered for next time.
3. Press Download (or Ctrl + Enter). Show activity gives the details and Stop ends it.
4. Open folder takes you to the files. With Open when done it opens on its own.

In Search you can find YouTube videos and add them to the list with Add.

WHERE FILES ARE SAVED
In the DOWNLOADS folder, next to VideoFetch.exe. Use Change folder to pick another one; it
is remembered. Existing files are never overwritten.

FILE NAMES
- YouTube and other sites: the video title.            Example: My video.mp4
- TikTok, Instagram, X and Facebook: the username.     Example: @username.mp4
- If the name already exists, the first file becomes _01 and new ones are _02, _03...
- In "File name" you can type your own. There is one box per link; if you leave it empty,
  the name is automatic.

SUBTITLES
Turn them on in Settings. An .srt file with the same name is saved next to the video, in
Spanish or English. If the site has no subtitles, VideoFetch creates them on your computer
with AI (Whisper) and translates them if needed. To translate, only the text is sent to
Google. The AI model is downloaded the first time it is used:
  Fast: about 150 MB    Normal: about 500 MB    Accurate: about 1.5 GB

REDUCE SIZE
Compresses a video you already have, so it takes up less space and looks the same.
1. In Reduce size, drag the video in or press Choose video.
2. Choose the mode. Compatible (H.264) opens in any program. Maximum saving (H.265) is
   smaller, but some programs cannot open it. Choose the resolution too.
3. Check the estimated size and press Reduce size. It can be cancelled.
"name_reduced.mp4" is saved in the same folder. The original is NEVER deleted.

FOR VIDEO EDITORS (Sony Vegas, Premiere, DaVinci...)
MP4 files always come out as H.264 + AAC, the format every editor opens. In Best quality
the video may need converting at the end, which takes longer. Your NVIDIA, Intel or AMD
graphics card is used if it is compatible.

IF A DOWNLOAD FAILS
VideoFetch retries on its own in other ways. If it still cannot do it:
- YouTube limits the connection or asks to confirm you are not a bot: this often happens
  with a VPN. Disconnect it or wait a while.
- The video is age-restricted or members-only: sign in to the site with Firefox or Chrome
  and choose that browser in Settings, Cookies. Firefox is better: Chrome must be fully
  closed before downloading. With "Don't use cookies" your browser is never used.
- A site has stopped working: press Update yt-dlp in Settings.
- The video is protected (DRM): it cannot be downloaded.
VideoFetch never stores or sends your passwords.
Program errors are written to APP\videofetch_errores.log.
Files ending in .part are unfinished downloads. You can delete them.

UPDATING VIDEOFETCH
1. In Settings, Check for updates tells you if there is a new version.
2. Download the ZIP and unzip it into another folder.
3. Copy the APP and DOWNLOADS folders from the old one into it to keep your settings and
   videos. Do not copy SISTEMA: it could bring back an older yt-dlp.

DESKTOP SHORTCUT
Right-click VideoFetch.exe, Send to, Desktop (create shortcut). On Windows 11 it may be
under "Show more options". If you move the folder, create it again.

WHAT IS IN THE FOLDER
VideoFetch
  VideoFetch.exe       Opens the program
  00_LEEME.txt         This guide in Spanish
  00_README_EN.txt     This guide
  LICENSE              License
  _internal\           Program parts. Do not touch.
  APP\                 Your settings and history (created when you open it)
  DOWNLOADS\           Your videos and audio files (created when you download)
  SISTEMA\             Updated yt-dlp and AI models (created if needed)

IF YOU USE THE SOURCE CODE INSTEAD OF THE .EXE
Only then do you need Python 3.13, FFmpeg and Node.js on the PATH. Run 02_ACTUALIZAR.cmd
once and then 01_DESCARGAR.cmd. More details: github.com/juangalisteo/videofetch

RESPONSIBLE USE
Only download your own videos or videos you have permission to download. VideoFetch does
not bypass DRM protection or access restrictions.

AUTHORS
Juan Bautista Galisteo Marqués (github.com/juangalisteo) - author and project lead
Juan Manuel Casado Triguero (github.com/juanmacasado) - collaborator
GPL-3.0-or-later license (LICENSE file).
