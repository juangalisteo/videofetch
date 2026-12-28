package com.videofetch.app

object UrlUtils {
    private val scheme = Regex("""^(https?://)""", RegexOption.IGNORE_CASE)
    private val bareDomain = Regex("""^[\w-]+(\.[\w-]+)+(/\S*)?$""")
    private val linkRegex = Regex("""https?://[^\s,;<>"']+""", RegexOption.IGNORE_CASE)
    private val trailing = charArrayOf('.', ',', ';', ':', ')', ']', '}', '>', '"', '\'')

    fun normalizeLink(text: String): String? {
        val value = text.trim()
        val match = scheme.find(value) ?: return null
        return match.groupValues[1].lowercase() + value.substring(match.range.last + 1)
    }

    fun fixLink(text: String): String? {
        val value = text.trim()
        normalizeLink(value)?.let { return it }
        return if (bareDomain.matches(value)) "https://$value" else null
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

    fun keepFailedLines(text: String, failed: Collection<String>): List<String> {
        val failedSet = failed.toSet()
        return text.lines().map { it.trim() }.filter { line ->
            line.isNotEmpty() && (extractLinks(line).ifEmpty { listOfNotNull(fixLink(line)) }
                .any { it in failedSet })
        }
    }
}
