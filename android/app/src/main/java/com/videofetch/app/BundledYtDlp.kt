package com.videofetch.app

import android.content.Context
import android.content.SharedPreferences
import java.io.File

/**
 * The yt-dlp included in the app. The library only copies it if the phone has none, so after an
 * app update the old one would stay. Removing the old one first makes the library copy ours.
 */
internal object BundledYtDlp {
    // Names used by youtubedl-android to know which version it has installed.
    private const val LIBRARY_NAME = "youtubedl-android"
    private const val PREF_VERSION = "dlpVersion"
    private const val PREF_VERSION_NAME = "dlpVersionName"

    /** Prepares the library, replacing its yt-dlp if ours is newer. [init] starts the library. */
    fun install(context: Context, init: () -> Unit) {
        val folder = File(context.noBackupFilesDir, "$LIBRARY_NAME/yt-dlp")
        val prefs = context.getSharedPreferences(LIBRARY_NAME, Context.MODE_PRIVATE)
        install(folder, prefs.getString(PREF_VERSION, null), BuildConfig.YTDLP_VERSION, init) {
            prefs.edit().saveVersion(it).apply()
        }
    }

    private fun SharedPreferences.Editor.saveVersion(version: String) =
        putString(PREF_VERSION, version).putString(PREF_VERSION_NAME, "yt-dlp $version")

    /** [saveVersion] goes last: if the app is closed halfway, the next start does it again. */
    fun install(
        folder: File,
        installed: String?,
        bundled: String,
        init: () -> Unit,
        saveVersion: (String) -> Unit,
    ) {
        val replace = !File(folder, "yt-dlp").exists() || isOlder(installed, bundled)
        if (replace) folder.deleteRecursively()
        init()
        if (replace) saveVersion(bundled)
    }

    /** Compares versions such as 2026.12.12. Without one, it is the library's old yt-dlp. */
    fun isOlder(installed: String?, bundled: String): Boolean {
        val current = numbers(installed.orEmpty())
        val ours = numbers(bundled)
        for (index in 0 until maxOf(current.size, ours.size)) {
            val difference = current.getOrElse(index) { 0 } - ours.getOrElse(index) { 0 }
            if (difference != 0) return difference < 0
        }
        return false
    }

    private fun numbers(version: String): List<Int> = version.split('.').mapNotNull { it.toIntOrNull() }
}
