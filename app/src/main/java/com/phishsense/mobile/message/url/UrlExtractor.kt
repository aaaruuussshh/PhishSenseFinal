package com.phishsense.mobile.message.url

object UrlExtractor {

    // Keep scheme-bearing links intact; bare domains gain a scheme for URI parsing.
    // Boundaries prevent extracting the domain portion of an email or ftp:// URL.
    private val urlPattern = Regex(
        "(?<![\\w@./:+-])(?:https?://[^\\s<>\\\"']+|" +
            "(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\\.)+" +
            "(?:[a-z]{2,63}|xn--[a-z0-9-]+)(?::[0-9]{1,5})?" +
            "(?:[/?#][^\\s<>\\\"']*)?)(?![\\w-])",
        RegexOption.IGNORE_CASE
    )

    fun extract(text: String): List<String> = urlPattern
        .findAll(text)
        .map { trimTrailingPunctuation(it.value) }
        .map { if (it.startsWith("http://", true) || it.startsWith("https://", true)) it else "https://$it" }
        .filter { it.isNotEmpty() }
        .distinct()
        .toList()

    fun withoutUrls(text: String): String = urlPattern.replace(text, " ")

    private fun trimTrailingPunctuation(value: String): String {
        var result = value
        while (result.isNotEmpty() && result.last() in ".,!?;:") {
            result = result.dropLast(1)
        }

        while (result.endsWith(")") && result.count { it == ')' } > result.count { it == '(' }) {
            result = result.dropLast(1)
        }
        while (result.endsWith("]") && result.count { it == ']' } > result.count { it == '[' }) {
            result = result.dropLast(1)
        }
        while (result.endsWith("}") && result.count { it == '}' } > result.count { it == '{' }) {
            result = result.dropLast(1)
        }
        return result
    }
}
