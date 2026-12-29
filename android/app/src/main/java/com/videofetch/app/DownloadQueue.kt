package com.videofetch.app

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.isActive
import kotlinx.coroutines.withContext

/** The running download was stopped on purpose: it is not a failed link. */
class DownloadStoppedException : Exception()

/** What the queue needs from the outside. [DownloadService] provides the real one. */
interface DownloadBackend {
    /** Waits until yt-dlp can be used. Returns the error if it could not start. */
    suspend fun prepare(): String?

    fun load(): ActiveDownload?
    fun save(queue: ActiveDownload)
    fun clear()

    /** Downloads one link and returns where it was saved. Blocks until it ends. */
    fun download(url: String, queue: ActiveDownload): List<String>

    fun onStart(position: Int, total: Int)
    fun onSaved(url: String, files: List<String>)
    fun onFailed(url: String, error: Exception)
}

data class QueueResult(
    val completed: Int,
    val failedUrls: List<String>,
    val interrupted: Boolean,
    val engineError: String?,
    /** Interrupted by [DownloadQueue.pause]: the rest is still saved. */
    val paused: Boolean = false,
)

/**
 * Downloads the saved links one by one. It knows nothing about Android, so it can be tested.
 *
 * The saved queue always holds the links still to do. It is forgotten when the queue ends or the
 * user cancels, and kept if Android stops the app or yt-dlp cannot start, to resume it later.
 */
class DownloadQueue(private val backend: DownloadBackend) {
    @Volatile private var cancelRequested = false
    @Volatile private var pauseRequested = false

    /** Android wants the download to stop for now. A cancellation by the user always wins. */
    val paused: Boolean get() = pauseRequested && !cancelRequested

    /** The user does not want the rest. The caller also has to stop the running download. */
    fun cancel() {
        cancelRequested = true
    }

    /** Stops for now and keeps the rest. The caller also has to stop the running download. */
    fun pause() {
        pauseRequested = true
    }

    /** Runs the whole queue. [finish] is always called once, at the end. */
    suspend fun run(finish: suspend (QueueResult) -> Unit) {
        var completed = 0
        val failedUrls = mutableListOf<String>()
        var interrupted = false
        var engineError: String? = null
        try {
            engineError = backend.prepare()
            if (engineError != null) return
            val queue = backend.load() ?: return
            val remaining = queue.links.toMutableList()
            for ((index, url) in queue.links.withIndex()) {
                if (cancelRequested || pauseRequested || !currentCoroutineContext().isActive) {
                    interrupted = true
                    break
                }
                backend.onStart(index + 1, queue.links.size)
                try {
                    val files = backend.download(url, queue)
                    completed++
                    remaining.remove(url)
                    backend.save(queue.copy(links = remaining.toList()))
                    backend.onSaved(url, files)
                } catch (e: DownloadStoppedException) {
                    interrupted = true
                    break
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Exception) {
                    failedUrls.add(url)
                    backend.onFailed(url, e)
                }
            }
        } catch (e: CancellationException) {
            interrupted = true
            throw e
        } finally {
            withContext(NonCancellable) {
                if (cancelRequested || (!interrupted && engineError == null)) backend.clear()
                finish(
                    QueueResult(completed, failedUrls.toList(), interrupted, engineError, interrupted && paused)
                )
            }
        }
    }
}

/**
 * Tries a download with each yt-dlp client until one works. [attempt] returns null if it worked,
 * or the error. The other clients are only tried if the first error is one they can avoid.
 */
internal fun tryClients(clients: List<String?>, onRetry: () -> Unit, attempt: (String?) -> String?) {
    var firstError = ""
    var lastError = ""
    for ((index, client) in clients.withIndex()) {
        if (index > 0) onRetry()
        val error = attempt(client) ?: return
        val detail = error.takeLast(400)
        if (index == 0) {
            firstError = detail
            if (!isRetryableYouTubeError(error)) throw RuntimeException(detail)
        } else {
            lastError = detail
        }
    }
    throw RuntimeException(firstError.ifBlank { lastError })
}
