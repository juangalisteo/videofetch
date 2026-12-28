package com.videofetch.app

import android.app.Application
import com.yausername.ffmpeg.FFmpeg
import com.yausername.youtubedl_android.YoutubeDL

class VideoFetchApp : Application() {
    override fun onCreate() {
        super.onCreate()
        try {
            YoutubeDL.getInstance().init(this)
            FFmpeg.getInstance().init(this)
        } catch (e: Exception) {
            initError = e.message ?: e.javaClass.simpleName
        }
    }

    companion object {
        @Volatile
        var initError: String? = null
    }
}
