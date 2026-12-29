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
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private const val YOUTUBE_DOWNLOAD_CLIENTS = "default,ios_producer"

/**
 * Runs the [DownloadQueue] with yt-dlp, the notification and the saved files.
 * It does not depend on the screen: closing the app does not stop it.
 */
class DownloadService : Service(), DownloadBackend {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private var downloadJob: Job? = null
    private var queue: DownloadQueue? = null
    private var lastStartId = 0
    @Volatile private var lastNotifiedProgress = -1
    @Volatile private var lastProgressStateAt = 0L
    @Volatile private var currentProcessId: String? = null
    @Volatile private var cookiesPath: String? = null
    @Volatile private var youTubeBlocked = false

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
        notificationManager().cancel(PAUSED_NOTIFICATION_ID)
        startForeground(NOTIFICATION_ID, notification(lastNotifiedProgress.coerceAtLeast(0)))
        if (downloadJob == null) {
            lastNotifiedProgress = 0
            val newQueue = DownloadQueue(this)
            queue = newQueue
            downloadJob = scope.launch {
                newQueue.run { result -> withContext(Dispatchers.Main) { finishQueue(result) } }
            }
        }
        return START_NOT_STICKY
    }

    override fun onBind(intent: Intent?): IBinder? = null

    /**
     * Android 15 and later only allow 6 hours a day of downloads with the app closed, and close
     * the app with an error if the service does not stop within a few seconds.
     */
    override fun onTimeout(startId: Int, fgsType: Int) {
        queue?.pause()
        stopWork()
        stopSelf()
    }

    override fun onDestroy() {
        // Not a user cancellation: the queue stays saved and resumes the next time the app opens.
        stopWork()
        scope.cancel()
        super.onDestroy()
    }

    private fun cancelDownload() {
        queue?.cancel()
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

    override suspend fun prepare(): String? {
        if (!VideoFetchApp.engineReady) {
            DownloadTracker.report(status = getString(R.string.preparing_engine))
        }
        VideoFetchApp.awaitEngine()?.let { return it }
        DownloadTracker.updateJob?.join()
        return null
    }

    override fun load(): ActiveDownload? {
        youTubeBlocked = false
        cookiesPath = cookiesFile(this).takeIf {
            it.isFile && appPrefs(this).getBoolean(PREF_COOKIES_ENABLED, true)
        }?.absolutePath
        return ActiveDownload.load(this)
    }

    override fun save(queue: ActiveDownload) = queue.save(this)

    override fun clear() = ActiveDownload.clear(this)

    override fun onStart(position: Int, total: Int) {
        DownloadTracker.report(progress = 0f, status = getString(R.string.downloading, position, total))
        notifyProgress(0)
    }

    override fun onSaved(url: String, files: List<String>) =
        ActivityLog.append(this, getString(R.string.saved_in, files.joinToString(", ")))

    override fun onFailed(url: String, error: Exception) {
        val text = if (error is YouTubeBlockedException) {
            youTubeBlocked = true
            getString(R.string.youtube_blocked)
        } else {
            error.message ?: error.javaClass.simpleName
        }
        ActivityLog.append(this, "$url: $text")
    }

    private fun finishQueue(result: QueueResult) {
        currentProcessId = null
        downloadJob = null
        queue = null
        val failures = result.failedUrls.size
        val status = when {
            result.paused -> getString(R.string.download_paused)
            result.interrupted -> getString(R.string.cancelled)
            result.engineError != null -> getString(R.string.engine_failed, result.engineError)
            failures == 0 -> getString(R.string.done_status, result.completed, 0)
            else -> getString(R.string.failed_status, result.completed, failures) +
                if (youTubeBlocked) "\n\n" + getString(R.string.youtube_blocked) else ""
        }
        DownloadTracker.finish(
            status, result.completed, result.failedUrls, result.interrupted, result.paused,
        )
        if (result.paused) {
            ActivityLog.append(this, status)
            notificationManager().notify(PAUSED_NOTIFICATION_ID, pausedNotification(status))
        }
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

    private fun baseNotification(): NotificationCompat.Builder {
        val pending = PendingIntent.getActivity(
            this, 0, Intent(this, MainActivity::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
        return NotificationCompat.Builder(this, CHANNEL_ID)
            .setContentTitle(getString(R.string.app_name))
            .setContentIntent(pending)
    }

    private fun pausedNotification(text: String): Notification =
        baseNotification()
            .setSmallIcon(android.R.drawable.stat_sys_warning)
            .setContentText(text)
            .setStyle(NotificationCompat.BigTextStyle().bigText(text))
            .setAutoCancel(true)
            .build()

    private fun notification(progress: Int): Notification =
        baseNotification()
            .setSmallIcon(android.R.drawable.stat_sys_download)
            .setContentText(
                getString(
                    R.string.downloading_notification_progress,
                    getString(R.string.downloading_notification), progress,
                )
            )
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .setProgress(100, progress.coerceIn(0, 100), false)
            .build()

    override fun download(url: String, queue: ActiveDownload): List<String> {
        val cacheKey = UUID.nameUUIDFromBytes(url.toByteArray()).toString()
        val cacheRoot = File(cacheDir, "video_fetch_tmp/$cacheKey").apply { mkdirs() }
        val youTube = UrlUtils.isYouTubeUrl(url)
        val clients = if (youTube) {
            listOf<String?>(
                YOUTUBE_DOWNLOAD_CLIENTS,
                YOUTUBE_RATE_LIMIT_FALLBACK_CLIENTS,
            )
        } else {
            listOf<String?>(null)
        }
        val onRetry = {
            cacheRoot.listFiles()?.forEach { it.deleteRecursively() }
            DownloadTracker.report(progress = 0f)
            lastNotifiedProgress = -1
            notifyProgress(0)
        }
        var downloaded = false
        try {
            tryClients(clients, youTube, onRetry) { client -> runYtDlp(url, queue, cacheRoot, client) }
            downloaded = true
            return saveDownloadedFiles(cacheRoot, queue.format, queue.subtitles)
        } finally {
            currentProcessId = null
            // A half-finished file is only kept when paused, to go on from there.
            if (downloaded || this.queue?.paused != true) cacheRoot.deleteRecursively()
        }
    }

    /** Runs yt-dlp once. Returns null if it worked, or the error. */
    private fun runYtDlp(
        url: String,
        queue: ActiveDownload,
        cacheRoot: File,
        client: String?,
    ): String? {
        val request = YoutubeDLRequest(url)
        request.addOption("--continue")
        request.addOption("-o", File(cacheRoot, "%(title)s.%(ext)s").absolutePath)
        val options = DownloadOptions.build(
            queue.format, queue.quality, queue.subtitles, queue.subtitleLanguage, queue.playlist,
            cookiesPath, client,
        )
        for ((flag, value) in options) {
            if (value == null) request.addOption(flag) else request.addOption(flag, value)
        }
        val processId = UUID.randomUUID().toString()
        currentProcessId = processId
        lastProgressStateAt = 0L
        val response = try {
            YoutubeDL.getInstance().execute(request, processId) { progress, _, _ -> onProgress(progress) }
        } catch (_: YoutubeDL.CanceledException) {
            throw DownloadStoppedException()
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            return e.message?.takeIf { it.isNotBlank() } ?: e.javaClass.simpleName
        }
        return if (response.exitCode == 0) null else response.err.ifBlank { response.out }
    }

    private fun onProgress(progress: Float) {
        val fraction = (progress / 100f).coerceIn(0f, 1f)
        val now = SystemClock.elapsedRealtime()
        if (fraction >= 1f || now - lastProgressStateAt >= 100L) {
            lastProgressStateAt = now
            DownloadTracker.report(progress = fraction)
        }
        notifyProgress((fraction * 100f).roundToInt().coerceIn(0, 100))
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
        private const val PAUSED_NOTIFICATION_ID = 4102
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
