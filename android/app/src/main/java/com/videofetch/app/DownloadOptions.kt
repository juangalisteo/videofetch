package com.videofetch.app

object DownloadOptions {
    fun build(
        format: VideoFormat,
        quality: Quality,
        subtitles: Boolean,
        subtitleLanguage: SubtitleLanguage,
        playlist: Boolean = false,
        cookies: String? = null,
        youtubeClient: String? = null,
    ): List<Pair<String, String?>> {
        val options = mutableListOf<Pair<String, String?>>()
        options.add((if (playlist) "--yes-playlist" else "--no-playlist") to null)
        options.add("--no-mtime" to null)
        if (format == VideoFormat.MP3) {
            options.add("-f" to "ba/b")
            options.add("-x" to null)
            options.add("--audio-format" to "mp3")
            options.add("--audio-quality" to "0")
        } else {
            options.add("-f" to "bv*+ba/b")
            options.add("--merge-output-format" to "mp4")
            val sort = when (quality) {
                Quality.P720 -> "res:720,fps,vcodec:h264,acodec:aac"
                Quality.P1080 -> "res:1080,fps,vcodec:h264,acodec:aac"
                Quality.BEST -> "res,fps,vcodec:h264,acodec:aac"
            }
            options.add("-S" to sort)
        }
        if (subtitles) {
            val langs = if (subtitleLanguage == SubtitleLanguage.ES) "es,es-.*,spa.*" else "en,en-.*,eng.*"
            options.add("--write-subs" to null)
            options.add("--write-auto-subs" to null)
            options.add("--sub-langs" to langs)
            options.add("--sub-format" to "srt/vtt/best")
            options.add("--convert-subs" to "srt")
        }
        if (!cookies.isNullOrBlank()) {
            options.add("--cookies" to cookies)
        }
        if (!youtubeClient.isNullOrBlank()) {
            options.add("--extractor-args" to "youtube:player_client=$youtubeClient")
        }
        return options
    }
}
