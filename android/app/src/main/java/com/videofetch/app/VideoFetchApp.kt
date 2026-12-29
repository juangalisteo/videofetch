package com.videofetch.app

import android.app.Application
import com.yausername.ffmpeg.FFmpeg
import com.yausername.youtubedl_android.YoutubeDL
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Deferred
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.async

class VideoFetchApp : Application() {
    override fun onCreate() {
        super.onCreate()
        // The first start after an install unpacks yt-dlp and FFmpeg, which takes several seconds.
        engine = CoroutineScope(SupervisorJob() + Dispatchers.IO).async {
            try {
                BundledYtDlp.install(this@VideoFetchApp) {
                    YoutubeDL.getInstance().init(this@VideoFetchApp)
                }
                FFmpeg.getInstance().init(this@VideoFetchApp)
                null
            } catch (e: Exception) {
                (e.message ?: e.javaClass.simpleName).also { initError = it }
            }
        }
    }

    companion object {
        private lateinit var engine: Deferred<String?>

        /** Known only once the engine has finished starting. */
        @Volatile
        var initError: String? = null
            private set

        val engineReady: Boolean get() = engine.isCompleted

        /** Waits for yt-dlp and FFmpeg to be ready. Returns the error if they could not start. */
        suspend fun awaitEngine(): String? = engine.await()
    }
}
