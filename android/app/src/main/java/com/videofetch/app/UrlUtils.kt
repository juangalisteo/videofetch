package com.videofetch.app

object UrlUtils {
    private val scheme = Regex("""^(https?://)""", RegexOption.IGNORE_CASE)
    private val bareDomain = Regex("""^[\w-]+(\.[\w-]+)+(/\S*)?$""")
    private val linkRegex = Regex("""https?://[^\s,;<>"']+""", RegexOption.IGNORE_CASE)
    private val trailing = charArrayOf('.', ',', ';', ':', ')', ']', '}', '>', '"', '\'')
    private val videoId = Regex("""^[A-Za-z0-9_-]{11}$""")
    private const val MAX_URL_LENGTH = 2048

    fun isValidVideoId(value: String): Boolean = videoId.matches(value)

    fun normalizeLink(text: String): String? {
        val value = text.trim()
        if (value.length > MAX_URL_LENGTH) return null
        if (value.any { it.isWhitespace() || it.code < 0x20 || it.code == 0x7f }) return null
        val match = scheme.find(value) ?: return null
        return "https://" + value.substring(match.range.last + 1)
    }

    fun fixLink(text: String): String? {
        val value = text.trim()
        normalizeLink(value)?.let { return it }
        if (value.length <= MAX_URL_LENGTH && bareDomain.matches(value)) return "https://$value"
        return null
    }

    fun extractLinks(text: String): List<String> =
        linkRegex.findAll(text).mapNotNull { match ->
            fixLink(match.value.trimEnd(*trailing))
        }.toList()

    fun parseLines(text: String): List<String> {
        val result = mutableListOf<String>()
        val seen = mutableSetOf<String>()
        for (raw in text.lines()) {
            val line = raw.trim()
            if (line.isEmpty()) continue
            val found = extractLinks(line)
            val links = if (found.isNotEmpty()) found else listOfNotNull(fixLink(line))
            for (link in links) {
                if (seen.add(link)) result.add(link)
            }
        }
        return result
    }

    fun youtubeVideoId(text: String): String? {
        val candidate = extractLinks(text).firstOrNull() ?: fixLink(text) ?: return null
        val uri = try {
            java.net.URI(candidate)
        } catch (_: Exception) {
            return null
        }
        val host = uri.host?.lowercase()?.removePrefix("www.")?.removePrefix("m.") ?: return null
        val path = uri.path.orEmpty()
        val id = when {
            host == "youtu.be" -> path.trim('/').substringBefore('/')
            host == "youtube.com" || host == "music.youtube.com" || host == "youtube-nocookie.com" -> {
                if (path == "/watch") {
                    Regex("""(?:^|[?&])v=([A-Za-z0-9_-]{11})""").find(uri.rawQuery.orEmpty())?.groupValues?.get(1)
                } else {
                    Regex("""^/(shorts|live|embed|v)/([A-Za-z0-9_-]{11})""")
                        .find(path)?.groupValues?.get(2)
                }
            }
            else -> null
        }
        return id?.takeIf { it.length == 11 }
    }

    fun isYouTubeUrl(text: String): Boolean {
        val candidate = extractLinks(text).firstOrNull() ?: fixLink(text) ?: return false
        val host = try {
            java.net.URI(candidate).host?.lowercase()?.removePrefix("www.")?.removePrefix("m.")
        } catch (_: Exception) {
            null
        } ?: return false
        return host == "youtu.be" || host == "youtube.com" ||
            host == "music.youtube.com" || host == "youtube-nocookie.com"
    }

    fun isTikTokUrl(text: String): Boolean {
        val candidate = extractLinks(text).firstOrNull() ?: fixLink(text) ?: return false
        val host = try {
            java.net.URI(candidate).host?.lowercase()?.removePrefix("www.")?.removePrefix("m.")
        } catch (_: Exception) {
            null
        } ?: return false
        return host == "tiktok.com" || host == "vm.tiktok.com" || host == "vt.tiktok.com"
    }

    fun keepFailedLines(text: String, failed: Collection<String>): List<String> {
        val failedSet = failed.toSet()
        return text.lines().map { it.trim() }.filter { line ->
            line.isNotEmpty() && (extractLinks(line).ifEmpty { listOfNotNull(fixLink(line)) }
                .any { it in failedSet })
        }
    }
}
