# VideoFetch Android

Native Android app (Kotlin + Jetpack Compose + Material 3) for VideoFetch.

## Current version (v2.1.5)

- Package: `com.videofetch.app` · version `2.1.5` (`versionCode 8`) · `minSdk 24`, `targetSdk 36`.
- Engine: `io.github.junkfood02.youtubedl-android:library` + `ffmpeg` `0.18.1` (Python and FFmpeg bundled) with our own, newer yt-dlp (see *Bundled yt-dlp*).
- Share links from YouTube/TikTok/Instagram/... (share sheet) or paste them from the clipboard.
- MP4 or MP3; quality 720p / 1080p / Best, using the short side (vertical videos included).
- Optional playlist downloads with the **Lista / Playlist** toggle.
- MP4 prefers H.264 + AAC and merges into MP4, ready for mobile editors when the site offers it.
- Optional SRT subtitles from the site in Spanish or English, paired per downloaded video.
- Share again into the running app thanks to single-task share handling.
- Prevent downloads while yt-dlp is updating.
- Foreground service with notification while downloading; progress and cancel.
- Saves to `Movies/VideoFetch`, `Music/VideoFetch` or `Download/VideoFetch` (SRT) with unique names, never overwrites.
- Retries or keeps only failed links after a batch with errors.
- `Update yt-dlp` button inside the app.
- Themes: Light / Dark (original) / AMOLED / Dynamic (Material You wallpaper colors on Android 12+), persisted. Material 3 redesign with floating bottom navigation (Download, Playlists, History, Settings), grouped Settings list with bottom-sheet pickers, tonal cards, Material typography/roles, 48 dp targets, live status and system bar appearance.
- Silent yt-dlp auto-update on launch (on by default), manual update action, persistent activity history and **Cookies import** (Netscape `cookies.txt`, enable/disable/remove).
- Bundled **Outfit** (modern geometric Google Font, Google Sans-like) for Material typography and **Roboto Mono** for log text (offline; licenses in `android/licenses/`).
- Spanish and English UI; no accounts, ads or telemetry.
- Dark graphite + orange `#FF5A1F` theme and the VideoFetch icon.

## Pending

- Local AI subtitles (Whisper via ONNX): `faster-whisper`/`ctranslate2` does not run on Android.
- “Reduce size” video compression screen (FFmpeg is already bundled).
- WebView browser login (importing a `cookies.txt` file is supported).
- Release signing and AAB; current workflow builds a debug APK.
- Only `arm64-v8a` and `x86_64` ABIs in debug builds.
- Whisper AI local and Reduce-size screen remain future work.

## Build

Requirements: JDK 17+ (JDK 21 recommended), Android SDK platform 36 and build-tools 36.

```bash
cd android
export ANDROID_HOME="$HOME/Android/Sdk"
./gradlew --no-daemon testDebugUnitTest assembleDebug
```

APK debug: `android/app/build/outputs/apk/debug/app-universal-debug.apk`
APK release firmada: `android/app/build/outputs/apk/release/app-arm64-v8a-release.apk` (requiere keystore).

Firma local:

```bash
export ANDROID_KEYSTORE_PATH=/ruta/videofetch-release.jks
export ANDROID_KEYSTORE_PASSWORD=...
export ANDROID_KEY_ALIAS=videofetch
export ANDROID_KEY_PASSWORD=...
./gradlew --no-daemon assembleRelease
```

### Bundled yt-dlp

The build downloads the official yt-dlp and stops if its SHA-256 is not the expected one, so the first build needs internet. **Update it before each release**: change `ytDlpVersion` and `ytDlpSha256` at the top of `app/build.gradle.kts` (the SHA-256 is in `SHA2-256SUMS`, in the [yt-dlp releases](https://github.com/yt-dlp/yt-dlp/releases)). When the app opens after an update, it replaces the yt-dlp on the phone if it is older.

GitHub Actions workflow: `.github/workflows/android.yml` compila tests + APK debug y, si están los secrets de firma, APK release no debuggable. En cada GitHub Release publicado sube **tres APKs**:

- `VideoFetch-<version>-android-arm64-v8a-release.apk` (no debuggable, firmada): la de casi todos los móviles
- `VideoFetch-<version>-android-x86_64-release.apk` (no debuggable, firmada): emuladores y equipos Intel/AMD
- `VideoFetch-<version>-android-debug.apk` (debuggable, con las dos arquitecturas)

La release usa R8 para quitar el código que no se usa (`app/proguard-rules.pro`).

Secrets del repo: `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`.

En builds locales: `app-*-debug.apk` es debuggable; `app-*-release.apk` es no debuggable cuando se firma con el keystore.

## Structure

```
android/
  app/src/main/java/com/videofetch/app/
    MainActivity.kt          activity, tabs and navigation bar
    DownloadTab.kt           download screen
    SearchTab.kt             search screen
    TikTokWebView.kt         TikTok search inside a WebView
    VideoPlayer.kt           preview player
    PlaylistsTab.kt          playlists screen
    HistoryTab.kt            history screen
    SettingsTab.kt           settings screen
    Components.kt, Icons.kt  pieces shared by several screens
    DownloadViewModel.kt     download flow and state
    DownloadOptions.kt       yt-dlp options (editor-ready, subtitles)
    MediaStoreExporter.kt    unique names + gallery/Music/Downloads
    DownloadService.kt       foreground service + notification
    VideoFetchApp.kt         engine initialization
    BundledYtDlp.kt          replaces an older yt-dlp after updating the app
    UrlUtils.kt              link cleaning and normalization
    YouTubeErrors.kt         errors to retry and blocked connections
  app/src/test/...           unit tests
```

## Principios

- **Listo para editar**: MP4 con preferencia H.264 + AAC; 720p/1080p respetando verticales; nombres sin sobrescribir.
- **Subtítulos resueltos**: SRT de la web en ES/EN; Whisper local queda para una fase posterior.
- **Flujo simple**: compartir o pegar → formato/calidad → Descargar.
- **Privacidad**: sin cuentas, anuncios ni telemetría.
