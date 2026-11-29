package com.phishsense.mobile.risk.v6

import java.io.InputStream
import java.net.IDN
import java.net.URLDecoder
import java.util.Locale
import kotlin.math.ln

internal class V6SuffixRules(input: InputStream) {
    data class Parts(val subdomain: String, val registrant: String, val suffix: String, val isPrivate: Boolean)

    private val rules = input.bufferedReader(Charsets.US_ASCII).useLines { lines ->
        lines.filter { it.startsWith("I") || it.startsWith("P") }.associate { it.drop(1) to it.startsWith("P") }
    }

    fun parts(host: String, ip: Boolean): Parts {
        // The frozen extractor receives a bare hostname and uses its first
        // authority field for an unbracketed IPv6 literal.
        if (ip) return Parts("", host.substringBefore(':'), "", false)
        val labels = host.split('.')
        for (index in labels.indices) {
            val suffix = labels.drop(index).joinToString(".")
            val exception = rules["!$suffix"]
            if (exception != null) return buildParts(labels, index + 1, exception)
            val exact = rules[suffix]
            if (exact != null) return buildParts(labels, index, exact)
            if (index + 1 < labels.size) {
                val wildcard = rules["*." + labels.drop(index + 1).joinToString(".")]
                if (wildcard != null) return buildParts(labels, index, wildcard)
            }
        }
        return buildParts(labels, labels.size, false)
    }

    private fun buildParts(labels: List<String>, suffixStart: Int, isPrivate: Boolean): Parts =
        Parts(
            labels.take((suffixStart - 1).coerceAtLeast(0)).joinToString("."),
            labels.getOrNull(suffixStart - 1).orEmpty(),
            labels.drop(suffixStart).joinToString("."),
            isPrivate,
        )
}

/** Frozen V6 URL preprocessing. No resolver, network or platform URL rewriting is used. */
internal data class V6UrlInput(
    val host: String,
    val authority: String,
    val path: String,
    val query: String,
    val hasPort: Boolean,
    val isIp: Boolean,
) {
    val deep get() = path.isNotEmpty() || query.isNotEmpty()

    private fun queryKeys(): List<String> = query.split('&').filter(String::isNotEmpty).map { it.substringBefore('=') }

    fun lexicalText(): String {
        val base = if (hasPort) authority.substringBeforeLast(':') else authority
        val text = base.removePrefix("www.") + path + "?" + queryKeys().joinToString("&")
        return DIGIT_RUN.replace(text.lowercase(Locale.ROOT), "0")
    }

    fun hostTokens(): LongArray = sequence(host, 112)

    fun pathTokens(): LongArray = sequence(path, 176)

    fun queryTokens(): LongArray = sequence(
        queryKeys().joinToString("&") { URLDecoder.decode(it, "UTF-8") },
        72,
    )

    fun pathWindowTokens(): LongArray {
        val decoded = URLDecoder.decode(path.replace("+", "%2B"), "UTF-8").codePoints().toArray()
        val last = (decoded.size - 62).coerceAtLeast(0)
        val starts = (0..last step 48).toMutableList()
        if (starts.last() != last) starts.add(last)
        val selected = if (starts.size > 8) List(8) { starts[it * (starts.size - 1) / 7] } else starts
        val output = LongArray(8 * 64)
        for (index in 0 until 8) {
            val start = selected.getOrNull(index)
            val part = if (start == null) "" else String(decoded, start, minOf(62, decoded.size - start))
            sequence(part, 64).copyInto(output, index * 64)
        }
        return output
    }

    fun features(suffixRules: V6SuffixRules, suspiciousTokens: Set<String>): FloatArray {
        val suffix = suffixRules.parts(host, isIp)
        val subdomain = if (suffix.subdomain == "www") "" else suffix.subdomain.removePrefix("www.")
        val registrant = suffix.registrant
        val segments = path.split('/').filter(String::isNotEmpty)
        val finalSegment = segments.lastOrNull().orEmpty()
        // The learned structured branch measures only the canonical authority and path.
        val body = authority + path
        val bodyLength = size(body)
        val canonicalLength = bodyLength + 8
        val hostLength = size(host)
        val pathLength = size(path)
        val digits = body.count { it in '0'..'9' }
        val special = body.codePoints().toArray().count { it !in 48..57 && it !in 65..90 && it !in 97..122 }
        val tokens = TOKENS.findAll(body).map { it.value }.toList()
        val suspicious = tokens.count { it.lowercase(Locale.ROOT) in suspiciousTokens }
        var previous = -1
        var run = 0
        var longest = 0
        for (point in body.codePoints().toArray()) {
            run = if (point == previous) run + 1 else 1
            previous = point
            longest = maxOf(longest, run)
        }
        // Order must match ml/v5/signals.py and the frozen 37 structural inputs it extends.
        return listOf<Number>(
            canonicalLength, hostLength, pathLength, 0,
            body.count { it == '.' }, body.count { it == '-' }, body.count { it == '_' }, path.count { it == '/' },
            digits, body.count { it == '@' }, body.count { it == '?' }, body.count { it == '=' },
            body.count { it == '&' }, body.count { it == '%' },
            digits.toDouble() / bodyLength, special.toDouble() / bodyLength,
            host.count { it == '.' }, host.count { it == '-' }, host.count { it in '0'..'9' },
            if (isIp) 0 else (host.count { it == '.' } - 1).coerceAtLeast(0),
            segments.size, 0, entropy(body), entropy(host), tokens.maxOfOrNull(String::length) ?: 0,
            if (tokens.isEmpty()) 0.0 else tokens.sumOf(String::length).toDouble() / tokens.size,
            bit(isIp), bit(host.split('.').any { it.startsWith("xn--") }), 0, bit(hasPort), suspicious,
            if (tokens.isEmpty()) 0.0 else suspicious.toDouble() / tokens.size,
            longest, ENCODED.findAll(body).count(), hostLength.toDouble() / canonicalLength,
            pathLength.toDouble() / canonicalLength, 0,
            size(registrant), registrant.count { it in '0'..'9' }.toDouble() / size(registrant).coerceAtLeast(1),
            registrant.count { it == '-' }, DIGIT_RUN.findAll(registrant).count(),
            if (suffix.suffix.isEmpty()) 0 else suffix.suffix.count { it == '.' } + 1, bit(suffix.isPrivate),
            if (subdomain.isEmpty()) 0 else subdomain.count { it == '.' } + 1, size(subdomain),
            subdomain.count { it in '0'..'9' }, subdomain.count { it == '-' }, bit(host.startsWith("www.")),
            bit(numeric(registrant)), segments.maxOfOrNull(::size) ?: 0, segments.count(::numeric),
            ALPHABETIC.findAll(path).count(), size(finalSegment), bit('.' in finalSegment),
            ENCODED.findAll(path).count(), bit(DOMAIN_IN_PATH.containsMatchIn(path)),
            bit(UUID_PATH.containsMatchIn(path)), bit(HEX_PATH.containsMatchIn(path)), bit(path.endsWith('/')),
            bit(size(registrant) >= 3 && registrant.lowercase(Locale.ROOT) in path.lowercase(Locale.ROOT)),
            size(registrant).toDouble() / hostLength,
        ).map(Number::toFloat).toFloatArray()
    }

    companion object {
        private val DIGIT_RUN = Regex("[0-9]+")
        private val TOKENS = Regex("[A-Za-z0-9]+")
        private val ALPHABETIC = Regex("[A-Za-z]+")
        private val LABEL = Regex("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
        private val ENCODED = Regex("%[0-9a-fA-F]{2}")
        private val INVALID_ESCAPE = Regex("%(?![0-9a-fA-F]{2})")
        private val SCHEME = Regex("^[A-Za-z][A-Za-z0-9+.-]*:")
        private val BARE_PORT = Regex("^[^/@:\\[\\]]+:[0-9]+$")
        private val DOMAIN_IN_PATH = Regex("(?:^|[=/])(?:[a-z0-9-]+\\.)+[a-z]{2,12}(?:[/=&:]|$)", RegexOption.IGNORE_CASE)
        private val UUID_PATH = Regex("(?:^|/)[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}(?:/|$)", RegexOption.IGNORE_CASE)
        private val HEX_PATH = Regex("(?:^|/)[a-f0-9]{18,}(?:/|$)", RegexOption.IGNORE_CASE)
        private val HEX_GROUP = Regex("[0-9a-fA-F]{1,4}")

        fun parse(raw: String): V6UrlInput? {
            if (size(raw) > 8192) return null
            val value = raw.trim()
            if (value.isEmpty() || '\\' in value || INVALID_ESCAPE.containsMatchIn(value) ||
                value.codePoints().anyMatch { it < 32 || it == 127 || it in 0xD800..0xDFFF ||
                    Character.isWhitespace(it) || Character.isSpaceChar(it) }) return null
            val url = when {
                value.startsWith("//") -> "https:$value"
                "://" in value -> value
                else -> {
                    val initial = value.takeWhile { it !in "/?#" }
                    if (SCHEME.containsMatchIn(value) && !BARE_PORT.matches(initial) && !initial.startsWith("[")) return null
                    "https://$value"
                }
            }
            val scheme = url.substringBefore("://").lowercase(Locale.ROOT)
            if (scheme != "https" && scheme != "http") return null
            val body = url.substringAfter("://").substringBefore('#')
            val rawAuthority = body.takeWhile { it !in "/?" }
            if (rawAuthority.isEmpty() || '@' in rawAuthority || '%' in rawAuthority) return null
            val suffix = body.drop(rawAuthority.length)
            val path = suffix.substringBefore('?').removeIfRoot()
            val query = suffix.substringAfter('?', "")
            val host: String
            val portText: String
            val ip: Boolean
            if (rawAuthority.startsWith("[")) {
                val closing = rawAuthority.indexOf(']')
                if (closing < 0) return null
                host = ipv6(rawAuthority.substring(1, closing)) ?: return null
                portText = rawAuthority.substring(closing + 1)
                ip = true
            } else {
                val sourceHost = rawAuthority.substringBefore(':').removeSuffix(".")
                host = runCatching { IDN.toASCII(sourceHost, IDN.USE_STD3_ASCII_RULES).lowercase(Locale.ROOT) }
                    .getOrNull() ?: return null
                if (host.length > 253 || host.split('.').any { !LABEL.matches(it) }) return null
                ip = ipv4(host) != null
                if (!ip && host.all { it == '.' || it in '0'..'9' }) return null
                portText = rawAuthority.drop(rawAuthority.substringBefore(':').length)
            }
            var port: Int? = null
            if (portText.isNotEmpty()) {
                val number = portText.drop(1)
                if (portText.first() != ':' || number.isEmpty() || number.any { it !in '0'..'9' }) return null
                val parsed = number.trimStart('0').ifEmpty { "0" }.toIntOrNull() ?: return null
                if (parsed !in 1..65535) return null
                if (parsed != 443 && !(scheme == "http" && parsed == 80)) port = parsed
            }
            val bracketed = if (':' in host) "[$host]" else host
            val authority = if (port == null) bracketed else "$bracketed:$port"
            return V6UrlInput(host, authority, path, query, port != null, ip)
        }

        private fun String.removeIfRoot() = if (this == "/") "" else this

        private fun ipv4(address: String): List<Int>? {
            val parts = address.split('.')
            if (parts.size != 4 || parts.any { it.isEmpty() || it.length > 3 ||
                    it.length > 1 && it.startsWith('0') || it.any { c -> c !in '0'..'9' } }) return null
            val values = parts.map(String::toInt)
            return values.takeIf { it.all { byte -> byte in 0..255 } }
        }

        private fun ipv6(address: String): String? {
            if (':' !in address) return null
            val value = if ('.' in address) {
                val tail = ipv4(address.substringAfterLast(':')) ?: return null
                address.substringBeforeLast(':') + ":" + (tail[0] * 256 + tail[1]).toString(16) +
                    ":" + (tail[2] * 256 + tail[3]).toString(16)
            } else address
            val compact = value.split("::")
            if (compact.size > 2) return null
            fun groups(side: String): List<Int>? {
                if (side.isEmpty()) return emptyList()
                val hex = side.split(':')
                if (hex.any { !HEX_GROUP.matches(it) }) return null
                return hex.map { it.toInt(16) }
            }
            val leading = groups(compact[0]) ?: return null
            val values: List<Int>
            if (compact.size == 2) {
                val trailing = groups(compact[1]) ?: return null
                val zeros = 8 - leading.size - trailing.size
                if (zeros <= 0) return null
                values = leading + List(zeros) { 0 } + trailing
            } else {
                if (leading.size != 8) return null
                values = leading
            }
            var bestIndex = 0
            var bestLength = 1
            var index = 0
            while (index < values.size) {
                val start = index
                while (index < values.size && values[index] == 0) index++
                if (index - start > bestLength) {
                    bestIndex = start
                    bestLength = index - start
                }
                if (index == start) index++
            }
            fun render(group: List<Int>) = group.joinToString(":") { it.toString(16) }
            if (bestLength == 1) return render(values)
            return render(values.take(bestIndex)) + "::" + render(values.drop(bestIndex + bestLength))
        }

        private fun sequence(text: String, width: Int): LongArray {
            val raw = text.lowercase(Locale.ROOT).codePoints().toArray()
            val capacity = width - 2
            val clipped = if (raw.size > capacity) raw.take(capacity / 2) + raw.takeLast(capacity - capacity / 2) else raw.toList()
            return LongArray(width).also { output ->
                output[0] = 128L
                clipped.forEachIndexed { index, point ->
                    output[index + 1] = when (point) {
                        in 48..57 -> 48L
                        63, in 128..Int.MAX_VALUE -> 130L
                        else -> point.toLong()
                    }
                }
                output[clipped.size + 1] = 129L
            }
        }

        private fun bit(value: Boolean) = if (value) 1 else 0
        private fun size(value: String) = value.codePointCount(0, value.length)
        private fun numeric(value: String) = value.isNotEmpty() && value.codePoints().allMatch {
            Character.isDigit(it) || it == 0xB2 || it == 0xB3 || it == 0xB9 ||
                it in 0x2074..0x2079 || it == 0x2070 || it in 0x2080..0x2089
        }

        private fun entropy(value: String): Double {
            val counts = value.codePoints().toArray().toList().groupingBy { it }.eachCount()
            val length = size(value)
            return -counts.values.sumOf { count ->
                val frequency = count.toDouble() / length
                frequency * (ln(frequency) / ln(2.0))
            }
        }
    }
}
