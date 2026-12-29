# Changelog

**English** · [Español](CHANGELOG.es.md)

All notable changes to VideoFetch are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project follows [Semantic Versioning](https://semver.org/).

## [2.1.5] · 2026-12-29

### Changed
- Windows: the code is split into small files, with the settings and the texts kept apart. The program is used the same way as before.
- Windows: every version is always built with the same parts (FFmpeg and Python packages), so an outside update cannot break it. yt-dlp can still be updated from **Settings**.
- The `00_LEEME.txt` and `00_README_EN.txt` guides and the project page explain how to use the ready-made program, with nothing else to install.
- Version 2.1.5 across desktop, Android and documentation; Android `versionCode` 8. The Android app has no other changes.

### Fixed
- Windows: the mouse wheel now only moves the page you see. Before, it also moved the others, and Settings could open already scrolled down.
- Windows: with several links, the list of names moves one line at a time with the wheel, instead of skipping several.
- Windows: **Ctrl+Enter** no longer starts a download while a video is being reduced.
- Windows: with several links, up to four name boxes are shown at once. Before, only one was visible. The window grows so **Download** stays in sight.
- Windows: in **History** and **Reduce size**, long names are shortened in the middle and no longer cover the buttons. Sentences that do not fit go on to another line.

## [2.1.4] · 2026-12-29

Also includes everything in 2.1.3, which was only released as a test version.

### Added
- Windows: **Don't use cookies** option in **Settings → Cookies**, so VideoFetch never uses your browser session. Firefox is still the default.
- Windows and Android: if YouTube limits downloads or asks to confirm you are not a bot, VideoFetch retries on its own in a different way and tells you.
- Android: if a download reaches the limit of 6 hours a day that Android 15 and later set while the app is closed, it is paused and you are notified. Opening the app continues from the same point.

### Changed
- Android: the APK is less than half the size (from 119 to 57 MB). There is now one per architecture: `arm64-v8a` for almost every phone and `x86_64` for emulators and Intel/AMD devices.
- Android: bundles yt-dlp 2026.12.12 and, after updating the app, replaces the one on the phone if it is older.
- Android: the first launch no longer freezes for about 13 seconds. The download engine is prepared in the background.
- Android: Settings and lists scroll more smoothly.
- Windows and Android: more security checks on updates, links, temporary files and the web pages the app opens.
- Version 2.1.4 across desktop, Android and documentation; Android `versionCode` 7.

### Fixed
- Android: closing and reopening the app during a download no longer starts it twice.
- Android: the app no longer closes with an error when it reaches that 6-hour limit.
- Android: if YouTube blocks the connection, the app explains it and says what to do, instead of showing a technical error cut short.
- Android: the blur switch is shown disabled, with the reason, when it has no effect (AMOLED theme, or Android 11 and earlier).
- Windows: the history finds files that are renamed when another video with the same name is downloaded.
- Windows: the window no longer freezes when loading a video in **Reduce size**.
- Windows: the English 720p text said it takes up much more space, when it is the opposite.

## [2.1.3] · 2026-12-28

### Added
- Windows **Search** page in the Fluent 2 sidebar: YouTube search through yt-dlp (`ytsearch12`), result cards with thumbnail, title, channel and duration, and **Add** to the download queue.
- Android experimental TikTok WebView search now detects **captcha** and **login** requirements, shows a clear inline hint, persists WebView cookies/DOM storage and flushes cookies on page load.

### Changed
- Windows requires `pillow` for search thumbnails (added to `requirements.txt` and `02_ACTUALIZAR.cmd` package list).
- Version 2.1.3 across desktop, Android and documentation; Android `versionCode` 6.

## [2.1.2] · 2026-12-28

### Added
- Android **swipe between tabs** with a `HorizontalPager` (Descargar, Buscar, Listas, Historial, Ajustes), synchronized with the bottom navigation and top bar.
- **Predictive back animations**: `enableOnBackInvokedCallback` and `PredictiveBackHandler` for tab back and player close, with progressive scale/alpha while dragging; system predictive back-to-home inherited from Android.
- **Open with VideoFetch** for YouTube and TikTok links: YouTube links open in Search preview; TikTok links show title, author and thumbnail via oEmbed and play internally with yt-dlp/ExoPlayer.
- **Experimental TikTok WebView search** in Settings → Experimental (off by default): YouTube/TikTok selector in Search, visible WebView for captcha/login, JS extraction of video cards, internal preview and add-to-download.
- **Faster internal YouTube player**: prefetch of the first search/direct-link result, in-memory URL cache per video and quality, joining in-flight prefetch, yt-dlp cache dir and `--no-check-formats`, and YT cookies support.
- **Improved About**: GPL-3.0-or-later open-source line, clickable source code link and authors; removed “no accounts/no ads/no telemetry” from Android and updated Windows footer to GPL-3.0-or-later.

### Changed
- Version 2.1.2 across desktop, Android and documentation; Android `versionCode` 5.
- Unified release: Windows portable EXE and Android APKs ship together.

### Fixed
- Android Open-with intent filters for YouTube/TikTok and preview from running app via `onNewIntent`.
- Search preview errors and state reset when opening links from other apps.

## [2.1.1] · 2026-12-28

### Added
- Android **Search** recognizes YouTube links (`watch?v=`, `youtu.be`, `/shorts/`, `/live/`, `/embed/`): shows title, channel and thumbnail via oEmbed as a single result card to preview before downloading or add to the download list.
- Search placeholder and empty state now mention pasting a YouTube link.

### Changed
- Unified release line: Windows portable EXE and Android APKs ship together in one `v2.1.1` release.
- Android `versionCode` 4 and version 2.1.1 across desktop, Android and documentation.

## [2.1.0] · 2026-12-28

### Added
- **New VideoFetch logo** (Play → Download): Windows `.ico`, window icon, Android launcher and adaptive/monochrome icons, in-app brand mark and README banners.
- Android **YouTube search** tab: fast direct InnerTube search with automatic yt-dlp fallback, thumbnails, title, channel, duration and **Add** to the download list.
- Android **internal video player** with ExoPlayer/Media3: no WebView or YouTube app; full-screen centered overlay, orientation changes, keep-screen-on, custom controls, double-tap sides for −10 s / +10 s, tap center for play/pause and quality picker (Auto 480p / 480p / 720p / 1080p), plus **Add to download** from the player.
- Android **background-safe downloads**: active queue is persisted and resumed after an unexpected close, partial files continue, and Back while downloading minimizes instead of closing.
- Android **download progress**: real progress bar and percentage in the notification and in the Download card.
- Android **blur**: frosted top bar over scrolled content and floating bottom navigation (Haze), with a Settings switch **Blur** enabled by default; solid fallback on Android < 12.
- Android **Search performance**: local search field state, immutable result model, fixed-size Coil requests, flat result cards, lazy content types and reduced blur cost.
- Android **Settings**: new blur switch; corrected duplicated labels and missing `Historial`/`Listas` headings; clearer helper texts.

### Changed
- Version 2.1.0 across desktop, Android and documentation; Android `versionCode` 3.
- Android navigation and player use custom controls with own icons and Outfit/Roboto Mono typography.

### Fixed
- Light theme glass navigation colours and shadow.
- Player touches no longer leak to search results (no accidental video loads during playback).
- Duplicate link hint placeholder and middle-dot phrasing fixed.
- Duplicate `Historial`/`Listas` title inside cards removed.
- Android back now returns to the previous tab; player back closes playback first.

## [2.0.0] · 2026-12-28

### Added
- **Native Android app** in `android/`: Kotlin, Jetpack Compose and Material 3 with `youtubedl-android`
  and bundled FFmpeg. Share/paste links, editor-ready MP4 (H.264 + AAC), MP3, 720p/1080p/Best,
  playlists, SRT subtitles ES/EN, foreground downloads with notification, MediaStore output with
  unique names, failed-link retry and in-app yt-dlp update.
- Android releases include both **debuggable debug APK** and **signed non-debuggable release APK**.
- **Theme selector: Light / Dark (original) / AMOLED** on Windows and Android, remembered in settings; Android adds **Dynamic** (Material You wallpaper colors on Android 12+).
- Android UI reimagined with Material 3: floating bottom navigation with Download, Playlists, History and Settings; focused home screen with only links, summary and download action; tonal cards and Material typography/roles.
- Android **Cookies import**: pick a Netscape `cookies.txt` file, enable/disable it and remove it from Settings; yt-dlp uses it for private or restricted videos.
- Android bundles **Outfit** (modern geometric Google Font, Google Sans-like) for all Material typography and **Roboto Mono** for log text, working offline; license files in `android/licenses/`.
- Android Settings rebuilt as a grouped Material list with bottom-sheet pickers for format, quality, subtitle language and theme; engine section holds silent auto-update on launch (default on) and manual yt-dlp update; persistent activity history.
- Android **YouTube search** tab using yt-dlp flat search (updated automatically on launch), result cards and internal ExoPlayer preview without opening YouTube or a WebView.
- Windows **portable executable** `VideoFetch.exe` (`VideoFetch-2.0.0-windows-x64.zip`): PyInstaller bundle with Python, yt-dlp, FFmpeg/ffprobe and Node included; no Python install needed. Built on GitHub Actions.
- Windows: **full Fluent 2 redesign in Tkinter** with a NavigationView sidebar (Download, Reduce size, History, Settings), page headers, 8 px cards, Segoe UI Variable typography, Fluent switches and focus rings.
- Windows Settings rebuilt from scratch: grouped settings cards with clickable picker rows and Fluent choice dialogs for format, quality, subtitle language, AI model, theme, language and browser cookies; maintenance actions in their own card.
- Windows: **History** is now a page inside the app; main Download page focuses on links, file names, destination and the primary action.
- Windows: Fluent-inspired keyboard focus and visible focus rings on buttons, segmented selectors
  and toggles; improved contrast for secondary text.
- Android: Material 3 `SegmentedButton`, `FilterChip`, 48 dp touch targets, live-region status,
  center max-width layout for tablets/foldables and light/dark system bar icons.
- Android playlist support, share-again into the running app and SRT pairing per downloaded video.
- Toast after **Update yt-dlp** on Android (and Windows dialog) saying whether a new version was installed or it was already up to date; Android also auto-updates yt-dlp silently on launch by default.

### Changed
- Version 2.0.0 across desktop, Android and documentation.
- Light theme uses an accessible darker orange for text/focus; brand orange remains for fills.
- Android layout replaces custom stretched pills with Material `FilterChip`, fixing the oversized
  **Lista** button on small screens.

### Fixed
- Android **Lista** button no longer stretches across the screen inside the scroll container.
- Reduced clutter and improved touch accessibility on Android.
- Android version code bumped to 2 for the new release line.

## [1.4.0] · 2026-12-28

### Added
- **Check for updates** and **Update yt-dlp** buttons in the window header. The check is manual and
  only asks GitHub for the latest release; no telemetry.
- **Destination folder** configurable with **Change folder**, remembered for next time, plus an
  **Open when done** toggle.
- **History** button with the last 50 downloads: open folder/file, reuse link, remove one entry or
  clear history. Stored only on the computer.
- Optional **playlist** downloads with the **Playlist** toggle (or `--playlist` in the console).
- Subtitles in Spanish or English regardless of the window language, and Whisper model selection:
  **Fast** (`base`), **Normal** (`small`) or **Accurate** (`medium`).
- Reduce size: choose **Original**, **1080p** or **720p** output resolution.
- When a batch ends with some failed links, downloaded ones are removed from the list and only the
  failed ones remain for retry.
- Download speed and remaining time in the status line; progress in the window title.
- **Tools** button and `--check` show yt-dlp, FFmpeg, ffprobe and Node versions/paths.
- Console: `--output`/`--destino`, `--srt-lang` and `--whisper-model`; accept uppercase schemes and
  comma/semicolon-separated links.
- **Load file** button and `Ctrl+O` load links from a `.txt`; `Ctrl+A` selects all links.
- The window remembers its size/position and the last format (MP4/MP3).
- **Open file** buttons in History and Reduce size results.

### Changed
- The activity log no longer gets an extra blank line when switching language.
- `02_ACTUALIZAR.cmd` remains for full updates; the window can update yt-dlp alone.

### Fixed
- `--lang=en` was ignored in the console.
- Stop and Ctrl+C now kill FFmpeg during editor conversion and other long steps.
- Reduce size: stale estimates can no longer appear when changing video or mode; test encodes are
  written to a temporary file and cancelled promptly.
- Renaming a video to `_01` no longer overwrites an existing `.srt`.
- Link counter and name boxes treat normalized duplicate links as one.
- More robust FFmpeg process cleanup, invalid Whisper model names and UTF-16 link files.

## [1.3.0] · 2026-12-05

### Added
- **"Reduce size" button**, next to "Show activity". It opens a screen to compress a video that is
  already on your computer:
  - drag the video in or pick it with "Choose video"; it shows its picture, size, resolution,
    duration and format;
  - two modes: **Compatible (H.264)**, which opens in any program, and **Maximum saving (H.265)**,
    which is smaller but some programs cannot open it. The last mode chosen is remembered;
  - before starting it shows the estimated size, based on how compressed the video already is, and
    warns when the saving will be small;
  - it uses an NVIDIA, Intel or AMD graphics card when available, otherwise the processor. It can be
    cancelled;
  - it saves `name_reduced.mp4` in the same folder and **never deletes the original**. If the copy
    is almost as big, it is not kept and you are told;
  - in Maximum saving it adds a frame of the video as cover art, so Windows shows a thumbnail
    without the paid HEVC extension;
  - when it finishes it compares before, now and the space saved.
- `02_ACTUALIZAR.cmd` also installs `tkinterdnd2`, needed to drag videos in. Without it the screen
  still works with the "Choose video" button.

### Changed
- Pasting links (paste icon or Ctrl+V) keeps only the links, one per line: useful for text copied
  from Telegram with the date and name in front.

## [1.2.0] · 2026-10-31

### Added
- **SRT subtitles button** next to the quality buttons (small; red when off, green when on,
  remembered). It saves `name.srt` next to the video, in the window's language:
  - first, the site's own subtitles (YouTube, including its automatic translation, and TikTok);
  - if the site has none (Instagram, X, TikTok without captions…), they are **created with AI
    (Whisper)** on your computer, using an NVIDIA card when available, and translated if needed.
- Console mode: `--srt`.
- `02_ACTUALIZAR.cmd` also installs the AI parts (faster-whisper, deep-translator) and saves
  its output to `APP/videofetch_actualizar.log`.

### Changed
- **License changed from MIT to GPL-3.0-or-later**, agreed by both authors.
  Versions 1.0.0 and 1.1.0 remain available under MIT.
- `01_DESCARGAR.cmd` detects a first run without yt-dlp and offers to install it
  (before, the window simply did not open until `02_ACTUALIZAR.cmd` was run).
- Clearer messages when there are no links or a link is not valid (it shows which one).
- The links box keeps a fixed height of 5 lines; extra lines scroll inside it and the
  line being typed is always visible. Hiding the activity shrinks the window back.
- The last quality chosen (720p / 1080p / Best) is remembered for the next time.
- Links pasted without `https://` (`youtube.com/...`, `youtu.be/...`) are accepted.

## [1.1.0] · 2026-10-30

### Added
- **ES / EN language selector** at the top, left of the version. It switches the whole
  window instantly without losing what you typed (links, format, quality, names and activity).
- On first launch it follows the Windows language; after that it remembers your choice.
- Every text (window, dialogs, activity and console mode) lives in `APP/idiomas.py`.
- English console mode with `--lang en` (and `--name` as an alias of `--nombre`).
- Window error log in `APP/videofetch_errores.log`.
- README, changelog and quick guide (`00_README_EN.txt`) in English.

### Changed
- Code comments and docstrings translated to English (no code changes).

## [1.0.0] · 2026-10-30

First public release.

### Added
- Desktop window (Tkinter) with a graphite and `#FF5A1F` orange design.
- Download several links at once (one per line, duplicates skipped).
- **MP4** and **MP3** formats (MP3 with cover art).
- **720p**, **1080p** and **Best** quality, vertical videos included.
- MP4 always in **H.264 + AAC**, compatible with video editors; conversion
  uses the graphics card (NVIDIA, Intel or AMD) when available.
- Automatic names (title or `@username`), never overwriting (`_01`, `_02`…).
- Optional custom name for each link.
- Automatic retries: incognito mode and Firefox or Chrome cookies.
- Clear warnings for DRM and unsupported sites.
- *Show activity* panel with progress, resolution obtained and a *Stop* button.
- Console mode (`APP\descargador.py`).
- `01_DESCARGAR`, `02_ACTUALIZAR` and `03_CREAR_ACCESO_DIRECTO` launchers.
