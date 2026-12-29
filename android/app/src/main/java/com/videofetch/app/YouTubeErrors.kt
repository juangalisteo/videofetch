package com.videofetch.app

/** YouTube rejects this connection, usually because of a VPN or too many requests. */
class YouTubeBlockedException(message: String) : RuntimeException(message)

/** Errors that another yt-dlp client may avoid. */
internal fun isRetryableYouTubeError(message: String): Boolean {
    val text = message.lowercase()
    return "http error 429" in text || "too many requests" in text ||
        "rate limit" in text || "rate-limit" in text ||
        "sign in to confirm" in text || "not a bot" in text ||
        "use --cookies" in text || "cookies-from-browser" in text ||
        "cookies for the authentication" in text || "cookie" in text
}

/** YouTube limits this connection or asks to prove that it is not a bot. */
internal fun isYouTubeBlock(message: String): Boolean {
    // yt-dlp also warns about requests that did not matter in the end: only its errors count.
    val errors = message.lines().filter { it.trimStart().startsWith("ERROR:") }
    val text = errors.ifEmpty { listOf(message) }.joinToString("\n").lowercase()
    return "not a bot" in text || "http error 429" in text || "too many requests" in text ||
        "rate limit" in text || "rate-limit" in text
}

/** The exception for a yt-dlp error, keeping only its last [maxLength] characters. */
internal fun ytDlpError(error: String, youTube: Boolean, maxLength: Int): RuntimeException {
    val detail = error.takeLast(maxLength)
    return if (youTube && isYouTubeBlock(error)) YouTubeBlockedException(detail) else RuntimeException(detail)
}
