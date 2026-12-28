package com.videofetch.app

import android.content.Context
import android.content.SharedPreferences
import java.io.File
import org.json.JSONArray
import org.json.JSONObject

internal const val PREF_COOKIES_ENABLED = "cookies_enabled"
private const val PREF_ACTIVE_DOWNLOAD = "active_download"
private const val COOKIES_FILE = "cookies.txt"

internal fun appPrefs(context: Context): SharedPreferences =
    context.applicationContext.getSharedPreferences("videofetch", Context.MODE_PRIVATE)

internal fun cookiesFile(context: Context): File = File(context.filesDir, COOKIES_FILE)

/** The pending queue, saved so that it can be resumed after an unexpected close. */
data class ActiveDownload(
    val links: List<String>,
    val format: VideoFormat,
    val quality: Quality,
    val subtitles: Boolean,
    val subtitleLanguage: SubtitleLanguage,
    val playlist: Boolean,
) {
    fun save(context: Context) {
        val json = JSONObject().apply {
            put("links", JSONArray(links))
            put("format", format.name)
            put("quality", quality.name)
            put("subtitles", subtitles)
            put("subtitle_language", subtitleLanguage.name)
            put("playlist", playlist)
        }
        appPrefs(context).edit().putString(PREF_ACTIVE_DOWNLOAD, json.toString()).apply()
    }

    companion object {
        /** Returns the saved queue, or null (and forgets it) if it is empty or unreadable. */
        fun load(context: Context): ActiveDownload? {
            val raw = appPrefs(context).getString(PREF_ACTIVE_DOWNLOAD, null) ?: return null
            val saved = runCatching {
                val json = JSONObject(raw)
                val array = json.optJSONArray("links") ?: JSONArray()
                ActiveDownload(
                    links = (0 until array.length()).map { array.optString(it).trim() }
                        .filter { it.isNotEmpty() },
                    format = runCatching { VideoFormat.valueOf(json.optString("format")) }
                        .getOrDefault(VideoFormat.MP4),
                    quality = runCatching { Quality.valueOf(json.optString("quality")) }
                        .getOrDefault(Quality.BEST),
                    subtitles = json.optBoolean("subtitles", false),
                    subtitleLanguage = runCatching {
                        SubtitleLanguage.valueOf(json.optString("subtitle_language"))
                    }.getOrDefault(SubtitleLanguage.ES),
                    playlist = json.optBoolean("playlist", false),
                )
            }.getOrNull()?.takeIf { it.links.isNotEmpty() }
            if (saved == null) clear(context)
            return saved
        }

        fun clear(context: Context) {
            appPrefs(context).edit().remove(PREF_ACTIVE_DOWNLOAD).apply()
        }
    }
}
