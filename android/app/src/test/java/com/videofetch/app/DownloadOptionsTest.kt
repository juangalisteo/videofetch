package com.videofetch.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class DownloadOptionsTest {
    private fun List<Pair<String, String?>>.valueOf(flag: String): String? =
        firstOrNull { it.first == flag }?.second

    private fun List<Pair<String, String?>>.has(flag: String): Boolean =
        any { it.first == flag }

    @Test
    fun videoOptionsPreferEditorFriendlyCodecs() {
        val options = DownloadOptions.build(VideoFormat.MP4, Quality.P720, false, SubtitleLanguage.ES)
        assertEquals("bv*+ba/b", options.valueOf("-f"))
        assertEquals("mp4", options.valueOf("--merge-output-format"))
        val sort = options.valueOf("-S")
        assertTrue(sort!!.contains("res:720"))
        assertTrue(sort.contains("vcodec:h264"))
        assertTrue(sort.contains("acodec:aac"))
        assertFalse(options.has("-x"))
        assertTrue(options.has("--no-playlist"))
    }

    @Test
    fun audioOptionsExtractMp3() {
        val options = DownloadOptions.build(VideoFormat.MP3, Quality.BEST, false, SubtitleLanguage.EN)
        assertEquals("ba/b", options.valueOf("-f"))
        assertTrue(options.has("-x"))
        assertEquals("mp3", options.valueOf("--audio-format"))
        assertFalse(options.has("--merge-output-format"))
        assertFalse(options.has("--write-subs"))
    }

    @Test
    fun playlistOptionTogglesFlag() {
        val off = DownloadOptions.build(VideoFormat.MP4, Quality.BEST, false, SubtitleLanguage.ES, playlist = false)
        assertTrue(off.has("--no-playlist"))
        assertFalse(off.has("--yes-playlist"))
        val on = DownloadOptions.build(VideoFormat.MP4, Quality.BEST, false, SubtitleLanguage.ES, playlist = true)
        assertTrue(on.has("--yes-playlist"))
        assertFalse(on.has("--no-playlist"))
    }

    @Test
    fun cookieFileIsPassedOnlyWhenConfigured() {
        val withCookies = DownloadOptions.build(
            VideoFormat.MP4, Quality.BEST, false, SubtitleLanguage.ES,
            cookies = "/data/user/0/com.videofetch.app/files/cookies.txt",
        )
        assertEquals("/data/user/0/com.videofetch.app/files/cookies.txt", withCookies.valueOf("--cookies"))
        val without = DownloadOptions.build(VideoFormat.MP4, Quality.BEST, false, SubtitleLanguage.ES)
        assertFalse(without.has("--cookies"))
    }

    @Test
    fun youtubeClientAddsExtractorArgsOnlyWhenRequested() {
        val withClient = DownloadOptions.build(
            VideoFormat.MP4, Quality.BEST, false, SubtitleLanguage.ES,
            youtubeClient = "tv",
        )
        assertEquals("youtube:player_client=tv", withClient.valueOf("--extractor-args"))
        val without = DownloadOptions.build(VideoFormat.MP4, Quality.BEST, false, SubtitleLanguage.ES)
        assertFalse(without.has("--extractor-args"))
    }

    @Test
    fun subtitleOptionsUseSelectedLanguage() {
        val es = DownloadOptions.build(VideoFormat.MP4, Quality.BEST, true, SubtitleLanguage.ES)
        assertEquals("es,es-.*,spa.*", es.valueOf("--sub-langs"))
        assertTrue(es.has("--write-subs"))
        assertTrue(es.has("--write-auto-subs"))
        assertEquals("srt", es.valueOf("--convert-subs"))

        val en = DownloadOptions.build(VideoFormat.MP4, Quality.BEST, true, SubtitleLanguage.EN)
        assertEquals("en,en-.*,eng.*", en.valueOf("--sub-langs"))
    }
}
