package com.videofetch.app

import android.content.Context
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update

data class DownloadStatus(
    val running: Boolean = false,
    val progress: Float = 0f,
    val status: String = "",
    val completed: Int = 0,
    val failedUrls: List<String> = emptyList(),
    val cancelled: Boolean = false,
    /** Android stopped it: the rest of the queue is saved and goes on when the app opens. */
    val paused: Boolean = false,
)

/**
 * Process-wide state of the download queue. [DownloadService] does the work and outlives the
 * screen, so a new screen reads from here instead of starting the same queue again.
 */
object DownloadTracker {
    private val _state = MutableStateFlow(DownloadStatus())
    val state: StateFlow<DownloadStatus> = _state.asStateFlow()

    /** yt-dlp update in progress, if any: a download waits for it before starting. */
    @Volatile
    var updateJob: Job? = null

    /** Reserves the queue. Returns false if a download is already running. */
    fun tryBegin(status: String): Boolean {
        while (true) {
            val current = _state.value
            if (current.running) return false
            if (_state.compareAndSet(current, DownloadStatus(running = true, status = status))) return true
        }
    }

    fun report(progress: Float? = null, status: String? = null) {
        _state.update {
            it.copy(progress = progress ?: it.progress, status = status ?: it.status)
        }
    }

    fun finish(
        status: String,
        completed: Int,
        failedUrls: List<String>,
        cancelled: Boolean,
        paused: Boolean = false,
    ) {
        _state.update {
            it.copy(
                running = false,
                progress = if (cancelled) 0f else it.progress,
                status = status,
                completed = completed,
                failedUrls = failedUrls,
                cancelled = cancelled,
                paused = paused,
            )
        }
    }
}

/** Activity log shared by the screen and the download service. */
object ActivityLog {
    private const val PREF_ACTIVITY_LOG = "activity_log"
    private const val MAX_LENGTH = 4000
    private var loaded = false
    private val _text = MutableStateFlow("")

    @Synchronized
    fun text(context: Context): StateFlow<String> {
        if (!loaded) {
            _text.value = appPrefs(context).getString(PREF_ACTIVITY_LOG, "") ?: ""
            loaded = true
        }
        return _text.asStateFlow()
    }

    @Synchronized
    fun append(context: Context, line: String) {
        val current = text(context).value
        save(context, (if (current.isBlank()) line else "$current\n$line").takeLast(MAX_LENGTH))
    }

    @Synchronized
    fun clear(context: Context) {
        text(context)
        save(context, "")
    }

    private fun save(context: Context, value: String) {
        _text.value = value
        appPrefs(context).edit().putString(PREF_ACTIVITY_LOG, value).apply()
    }
}
