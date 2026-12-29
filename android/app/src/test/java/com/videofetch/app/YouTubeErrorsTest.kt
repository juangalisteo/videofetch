package com.videofetch.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class YouTubeErrorsTest {
    private val help = "Use --cookies-from-browser or --cookies for the authentication. " +
        "See  https://github.com/yt-dlp/yt-dlp/wiki/FAQ#how-do-i-pass-cookies-to-yt-dlp  for how to " +
        "manually pass cookies. Also see  " +
        "https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies  for tips on " +
        "effectively exporting YouTube cookies"
    private val tooManyRequests = "WARNING: [youtube] aqz-KE-bpKQ: Unable to download webpage: " +
        "HTTP Error 429: Too Many Requests (caused by <HTTPError 429: Too Many Requests>)"
    private val notABot = "ERROR: [youtube] aqz-KE-bpKQ: Sign in to confirm you’re not a bot. $help"
    private val age = "ERROR: [youtube] abc: Sign in to confirm your age. " +
        "This video may be inappropriate for some users. $help"

    @Test
    fun theBlocksAreRecognised() {
        assertTrue(isYouTubeBlock(notABot))
        assertTrue(isYouTubeBlock("$tooManyRequests\n$notABot"))
        assertTrue(isYouTubeBlock("ERROR: unable to download video data: HTTP Error 429: Too Many Requests"))
        assertTrue(isYouTubeBlock("ERROR: [youtube] abc: The current session has been rate-limited by YouTube"))
        assertTrue(isYouTubeBlock("HTTP Error 429"))
    }

    @Test
    fun otherErrorsKeepTheirOwnText() {
        assertFalse(isYouTubeBlock(age))
        assertFalse(isYouTubeBlock("ERROR: [youtube] abc: Video unavailable"))
        assertFalse(isYouTubeBlock("ERROR: [youtube] abc: Private video. Sign in if you have access. $help"))
    }

    @Test
    fun aWarningThatDidNotMatterIsNotABlock() {
        assertFalse(isYouTubeBlock("$tooManyRequests\n$age"))
    }

    @Test
    fun theBlockIsKnownEvenIfItsTextIsCut() {
        val error = ytDlpError(notABot, youTube = true, maxLength = 300)
        assertTrue(error is YouTubeBlockedException)
        assertFalse("not a bot" in error.message.orEmpty())
    }

    @Test
    fun otherWebsitesDoNotBlameYouTube() {
        val error = ytDlpError("ERROR: [TikTok] 1: HTTP Error 429: Too Many Requests", youTube = false, maxLength = 300)
        assertFalse(error is YouTubeBlockedException)
        assertEquals("ERROR: [TikTok] 1: HTTP Error 429: Too Many Requests", error.message)
    }

    @Test
    fun aDownloadThatIsBlockedInEveryClientSaysSo() {
        var tries = 0
        val error = runCatching {
            tryClients(listOf("main", "backup"), true, {}) { tries++; if (tries == 1) notABot else "other" }
        }.exceptionOrNull()
        assertEquals(2, tries)
        assertTrue(error is YouTubeBlockedException)
    }
}
