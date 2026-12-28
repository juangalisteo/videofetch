package com.videofetch.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class UrlUtilsTest {
    @Test
    fun normalizesSchemesAndBareDomains() {
        assertEquals("https://example.com/v", UrlUtils.fixLink("HTTPS://example.com/v"))
        assertEquals("https://example.com/v", UrlUtils.fixLink("http://example.com/v"))
        assertEquals("https://youtube.com/watch?v=1", UrlUtils.fixLink("youtube.com/watch?v=1"))
        assertNull(UrlUtils.fixLink("not a link"))
        assertNull(UrlUtils.fixLink("https://example.com/" + "x".repeat(3000)))
        assertNull(UrlUtils.fixLink("https://example.com/a b"))
    }

    @Test
    fun extractsLinksFromMessyText() {
        val text = "[27/12/2026] Juan: HTTPS://youtu.be/abc, https://x.com/user/status/1."
        assertEquals(
            listOf("https://youtu.be/abc", "https://x.com/user/status/1"),
            UrlUtils.extractLinks(text),
        )
    }

    @Test
    fun parseLinesDeduplicatesNormalizedLinks() {
        val text = "youtube.com/watch?v=1\nhttps://youtube.com/watch?v=1\nhttps://example.com/v\n"
        assertEquals(
            listOf("https://youtube.com/watch?v=1", "https://example.com/v"),
            UrlUtils.parseLines(text),
        )
    }

    @Test
    fun detectsYouTubeVideoLinks() {
        val id = "dQw4w9WgXcQ"
        assertEquals(id, UrlUtils.youtubeVideoId("https://www.youtube.com/watch?v=$id"))
        assertEquals(id, UrlUtils.youtubeVideoId("https://youtu.be/$id?t=10"))
        assertEquals(id, UrlUtils.youtubeVideoId("https://www.youtube.com/shorts/$id"))
        assertEquals(id, UrlUtils.youtubeVideoId("https://m.youtube.com/live/$id"))
        assertEquals(id, UrlUtils.youtubeVideoId("mira https://youtu.be/$id"))
        assertNull(UrlUtils.youtubeVideoId("https://example.com/watch?v=$id"))
        assertNull(UrlUtils.youtubeVideoId("consulta normal"))
    }

    @Test
    fun detectsYouTubeHosts() {
        org.junit.Assert.assertTrue(UrlUtils.isYouTubeUrl("https://www.youtube.com/watch?v=dQw4w9WgXcQ"))
        org.junit.Assert.assertTrue(UrlUtils.isYouTubeUrl("https://youtu.be/dQw4w9WgXcQ"))
        org.junit.Assert.assertTrue(UrlUtils.isYouTubeUrl("https://music.youtube.com/watch?v=dQw4w9WgXcQ"))
        org.junit.Assert.assertFalse(UrlUtils.isYouTubeUrl("https://youtube.com.evil.example/watch?v=dQw4w9WgXcQ"))
        org.junit.Assert.assertFalse(UrlUtils.isYouTubeUrl("https://www.tiktok.com/@x/video/1"))
    }

    @Test
    fun detectsTikTokLinks() {
        org.junit.Assert.assertTrue(UrlUtils.isTikTokUrl("https://www.tiktok.com/@user/video/123456789"))
        org.junit.Assert.assertTrue(UrlUtils.isTikTokUrl("https://vm.tiktok.com/ZMabc123/"))
        org.junit.Assert.assertTrue(UrlUtils.isTikTokUrl("mira https://vt.tiktok.com/ZSabc/"))
        org.junit.Assert.assertFalse(UrlUtils.isTikTokUrl("https://youtu.be/dQw4w9WgXcQ"))
        org.junit.Assert.assertFalse(UrlUtils.isTikTokUrl("texto normal"))
    }

    @Test
    fun keepsOnlyFailedLines() {
        val text = "https://a.com/ok\nhttps://b.com/fail\n"
        assertEquals(listOf("https://b.com/fail"), UrlUtils.keepFailedLines(text, listOf("https://b.com/fail")))
    }
}
