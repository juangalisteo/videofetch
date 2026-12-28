package com.videofetch.app

import androidx.compose.runtime.Immutable
import androidx.compose.runtime.Stable
import android.app.Application
import android.content.Context
import android.net.Uri
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.util.Locale
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.widget.Toast
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.yausername.youtubedl_android.YoutubeDL
import com.yausername.youtubedl_android.YoutubeDLRequest
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import java.io.File
import java.util.UUID
import kotlin.math.roundToInt
import org.json.JSONArray
import org.json.JSONObject

enum class VideoFormat { MP4, MP3 }
enum class Quality { P720, P1080, BEST }
enum class SubtitleLanguage { ES, EN }

private const val PREF_AUTO_UPDATE = "auto_update_ytdlp"
private const val PREF_ACTIVITY_LOG = "activity_log"
private const val PREF_COOKIES_ENABLED = "cookies_enabled"
private const val PREF_ACTIVE_DOWNLOAD = "active_download"
private const val PREF_BLUR_ENABLED = "blur_enabled"
private const val PREF_TIKTOK_SEARCH = "tiktok_search_enabled"
private const val COOKIES_FILE = "cookies.txt"
private const val MAX_COOKIES_SIZE = 2L * 1024 * 1024
private const val MAX_SHARED_TEXT = 50_000
private const val YOUTUBE_DOWNLOAD_CLIENTS = "default,ios_producer"
private const val YOUTUBE_RATE_LIMIT_FALLBACK_CLIENTS = "web_embedded,ios_producer,tv,mweb"
private val YOUTUBE_PLAYBACK_FALLBACK_CLIENTS = listOf(YOUTUBE_RATE_LIMIT_FALLBACK_CLIENTS)
private data class StreamSelection(val urls: List<String>, val fallback: Boolean)

@Immutable
data class SearchResult(
    val id: String,
    val title: String,
    val channel: String,
    val duration: String,
    val url: String,
    val thumbnailUrl: String,
)

@Immutable
data class DownloadUiState(
    val linksInput: String = "",
    val format: VideoFormat = VideoFormat.MP4,
    val quality: Quality = Quality.BEST,
    val subtitles: Boolean = false,
    val subtitleLanguage: SubtitleLanguage = SubtitleLanguage.ES,
    val playlist: Boolean = false,
    val theme: AppTheme = AppTheme.DARK,
    val blurEnabled: Boolean = true,
    val tiktokSearchEnabled: Boolean = false,
    val autoUpdateYtDlp: Boolean = true,
    val cookiesAvailable: Boolean = false,
    val cookiesEnabled: Boolean = true,
    val downloading: Boolean = false,
    val updating: Boolean = false,
    val progress: Float = 0f,
    val status: String = "",
    val log: String = "",
    val searchQuery: String = "",
    val searchResults: List<SearchResult> = emptyList(),
    val searching: Boolean = false,
    val searchError: String? = null,
    val playingResult: SearchResult? = null,
    val playbackQuality: String = "auto",
    val playbackLoading: Boolean = false,
    val playbackUrls: List<String> = emptyList(),
    val playbackFallback: Boolean = false,
    val playbackError: String? = null,
)

@Stable
class DownloadViewModel(application: Application) : AndroidViewModel(application) {
    private val app: Application get() = getApplication()
    private val prefs by lazy { app.getSharedPreferences("videofetch", Context.MODE_PRIVATE) }
    private val _state = MutableStateFlow(
        DownloadUiState(
            theme = AppTheme.fromStorage(prefs.getString("theme", null)),
            blurEnabled = prefs.getBoolean(PREF_BLUR_ENABLED, true),
            tiktokSearchEnabled = prefs.getBoolean(PREF_TIKTOK_SEARCH, false),
            autoUpdateYtDlp = prefs.getBoolean(PREF_AUTO_UPDATE, true),
            cookiesAvailable = cookiesFile().isFile,
            cookiesEnabled = prefs.getBoolean(PREF_COOKIES_ENABLED, true),
            log = prefs.getString(PREF_ACTIVITY_LOG, "") ?: "",
        )
    )
    val state: StateFlow<DownloadUiState> = _state.asStateFlow()
    private val _previewLink = MutableStateFlow<String?>(null)
    val previewLink: StateFlow<String?> = _previewLink.asStateFlow()

    private var downloadJob: Job? = null
    private var updateJob: Job? = null
    private var searchJob: Job? = null
    private var playbackJob: Job? = null
    private var prefetchJob: Job? = null
    private var prefetchKey: String? = null
    private val streamCache = mutableMapOf<String, Pair<StreamSelection, Long>>()
    @Volatile private var lastNotifiedProgress = -1
    @Volatile private var fallbackNoticeFor: String? = null
    @Volatile private var lastProgressStateAt = 0L
    private var currentProcessId: String? = null
    @Volatile private var cancelRequested = false
    private var handledInitialShare = false

    init {
        if (_state.value.autoUpdateYtDlp) autoUpdateYtDlp()
        restoreActiveDownload()
    }

    fun updateLinks(value: String) {
        _state.update { it.copy(linksInput = value) }
    }

    fun appendLinks(text: String) {
        val cleaned = text.trim().take(MAX_SHARED_TEXT)
        if (cleaned.isEmpty()) return
        _state.update {
            val current = it.linksInput.trimEnd()
            it.copy(linksInput = if (current.isEmpty()) cleaned else "$current\n$cleaned")
        }
    }

    fun clearLinks() {
        _state.update { it.copy(linksInput = "") }
    }

    fun setSubtitles(value: Boolean) {
        if (_state.value.downloading || _state.value.updating) return
        _state.update { it.copy(subtitles = value) }
    }

    fun setSubtitleLanguage(value: SubtitleLanguage) {
        if (_state.value.downloading || _state.value.updating) return
        _state.update { it.copy(subtitleLanguage = value) }
    }

    fun consumeInitialShare(text: String) {
        if (handledInitialShare || text.isBlank()) return
        handledInitialShare = true
        addSharedText(text)
    }

    fun addSharedText(text: String) {
        if (text.isBlank()) return
        val input = text.take(MAX_SHARED_TEXT)
        val links = UrlUtils.extractLinks(input)
        appendLinks(if (links.isNotEmpty()) links.joinToString("\n") else input.trim())
    }

    fun setFormat(value: VideoFormat) {
        if (_state.value.downloading || _state.value.updating) return
        _state.update { it.copy(format = value) }
    }

    fun setQuality(value: Quality) {
        if (_state.value.downloading || _state.value.updating) return
        _state.update { it.copy(quality = value) }
    }

    fun setPlaylist(value: Boolean) {
        if (_state.value.downloading || _state.value.updating) return
        _state.update { it.copy(playlist = value) }
    }

    fun setTheme(value: AppTheme) {
        prefs.edit().putString("theme", AppTheme.storageKey(value)).apply()
        _state.update { it.copy(theme = value) }
    }

    fun setTikTokSearchEnabled(value: Boolean) {
        prefs.edit().putBoolean(PREF_TIKTOK_SEARCH, value).apply()
        _state.update { it.copy(tiktokSearchEnabled = value) }
    }

    fun setBlurEnabled(value: Boolean) {
        prefs.edit().putBoolean(PREF_BLUR_ENABLED, value).apply()
        _state.update { it.copy(blurEnabled = value) }
    }

    fun setAutoUpdateYtDlp(value: Boolean) {
        prefs.edit().putBoolean(PREF_AUTO_UPDATE, value).apply()
        _state.update { it.copy(autoUpdateYtDlp = value) }
    }

    private fun cookiesFile(): File = File(app.filesDir, COOKIES_FILE)

    fun setCookiesEnabled(value: Boolean) {
        if (!_state.value.cookiesAvailable) return
        prefs.edit().putBoolean(PREF_COOKIES_ENABLED, value).apply()
        _state.update { it.copy(cookiesEnabled = value) }
    }

    fun importCookies(uri: Uri) {
        viewModelScope.launch(Dispatchers.IO) {
            val temp = File(app.cacheDir, "cookies_import.tmp")
            try {
                temp.delete()
                app.contentResolver.openInputStream(uri)?.use { input ->
                    temp.outputStream().use { output ->
                        val buffer = ByteArray(8192)
                        var total = 0L
                        while (true) {
                            val read = input.read(buffer)
                            if (read < 0) break
                            total += read
                            if (total > MAX_COOKIES_SIZE) error("file too large")
                            output.write(buffer, 0, read)
                        }
                    }
                } ?: error("empty file")
                if (temp.length() == 0L) error("empty file")
                if (!temp.readText().contains('\t')) error("not a Netscape cookies.txt")
                val target = cookiesFile()
                if (target.exists()) target.delete()
                if (!temp.renameTo(target)) {
                    temp.copyTo(target, overwrite = true)
                    temp.delete()
                }
                prefs.edit().putBoolean(PREF_COOKIES_ENABLED, true).apply()
                _state.update { it.copy(cookiesAvailable = true, cookiesEnabled = true) }
                val text = app.getString(R.string.cookies_imported)
                appendLog(text)
                showToast(text)
            } catch (e: Exception) {
                temp.delete()
                val text = app.getString(R.string.cookies_failed, e.message ?: e.javaClass.simpleName)
                appendLog(text)
                showToast(text)
            }
        }
    }

    fun removeCookies() {
        cookiesFile().delete()
        _state.update { it.copy(cookiesAvailable = false, cookiesEnabled = true) }
        val text = app.getString(R.string.cookies_removed)
        appendLog(text)
        showToast(text)
    }

    fun requestPreview(link: String) {
        val url = UrlUtils.extractLinks(link).firstOrNull() ?: link.trim()
        if (UrlUtils.youtubeVideoId(url) != null || UrlUtils.isTikTokUrl(url)) {
            _previewLink.value = url
        } else if (url.isNotEmpty()) {
            addSharedText(link)
        }
    }

    fun clearPreviewRequest() {
        _previewLink.value = null
    }

    fun searchYouTube(queryOverride: String? = null) {
        val query = (queryOverride ?: _state.value.searchQuery).trim().take(200)
        if (query.isEmpty() || _state.value.searching) return
        searchJob?.cancel()
        prefetchJob?.cancel()
        prefetchKey = null
        _state.update {
            it.copy(
                searchQuery = query,
                searching = true,
                searchError = null,
                searchResults = emptyList(),
            )
        }
        searchJob = viewModelScope.launch(Dispatchers.IO) {
            try {
                val videoId = UrlUtils.youtubeVideoId(query)
                val results = when {
                    videoId != null -> listOf(fetchYouTubeLinkResult(videoId))
                    UrlUtils.isTikTokUrl(query) -> {
                        val url = UrlUtils.extractLinks(query).firstOrNull() ?: UrlUtils.fixLink(query) ?: query
                        listOf(fetchTikTokLinkResult(url))
                    }
                    else -> {
                        val direct = try {
                            searchYouTubeDirect(query)
                        } catch (e: Exception) {
                            emptyList()
                        }
                        if (direct.isNotEmpty()) direct else searchYouTubeWithYtDlp(query)
                    }
                }
                _state.update {
                    it.copy(
                        searching = false,
                        searchResults = results,
                        searchError = if (results.isEmpty()) app.getString(R.string.search_empty) else null,
                    )
                }
                results.firstOrNull()?.let { prefetchStream(it, _state.value.playbackQuality) }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                _state.update {
                    it.copy(
                        searching = false,
                        searchError = app.getString(R.string.search_failed, e.message ?: e.javaClass.simpleName),
                    )
                }
            }
        }
    }

    private fun HttpURLConnection.readTextLimited(limit: Int = 512 * 1024): String {
        val reader = inputStream.bufferedReader(Charsets.UTF_8)
        return reader.use { input ->
            val builder = StringBuilder()
            val buffer = CharArray(4096)
            while (true) {
                val read = input.read(buffer)
                if (read < 0) break
                if (builder.length + read > limit) throw RuntimeException("Response too large")
                builder.append(buffer, 0, read)
            }
            builder.toString()
        }
    }

    private fun fetchTikTokLinkResult(url: String): SearchResult {
        var title = app.getString(R.string.tiktok_link_title)
        var channel = ""
        var thumbnail = ""
        try {
            val endpoint = URL(
                "https://www.tiktok.com/oembed?url=" + URLEncoder.encode(url, "UTF-8")
            )
            val connection = endpoint.openConnection() as HttpURLConnection
            connection.connectTimeout = 6000
            connection.readTimeout = 6000
            connection.setRequestProperty(
                "User-Agent",
                "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
            )
            if (connection.responseCode in 200..299) {
                val json = JSONObject(connection.readTextLimited(256 * 1024))
                title = json.optString("title").trim().take(300).ifBlank { title }
                channel = json.optString("author_name").trim().take(120)
                thumbnail = json.optString("thumbnail_url").trim()
                    .takeIf { it.startsWith("https://") && it.length <= 2048 }.orEmpty()
            }
        } catch (_: Exception) {
        }
        return SearchResult(
            id = url,
            title = title,
            channel = channel,
            duration = "",
            url = url,
            thumbnailUrl = thumbnail,
        )
    }

    private fun fetchYouTubeLinkResult(videoId: String): SearchResult {
        var title = app.getString(R.string.youtube_link_title)
        var channel = ""
        var thumbnail = "https://i.ytimg.com/vi/$videoId/mqdefault.jpg"
        try {
            val url = URL(
                "https://www.youtube.com/oembed?url=" +
                    URLEncoder.encode("https://www.youtube.com/watch?v=$videoId", "UTF-8") +
                    "&format=json"
            )
            val connection = url.openConnection() as HttpURLConnection
            connection.connectTimeout = 6000
            connection.readTimeout = 6000
            connection.setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 14)")
            if (connection.responseCode in 200..299) {
                val json = JSONObject(connection.readTextLimited(256 * 1024))
                title = json.optString("title").trim().take(300).ifBlank { title }
                channel = json.optString("author_name").trim().take(120)
                thumbnail = json.optString("thumbnail_url").trim()
                    .takeIf { it.startsWith("https://") && it.length <= 2048 }
                    ?: thumbnail
            }
        } catch (_: Exception) {
        }
        return SearchResult(
            id = videoId,
            title = title,
            channel = channel,
            duration = "",
            url = "https://www.youtube.com/watch?v=$videoId",
            thumbnailUrl = thumbnail,
        )
    }

    private fun searchYouTubeDirect(query: String): List<SearchResult> {
        val connection = URL(
            "https://www.youtube.com/youtubei/v1/search?key=AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8&prettyPrint=false"
        ).openConnection() as HttpURLConnection
        connection.requestMethod = "POST"
        connection.connectTimeout = 10000
        connection.readTimeout = 12000
        connection.doOutput = true
        connection.setRequestProperty("Content-Type", "application/json")
        connection.setRequestProperty("Accept-Language", "es-ES,es;q=0.9,en;q=0.8")
        connection.setRequestProperty(
            "User-Agent",
            "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        )
        val language = if (Locale.getDefault().language == "es") "es" else "en"
        val body = JSONObject().apply {
            put(
                "context",
                JSONObject().apply {
                    put(
                        "client",
                        JSONObject().apply {
                            put("clientName", "WEB")
                            put("clientVersion", "2.20240101.00.00")
                            put("hl", language)
                            put("gl", "ES")
                        },
                    )
                },
            )
            put("query", query)
        }.toString()
        connection.outputStream.use { it.write(body.toByteArray(Charsets.UTF_8)) }
        if (connection.responseCode !in 200..299) {
            throw RuntimeException("HTTP ${connection.responseCode}")
        }
        val payload = connection.readTextLimited(2_000_000)
        return parseInnertubeSearch(JSONObject(payload))
    }

    private fun parseInnertubeSearch(root: JSONObject): List<SearchResult> {
        val results = mutableListOf<SearchResult>()
        val sections = root.optJSONObject("contents")
            ?.optJSONObject("twoColumnSearchResultsRenderer")
            ?.optJSONObject("primaryContents")
            ?.optJSONObject("sectionListRenderer")
            ?.optJSONArray("contents") ?: return results
        outer@ for (i in 0 until sections.length()) {
            val items = sections.optJSONObject(i)
                ?.optJSONObject("itemSectionRenderer")
                ?.optJSONArray("contents") ?: continue
            for (j in 0 until items.length()) {
                val video = items.optJSONObject(j)?.optJSONObject("videoRenderer") ?: continue
                val id = video.optString("videoId")
                if (!UrlUtils.isValidVideoId(id)) continue
                val title = video.optJSONObject("title")
                    ?.optJSONArray("runs")?.optJSONObject(0)?.optString("text")?.trim()?.take(300)
                    ?: video.optJSONObject("title")?.optString("simpleText")?.trim()?.take(300).orEmpty()
                if (title.isEmpty()) continue
                val channel = (video.optJSONObject("ownerText")
                    ?.optJSONArray("runs")?.optJSONObject(0)?.optString("text")?.trim()
                    ?: video.optJSONObject("longBylineText")
                        ?.optJSONArray("runs")?.optJSONObject(0)?.optString("text")?.trim().orEmpty()).take(120)
                val duration = video.optJSONObject("lengthText")?.optString("simpleText")?.trim()?.take(32).orEmpty()
                results.add(
                    SearchResult(
                        id = id,
                        title = title,
                        channel = channel,
                        duration = duration,
                        url = "https://www.youtube.com/watch?v=$id",
                        thumbnailUrl = "https://i.ytimg.com/vi/$id/mqdefault.jpg",
                    )
                )
                if (results.size >= 20) break@outer
            }
        }
        return results
    }

    private fun searchYouTubeWithYtDlp(query: String): List<SearchResult> {
        val request = YoutubeDLRequest(
            "https://www.youtube.com/results?search_query=" + URLEncoder.encode(query, "UTF-8")
        )
        request.addOption("--flat-playlist")
        request.addOption("--dump-single-json")
        request.addOption("--playlist-end", 20)
        request.addOption("--no-warnings")
        request.addOption("--socket-timeout", 15)
        val response = YoutubeDL.getInstance().execute(request)
        if (response.exitCode != 0) {
            throw RuntimeException(response.err.ifBlank { response.out }.takeLast(300))
        }
        val entries = JSONObject(response.out).optJSONArray("entries") ?: JSONArray()
        return buildList {
            for (index in 0 until entries.length()) {
                val entry = entries.optJSONObject(index) ?: continue
                val id = entry.optString("id")
                if (!UrlUtils.isValidVideoId(id) || id.startsWith("UC")) continue
                val title = entry.optString("title").trim().take(300)
                if (title.isEmpty()) continue
                val channel = entry.optString("channel").ifBlank { entry.optString("uploader") }.trim().take(120)
                val seconds = entry.optDouble("duration", -1.0)
                val duration = if (seconds.isFinite() && seconds > 0) formatDuration(seconds.toInt()) else ""
                add(
                    SearchResult(
                        id = id,
                        title = title,
                        channel = channel,
                        duration = duration,
                        url = "https://www.youtube.com/watch?v=$id",
                        thumbnailUrl = "https://i.ytimg.com/vi/$id/mqdefault.jpg",
                    )
                )
            }
        }
    }

    fun addSearchResultToLinks(result: SearchResult) {
        appendLinks(result.url)
        showToast(app.getString(R.string.search_added))
    }

    fun playSearchResult(result: SearchResult) {
        startPlayback(result, _state.value.playbackQuality)
    }

    fun setPlaybackQuality(quality: String) {
        val result = _state.value.playingResult ?: return
        if (quality == _state.value.playbackQuality && _state.value.playbackUrls.isNotEmpty()) return
        startPlayback(result, quality)
    }

    private fun previewFormat(quality: String): String {
        val height = when (quality) {
            "720" -> 720
            "1080" -> 1080
            "best" -> 2160
            else -> 480
        }
        return "b[height<=$height][ext=mp4][vcodec!=none][acodec!=none]/b[height<=$height][ext=mp4]/b[height<=$height]/b[ext=mp4][vcodec!=none][acodec!=none]/b"
    }

    private fun streamKey(result: SearchResult, quality: String): String = "${result.id}:$quality"

    private fun cachedStreams(key: String): StreamSelection? {
        val entry = streamCache[key] ?: return null
        if (System.currentTimeMillis() - entry.second > 60 * 60 * 1000L) {
            streamCache.remove(key)
            return null
        }
        return entry.first
    }

    private fun isRetryableYouTubeError(message: String): Boolean {
        val text = message.lowercase()
        return "http error 429" in text || "too many requests" in text ||
            "rate limit" in text || "rate-limit" in text ||
            "sign in to confirm" in text || "not a bot" in text ||
            "use --cookies" in text || "cookies-from-browser" in text ||
            "cookies for the authentication" in text || "cookie" in text
    }

    private fun resolveStreamUrls(result: SearchResult, quality: String): StreamSelection {
        val fallbackClients = if (UrlUtils.isYouTubeUrl(result.url)) {
            YOUTUBE_PLAYBACK_FALLBACK_CLIENTS
        } else {
            emptyList()
        }
        val attempts: List<String?> = listOf(null) + fallbackClients
        var firstError = ""
        var lastError = ""
        for ((index, client) in attempts.withIndex()) {
            val request = YoutubeDLRequest(result.url)
            request.addOption("--no-warnings")
            request.addOption("--no-playlist")
            request.addOption("--no-check-formats")
            request.addOption("--socket-timeout", "15")
            request.addOption("--cache-dir", File(app.cacheDir, "yt-dlp-cache").apply { mkdirs() }.absolutePath)
            val snapshot = _state.value
            if (snapshot.cookiesEnabled && snapshot.cookiesAvailable) {
                cookiesFile().takeIf { it.isFile }?.let { request.addOption("--cookies", it.absolutePath) }
            }
            if (client != null) {
                request.addOption("--extractor-args", "youtube:player_client=$client")
            }
            request.addOption("-f", previewFormat(quality))
            request.addOption("-g")
            var fullError = ""
            var urls = emptyList<String>()
            try {
                val response = YoutubeDL.getInstance().execute(request)
                urls = response.out.lines().map { it.trim() }.filter { it.startsWith("https://") }
                if (response.exitCode == 0 && urls.isNotEmpty()) {
                    return StreamSelection(urls, fallback = index > 0)
                }
                fullError = response.err.ifBlank { response.out }
                    .ifBlank { "yt-dlp exit code ${response.exitCode}" }
            } catch (e: YoutubeDL.CanceledException) {
                throw e
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                fullError = e.message?.takeIf { it.isNotBlank() } ?: e.javaClass.simpleName
            }
            val error = fullError.takeLast(300)
            if (index == 0) {
                firstError = error
                if (!isRetryableYouTubeError(fullError)) break
            } else {
                lastError = error
            }
        }
        throw RuntimeException(firstError.ifBlank { lastError })
    }

    private fun prefetchStream(result: SearchResult, quality: String) {
        if (_state.value.playingResult != null) return
        val key = streamKey(result, quality)
        if (cachedStreams(key) != null) return
        if (prefetchKey == key && prefetchJob?.isActive == true) return
        prefetchJob?.cancel()
        prefetchKey = key
        prefetchJob = viewModelScope.launch(Dispatchers.IO) {
            try {
                val selection = resolveStreamUrls(result, quality)
                streamCache[key] = selection to System.currentTimeMillis()
                if (streamCache.size > 12) {
                    streamCache.entries.sortedBy { it.value.second }.take(streamCache.size - 12)
                        .forEach { streamCache.remove(it.key) }
                }
            } catch (_: CancellationException) {
            } catch (_: Exception) {
            }
        }
    }

    private fun startPlayback(result: SearchResult, quality: String) {
        val key = streamKey(result, quality)
        val cached = cachedStreams(key)
        if (cached != null) {
            playbackJob?.cancel()
            _state.update {
                it.copy(
                    playingResult = result,
                    playbackQuality = quality,
                    playbackLoading = false,
                    playbackUrls = cached.urls,
                    playbackFallback = cached.fallback,
                    playbackError = null,
                )
            }
            notifyPlaybackFallback(result, cached.fallback)
            return
        }
        val pendingPrefetch = if (prefetchKey == key) prefetchJob else null
        if (prefetchKey != key) {
            prefetchJob?.cancel()
            prefetchKey = null
        }
        playbackJob?.cancel()
        _state.update {
            it.copy(
                playingResult = result,
                playbackQuality = quality,
                playbackLoading = true,
                playbackUrls = emptyList(),
                playbackFallback = false,
                playbackError = null,
            )
        }
        playbackJob = viewModelScope.launch(Dispatchers.IO) {
            try {
                pendingPrefetch?.join()
                val selection = cachedStreams(key) ?: resolveStreamUrls(result, quality).also {
                    streamCache[key] = it to System.currentTimeMillis()
                }
                _state.update {
                    it.copy(
                        playbackLoading = false,
                        playbackUrls = selection.urls,
                        playbackFallback = selection.fallback,
                        playbackError = null,
                    )
                }
                notifyPlaybackFallback(result, selection.fallback)
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                _state.update {
                    it.copy(
                        playbackLoading = false,
                        playbackUrls = emptyList(),
                        playbackFallback = false,
                        playbackError = app.getString(R.string.playback_failed, e.message ?: e.javaClass.simpleName),
                    )
                }
            }
        }
    }

    private fun notifyPlaybackFallback(result: SearchResult, used: Boolean) {
        if (!used || fallbackNoticeFor == result.id) return
        fallbackNoticeFor = result.id
        showToast(app.getString(R.string.playback_fallback_notice))
    }

    fun closePlayer() {
        playbackJob?.cancel()
        _state.update {
            it.copy(
                playingResult = null,
                playbackLoading = false,
                playbackUrls = emptyList(),
                playbackFallback = false,
                playbackError = null,
            )
        }
    }

    private fun formatDuration(seconds: Int): String {
        val hours = seconds / 3600
        val minutes = (seconds % 3600) / 60
        val secs = seconds % 60
        return if (hours > 0) {
            String.format("%d:%02d:%02d", hours, minutes, secs)
        } else {
            String.format("%d:%02d", minutes, secs)
        }
    }

    fun clearLog() {
        _state.update { it.copy(log = "") }
        prefs.edit().putString(PREF_ACTIVITY_LOG, "").apply()
    }

    private fun saveActiveDownload(links: List<String>) {
        val snapshot = _state.value
        val json = JSONObject().apply {
            put("links", JSONArray(links))
            put("format", snapshot.format.name)
            put("quality", snapshot.quality.name)
            put("subtitles", snapshot.subtitles)
            put("subtitle_language", snapshot.subtitleLanguage.name)
            put("playlist", snapshot.playlist)
        }
        prefs.edit().putString(PREF_ACTIVE_DOWNLOAD, json.toString()).apply()
    }

    private fun clearActiveDownload() {
        prefs.edit().remove(PREF_ACTIVE_DOWNLOAD).apply()
    }

    private fun restoreActiveDownload() {
        val raw = prefs.getString(PREF_ACTIVE_DOWNLOAD, null) ?: return
        try {
            val json = JSONObject(raw)
            val array = json.optJSONArray("links") ?: JSONArray()
            val links = buildList {
                for (i in 0 until array.length()) {
                    val link = array.optString(i).trim()
                    if (link.isNotEmpty()) add(link)
                }
            }
            if (links.isEmpty()) {
                clearActiveDownload()
                return
            }
            val format = runCatching { VideoFormat.valueOf(json.optString("format")) }
                .getOrDefault(VideoFormat.MP4)
            val quality = runCatching { Quality.valueOf(json.optString("quality")) }
                .getOrDefault(Quality.BEST)
            val language = runCatching { SubtitleLanguage.valueOf(json.optString("subtitle_language")) }
                .getOrDefault(SubtitleLanguage.ES)
            _state.update {
                it.copy(
                    linksInput = links.joinToString("\n"),
                    format = format,
                    quality = quality,
                    subtitles = json.optBoolean("subtitles", false),
                    subtitleLanguage = language,
                    playlist = json.optBoolean("playlist", false),
                    status = app.getString(R.string.resuming_download),
                )
            }
            startDownload()
        } catch (_: Exception) {
            clearActiveDownload()
        }
    }

    fun startDownload() {
        val snapshot = _state.value
        if (snapshot.downloading || snapshot.updating) return
        val error = VideoFetchApp.initError
        if (error != null) {
            _state.update { it.copy(status = app.getString(R.string.engine_failed, error)) }
            return
        }
        val rawLines = snapshot.linksInput.lines().map { it.trim() }.filter { it.isNotEmpty() }
        val invalid = rawLines.filter { line ->
            UrlUtils.extractLinks(line).isEmpty() && UrlUtils.fixLink(line) == null
        }
        if (rawLines.isEmpty()) {
            _state.update { it.copy(status = app.getString(R.string.no_links)) }
            return
        }
        if (invalid.isNotEmpty()) {
            _state.update { it.copy(status = app.getString(R.string.invalid_links)) }
            return
        }
        val links = UrlUtils.parseLines(snapshot.linksInput)
        if (links.isEmpty()) {
            _state.update { it.copy(status = app.getString(R.string.no_links)) }
            return
        }
        cancelRequested = false
        saveActiveDownload(links)
        _state.update {
            it.copy(
                downloading = true,
                progress = 0f,
                status = app.getString(R.string.downloading, 1, links.size),
            )
        }
        lastNotifiedProgress = 0
        DownloadService.start(app, app.getString(R.string.downloading_notification), 0)
        val cookiesPath = if (snapshot.cookiesEnabled && snapshot.cookiesAvailable) {
            cookiesFile().takeIf { it.isFile }?.absolutePath
        } else {
            null
        }
        downloadJob = viewModelScope.launch(Dispatchers.IO) {
            var completed = 0
            var failures = 0
            val failedUrls = mutableListOf<String>()
            val remaining = links.toMutableList()
            var wasCancelled = false
            try {
                updateJob?.join()
                for ((index, url) in links.withIndex()) {
                    if (cancelRequested || !isActive) {
                        wasCancelled = true
                        break
                    }
                    _state.update {
                        it.copy(
                            progress = 0f,
                            status = app.getString(R.string.downloading, index + 1, links.size),
                        )
                    }
                    if (lastNotifiedProgress != 0) {
                        lastNotifiedProgress = 0
                        DownloadService.update(app, 0)
                    }
                    try {
                        val saved = downloadOne(
                            url, snapshot.format, snapshot.quality,
                            snapshot.subtitles, snapshot.subtitleLanguage, snapshot.playlist,
                            cookiesPath,
                        )
                        completed++
                        remaining.remove(url)
                        saveActiveDownload(remaining)
                        appendLog(app.getString(R.string.saved_in, saved.joinToString(", ")))
                    } catch (e: YoutubeDL.CanceledException) {
                        wasCancelled = true
                        break
                    } catch (e: CancellationException) {
                        wasCancelled = true
                        throw e
                    } catch (e: Exception) {
                        failures++
                        failedUrls.add(url)
                        appendLog("${url}: ${e.message ?: e.javaClass.simpleName}")
                    }
                }
            } finally {
                currentProcessId = null
                DownloadService.stop(app)
                if (!wasCancelled || cancelRequested) clearActiveDownload()
                val status = when {
                    wasCancelled -> app.getString(R.string.cancelled)
                    failures == 0 -> app.getString(R.string.done_status, completed, failures)
                    completed == 0 -> app.getString(R.string.failed_status, completed, failures)
                    else -> app.getString(R.string.failed_status, completed, failures)
                }
                _state.update { it.copy(downloading = false, progress = if (wasCancelled) 0f else it.progress, status = status) }
                if (!wasCancelled && failures > 0 && completed > 0) {
                    val remaining = UrlUtils.keepFailedLines(_state.value.linksInput, failedUrls)
                    if (remaining.isNotEmpty()) {
                        _state.update { it.copy(linksInput = remaining.joinToString("\n")) }
                    }
                }
            }
        }
    }

    fun cancelDownload() {
        if (!_state.value.downloading) return
        cancelRequested = true
        currentProcessId?.let { processId ->
            try {
                YoutubeDL.getInstance().destroyProcessById(processId)
            } catch (_: Exception) {
            }
        }
        downloadJob?.cancel()
    }

    private fun downloadOne(
        url: String,
        format: VideoFormat,
        quality: Quality,
        subtitles: Boolean,
        subtitleLanguage: SubtitleLanguage,
        playlist: Boolean,
        cookiesPath: String?,
    ): List<String> {
        val cacheKey = UUID.nameUUIDFromBytes(url.toByteArray()).toString()
        val cacheRoot = File(app.cacheDir, "video_fetch_tmp/$cacheKey").apply { mkdirs() }
        val clients = if (UrlUtils.isYouTubeUrl(url)) {
            listOf<String?>(
                YOUTUBE_DOWNLOAD_CLIENTS,
                YOUTUBE_RATE_LIMIT_FALLBACK_CLIENTS,
            )
        } else {
            listOf<String?>(null)
        }
        var firstError = ""
        var lastError = ""
        try {
            for ((index, client) in clients.withIndex()) {
                if (index > 0) {
                    cacheRoot.listFiles()?.forEach { it.deleteRecursively() }
                    _state.update { it.copy(progress = 0f) }
                    lastNotifiedProgress = -1
                    DownloadService.update(app, 0)
                }
                val request = YoutubeDLRequest(url)
                request.addOption("--continue")
                request.addOption("-o", File(cacheRoot, "%(title)s.%(ext)s").absolutePath)
                val options = DownloadOptions.build(
                    format, quality, subtitles, subtitleLanguage, playlist, cookiesPath, client,
                )
                for ((flag, value) in options) {
                    if (value == null) request.addOption(flag) else request.addOption(flag, value)
                }
                val processId = UUID.randomUUID().toString()
                currentProcessId = processId
                lastProgressStateAt = 0L
                var fullError = ""
                val response = try {
                    YoutubeDL.getInstance().execute(request, processId) { progress, _, _ ->
                        val fraction = (progress / 100f).coerceIn(0f, 1f)
                        val percent = (fraction * 100f).roundToInt().coerceIn(0, 100)
                        val now = SystemClock.elapsedRealtime()
                        if (fraction >= 1f || now - lastProgressStateAt >= 100L) {
                            lastProgressStateAt = now
                            _state.update { it.copy(progress = fraction) }
                        }
                        if (percent != lastNotifiedProgress) {
                            lastNotifiedProgress = percent
                            DownloadService.update(app, percent)
                        }
                    }
                } catch (e: YoutubeDL.CanceledException) {
                    throw e
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Exception) {
                    fullError = e.message?.takeIf { it.isNotBlank() } ?: e.javaClass.simpleName
                    null
                }
                if (response == null || response.exitCode != 0) {
                    if (fullError.isBlank()) {
                        fullError = response?.err?.ifBlank { response.out }
                            ?: "yt-dlp exit code ${response?.exitCode}"
                    }
                    val detail = fullError.takeLast(400)
                    if (index == 0) {
                        firstError = detail
                        if (!isRetryableYouTubeError(fullError)) throw RuntimeException(detail)
                    } else {
                        lastError = detail
                    }
                    continue
                }
                return saveDownloadedFiles(cacheRoot, format, subtitles)
            }
            throw RuntimeException(firstError.ifBlank { lastError })
        } finally {
            currentProcessId = null
            cacheRoot.deleteRecursively()
        }
    }

    private fun saveDownloadedFiles(
        cacheRoot: File,
        format: VideoFormat,
        subtitles: Boolean,
    ): List<String> {
        val files = cacheRoot.listFiles()
            ?.filter { it.isFile && it.length() > 0 && !it.name.endsWith(".part") }
            .orEmpty()
        val mediaFiles = files.filter { it.extension.lowercase() !in setOf("srt", "vtt", "ass", "lrc") }
        if (mediaFiles.isEmpty()) throw RuntimeException("yt-dlp did not create any file")
        _state.update { it.copy(status = app.getString(R.string.saving)) }
        val saved = mediaFiles.map { file ->
            MediaStoreExporter.export(app, file, format == VideoFormat.MP3)
        }.toMutableList()
        if (subtitles) {
            val srts = files.filter { it.extension.equals("srt", ignoreCase = true) }.sortedBy { it.name }
            val used = mutableSetOf<File>()
            for (media in mediaFiles) {
                val stem = media.nameWithoutExtension
                val srt = srts.firstOrNull { candidate ->
                    candidate !in used &&
                        (candidate.nameWithoutExtension == stem ||
                            candidate.name.startsWith("$stem."))
                } ?: continue
                used.add(srt)
                val targetSrt = File(cacheRoot, "$stem.srt")
                if (srt.absolutePath != targetSrt.absolutePath) {
                    targetSrt.delete()
                    srt.copyTo(targetSrt, overwrite = true)
                }
                saved.add(MediaStoreExporter.exportSubtitle(app, targetSrt))
            }
            if (used.isEmpty()) {
                appendLog(app.getString(R.string.no_subtitles))
            }
        }
        return saved
    }

    fun updateYtDlp() {
        if (_state.value.downloading || _state.value.updating) return
        val error = VideoFetchApp.initError
        if (error != null) {
            _state.update { it.copy(status = app.getString(R.string.engine_failed, error)) }
            return
        }
        _state.update { it.copy(status = app.getString(R.string.updating_ytdlp), updating = true) }
        val previous = updateJob
        updateJob = viewModelScope.launch(Dispatchers.IO) {
            previous?.join()
            performUpdate(silent = false)
        }
    }

    private fun autoUpdateYtDlp() {
        if (VideoFetchApp.initError != null) return
        if (updateJob?.isActive == true) return
        updateJob = viewModelScope.launch(Dispatchers.IO) {
            performUpdate(silent = true)
        }
    }

    private suspend fun performUpdate(silent: Boolean) {
        try {
            val result = YoutubeDL.getInstance().updateYoutubeDL(app, YoutubeDL.UpdateChannel.STABLE)
            val version = YoutubeDL.getInstance().versionName(app) ?: ""
            val text = if (result == YoutubeDL.UpdateStatus.DONE) {
                app.getString(R.string.ytdlp_updated, version)
            } else {
                app.getString(R.string.ytdlp_latest, version)
            }
            if (!silent) {
                _state.update { it.copy(status = text) }
                appendLog(text)
                showToast(text)
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            if (!silent) {
                val text = app.getString(R.string.ytdlp_failed, e.message ?: e.javaClass.simpleName)
                _state.update { it.copy(status = text) }
                appendLog(text)
                showToast(text)
            }
        } finally {
            if (!silent) _state.update { it.copy(updating = false) }
        }
    }

    private fun showToast(text: String) {
        Handler(Looper.getMainLooper()).post {
            Toast.makeText(app, text, Toast.LENGTH_LONG).show()
        }
    }

    private fun appendLog(line: String) {
        _state.update { state ->
            val next = if (state.log.isBlank()) line else "${state.log}\n$line"
            state.copy(log = next.takeLast(4000))
        }
        prefs.edit().putString(PREF_ACTIVITY_LOG, _state.value.log).apply()
    }
}
