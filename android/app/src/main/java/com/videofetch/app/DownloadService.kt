package com.videofetch.app

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.IBinder
import android.os.SystemClock
import androidx.core.app.NotificationCompat
import com.yausername.youtubedl_android.YoutubeDL
import com.yausername.youtubedl_android.YoutubeDLRequest
import java.io.File
import java.util.UUID
import kotlin.math.roundToInt
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private const val YOUTUBE_DOWNLOAD_CLIENTS = "default,ios_producer"

/** Runs the download queue. It does not depend on the screen: closing the app does not stop it. */
class DownloadService : Service() {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private var downloadJob: Job? = null
    private var lastStartId = 0
    @Volatile private var lastNotifiedProgress = -1
    @Volatile private var lastProgressStateAt = 0L
    @Volatile private var currentProcessId: String? = null
    @Volatile private var cancelRequested = false

    override fun onCreate() {
        super.onCreate()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            notificationManager().createNotificationChannel(
                NotificationChannel(CHANNEL_ID, getString(R.string.app_name), NotificationManager.IMPORTANCE_LOW)
            )
        }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        lastStartId = startId
        if (intent?.action == ACTION_CANCEL) {
            if (downloadJob == null) stopSelf(startId) else cancelDownload()
            return START_NOT_STICKY
        }
        startForeground(NOTIFICATION_ID, notification(lastNotifiedProgress.coerceAtLeast(0)))
        if (downloadJob == null) {
            cancelRequested = false
            lastNotifiedProgress = 0
            downloadJob = scope.launch { runQueue() }
        }
        return START_NOT_STICKY
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onDestroy() {
        // Not a user cancellation: the queue stays saved and resumes the next time the app opens.
        stopWork()
        scope.cancel()
        super.onDestroy()
    }

    private fun cancelDownload() {
        cancelRequested = true
        stopWork()
    }

    private fun stopWork() {
        currentProcessId?.let { processId ->
            try {
                YoutubeDL.getInstance().destroyProcessById(processId)
            } catch (_: Exception) {
            }
        }
        downloadJob?.cancel()
    }

    private suspend fun runQueue() {
        var completed = 0
        val failedUrls = mutableListOf<String>()
        var interrupted = false
        var engineError: String? = null
        try {
            if (!VideoFetchApp.engineReady) {
                DownloadTracker.report(status = getString(R.string.preparing_engine))
            }
            engineError = VideoFetchApp.awaitEngine()
            if (engineError != null) return
            DownloadTracker.updateJob?.join()
            val queue = ActiveDownload.load(this) ?: return
            val cookiesPath = cookiesFile(this).takeIf {
                it.isFile && appPrefs(this).getBoolean(PREF_COOKIES_ENABLED, true)
            }?.absolutePath
            val remaining = queue.links.toMutableList()
            for ((index, url) in queue.links.withIndex()) {
                if (cancelRequested || downloadJob?.isActive == false) {
                    interrupted = true
                    break
                }
                DownloadTracker.report(
                    progress = 0f,
                    status = getString(R.string.downloading, index + 1, queue.links.size),
                )
                notifyProgress(0)
                try {
                    val saved = downloadOne(
                        url, queue.format, queue.quality,
                        queue.subtitles, queue.subtitleLanguage, queue.playlist,
                        cookiesPath,
                    )
                    completed++
                    remaining.remove(url)
                    queue.copy(links = remaining.toList()).save(this)
                    ActivityLog.append(this, getString(R.string.saved_in, saved.joinToString(", ")))
                } catch (e: YoutubeDL.CanceledException) {
                    interrupted = true
                    break
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Exception) {
                    failedUrls.add(url)
                    ActivityLog.append(this, "${url}: ${e.message ?: e.javaClass.simpleName}")
                }
            }
        } catch (e: CancellationException) {
            interrupted = true
            throw e
        } finally {
            withContext(NonCancellable + Dispatchers.Main) {
                finishQueue(completed, failedUrls, interrupted, engineError)
            }
        }
    }

    private fun finishQueue(
        completed: Int,
        failedUrls: List<String>,
        interrupted: Boolean,
        engineError: String?,
    ) {
        currentProcessId = null
        downloadJob = null
        // If the engine did not start, the queue is kept for the next time the app opens.
        if (cancelRequested || (!interrupted && engineError == null)) ActiveDownload.clear(this)
        val status = when {
            interrupted -> getString(R.string.cancelled)
            engineError != null -> getString(R.string.engine_failed, engineError)
            failedUrls.isEmpty() -> getString(R.string.done_status, completed, 0)
            else -> getString(R.string.failed_status, completed, failedUrls.size)
        }
        DownloadTracker.finish(status, completed, failedUrls.toList(), interrupted)
        @Suppress("DEPRECATION")
        stopForeground(true)
        // Only stops if no newer start request is waiting.
        stopSelf(lastStartId)
    }

    private fun notificationManager(): NotificationManager =
        getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager

    private fun notifyProgress(progress: Int) {
        if (progress == lastNotifiedProgress) return
        lastNotifiedProgress = progress
        notificationManager().notify(NOTIFICATION_ID, notification(progress))
    }

    private fun notification(progress: Int): Notification {
        val pending = PendingIntent.getActivity(
            this, 0, Intent(this, MainActivity::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
        return NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(android.R.drawable.stat_sys_download)
            .setContentTitle(getString(R.string.app_name))
            .setContentText(
                getString(
                    R.string.downloading_notification_progress,
                    getString(R.string.downloading_notification), progress,
                )
            )
            .setContentIntent(pending)
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .setProgress(100, progress.coerceIn(0, 100), false)
            .build()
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
        val cacheRoot = File(cacheDir, "video_fetch_tmp/$cacheKey").apply { mkdirs() }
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
                    DownloadTracker.report(progress = 0f)
                    lastNotifiedProgress = -1
                    notifyProgress(0)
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
                            DownloadTracker.report(progress = fraction)
                        }
                        notifyProgress(percent)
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
        DownloadTracker.report(status = getString(R.string.saving))
        val saved = mediaFiles.map { file ->
            MediaStoreExporter.export(this, file, format == VideoFormat.MP3)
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
                saved.add(MediaStoreExporter.exportSubtitle(this, targetSrt))
            }
            if (used.isEmpty()) {
                ActivityLog.append(this, getString(R.string.no_subtitles))
            }
        }
        return saved
    }

    companion object {
        private const val CHANNEL_ID = "videofetch_downloads"
        private const val NOTIFICATION_ID = 4101
        private const val ACTION_CANCEL = "com.videofetch.app.CANCEL_DOWNLOAD"

        /** Starts the queue saved in [ActiveDownload]. */
        fun start(context: Context) {
            val intent = Intent(context, DownloadService::class.java)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                context.startForegroundService(intent)
            } else {
                context.startService(intent)
            }
        }

        fun cancel(context: Context) {
            context.startService(Intent(context, DownloadService::class.java).setAction(ACTION_CANCEL))
        }
    }
}
