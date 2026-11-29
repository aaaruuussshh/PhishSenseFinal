package com.phishsense.mobile.inspection

import com.phishsense.mobile.message.url.UrlExtractor
import com.phishsense.mobile.risk.HeuristicUrlRiskEngine
import com.phishsense.mobile.risk.UrlRiskEngine
import com.phishsense.mobile.risk.model.RiskLevel
import java.net.IDN
import java.net.URI
import java.net.URLDecoder
import java.util.Locale

data class LinkInspection(
    /** User information is deliberately excluded, even when Save is disabled. */
    val normalizedUrl: String,
    val hostname: String,
    val unicodeHostname: String?,
    val scheme: String,
    val port: Int?,
    val path: String,
    val query: String?,
    val fragment: String?,
    val decodedPathPreview: String?,
    val decodedQueryPreview: String?,
    val hadUserInfo: Boolean,
    val assumedHttps: Boolean,
    val queryParameterCount: Int,
    val score: Float,
    val riskLevel: RiskLevel,
    val reasons: List<String>,
    val engineVersion: String,
    val observations: List<String>
) {
    val canSave: Boolean get() = !hadUserInfo
}

data class LinkInspectionResult(val inspection: LinkInspection? = null, val error: String? = null)

/** Lexical inspection only. This object never performs DNS or any network request. */
object LinkInspector {
    private val label = Regex("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
    // Match scheme-bearing userinfo anywhere, including inside wrapped/shared text
    // or another URL's query. Masking must not depend on a preceding word boundary.
    private val explicitUserInfoDisplay = Regex("([A-Za-z][A-Za-z0-9+.-]*://)([^\\s<>/?#]*@)")
    private val emailLikeDisplay = Regex("(^|[\\s<(\\[{\"'])([^\\s<>/?#]*@)")

    fun hasExplicitUserInfo(text: String): Boolean = explicitUserInfoDisplay.containsMatchIn(text)

    fun redactCredentialsForDisplay(text: String): String {
        val explicitMasked = redactExplicitUserInfo(text)
        return emailLikeDisplay.replace(explicitMasked) { match ->
            match.groupValues[1] + "•".repeat((match.groupValues[2].length - 1).coerceAtLeast(0)) + "@"
        }
    }

    fun inspect(text: String, engine: UrlRiskEngine = HeuristicUrlRiskEngine()): LinkInspectionResult {
        if (text.length > 8192) return failure("Enter one URL or shared text of at most 8192 characters.")
        val trimmed = text.trim()
        if (trimmed.isEmpty()) return failure("Enter a URL, then tap Inspect link.")
        if (trimmed.any { Character.isISOControl(it) && it !in "\n\r\t" || Character.getType(it) == Character.FORMAT.toInt() }) {
            return failure("Remove control or invisible formatting characters before inspection.")
        }
        val extracted = UrlExtractor.extract(trimmed)
        if (extracted.size > 1) return failure("More than one link was found. Keep one URL to inspect and save it explicitly.")
        val direct = !trimmed.any(Char::isWhitespace)
        val candidate = if (direct) trimmed else extracted.singleOrNull()
            ?: return failure("No single HTTP(S) link was found. Paste one URL rather than an entire message.")
        if (candidate.any { it.isWhitespace() || Character.isISOControl(it) } || '\\' in candidate) {
            return failure("The URL contains whitespace, controls, or backslashes.")
        }
        // Bare emails are not URLs. Explicit scheme-bearing userinfo is inspected locally.
        if ('@' in candidate && "://" !in candidate) return failure("An email address is not a web link. Use an explicit HTTP(S) URL.")
        val assumed = "://" !in candidate
        val assumedHttps = assumed || (!direct && !Regex("https?://", RegexOption.IGNORE_CASE).containsMatchIn(trimmed))
        if (assumed && Regex("^[A-Za-z][A-Za-z0-9+.-]*:").containsMatchIn(candidate) &&
            !Regex("^[^/:]+:\\d+(?:[/?#]|$)").containsMatchIn(candidate)) {
            return failure("Only HTTP and HTTPS links can be inspected.")
        }
        val value = when {
            candidate.startsWith("//") -> "https:$candidate"
            assumed -> "https://$candidate"
            else -> candidate
        }
        return try {
            val parsed = URI(value)
            val scheme = parsed.scheme?.lowercase(Locale.ROOT)
                ?.takeIf { it == "http" || it == "https" }
                ?: return failure("Only HTTP and HTTPS links can be inspected.")
            val authority = parsed.rawAuthority?.takeIf(String::isNotEmpty)
                ?: return failure("A hostname is required.")
            if (authority.count { it == '@' } > 1) return failure("The URL authority has more than one @ sign and cannot be inspected reliably.")
            val hadUserInfo = '@' in authority
            val server = authority.substringAfterLast('@')
            val host: String
            val explicitPort: String?
            if (server.startsWith('[')) {
                val end = server.indexOf(']')
                if (end < 2 || '%' in server) return failure("The bracketed hostname is invalid or unsupported.")
                host = server.substring(1, end).lowercase(Locale.ROOT)
                val suffix = server.substring(end + 1)
                if (suffix.isNotEmpty() && !suffix.startsWith(':')) return failure("The URL authority is malformed.")
                explicitPort = suffix.takeIf(String::isNotEmpty)?.drop(1)
                if (URI("https://$server").host == null) return failure("The bracketed hostname is invalid.")
            } else {
                if (server.count { it == ':' } > 1) return failure("IPv6 hostnames must use brackets.")
                val rawHost = server.substringBefore(':').removeSuffix(".")
                if (rawHost.isBlank() || '%' in rawHost) return failure("A valid hostname is required.")
                host = IDN.toASCII(rawHost, IDN.USE_STD3_ASCII_RULES).lowercase(Locale.ROOT)
                if (host.length > 253 || host.split('.').any { !label.matches(it) }) return failure("The hostname is malformed.")
                if (host.all { it.isDigit() || it == '.' }) {
                    val octets = host.split('.')
                    if (octets.size != 4 || octets.any { octet -> octet.toIntOrNull()?.let { it in 0..255 } != true }) return failure("The numeric hostname is malformed.")
                }
                if (assumed && !host.contains('.')) return failure("Use a full domain name or an explicit HTTP(S) URL.")
                explicitPort = if (':' in server) server.substringAfter(':') else null
            }
            val port = explicitPort?.let { it.toIntOrNull()?.takeIf { number -> number in 1..65535 }
                ?: return failure("The URL port must be between 1 and 65535.") }
            val hostForUrl = if (':' in host) "[$host]" else host
            val cleanAuthority = hostForUrl + (port?.let { ":$it" } ?: "")
            val suffix = parsed.rawPath.orEmpty() + (parsed.rawQuery?.let { "?$it" } ?: "") +
                (parsed.rawFragment?.let { "#$it" } ?: "")
            val normalized = "$scheme://$cleanAuthority$suffix"
            if (hasExplicitUserInfo(normalized)) return failure(
                "This link embeds another URL with user information. Remove its username/password before inspecting or saving the link.")
            // Score the actual destination URL. Userinfo never enters reasons, the returned
            // model, a saved URL, or the submission callback.
            val local = engine.analyze(normalized)
            val unicode = if (host.contains("xn--")) IDN.toUnicode(host).takeIf {
                it != host && IDN.toASCII(it, IDN.USE_STD3_ASCII_RULES).lowercase(Locale.ROOT) == host
            } else null
            val observations = buildList {
                if (hadUserInfo) add("Text before @ is user information, not the destination. Credentials are hidden. Remove user information before saving or submitting this link.")
                if (host.contains("xn--")) add("This hostname contains an internationalized (Punycode) label. Unicode appearance can be misleading; compare the ASCII hostname carefully.")
                if (unicode != null) add("The Unicode form is a display preview, not a verification of the brand or destination.")
                if (parsed.rawQuery != null) add("Query parameters can carry identifiers or embedded URLs. They do not change the hostname shown above.")
                if (parsed.rawFragment != null) add("A fragment is present. Browser fragments are separate from the hostname and HTTP request target.")
                if (assumedHttps) add("HTTPS was assumed for this bare link; no connection or encryption check has been performed.")
            }
            LinkInspectionResult(inspection = LinkInspection(normalized, host, unicode, scheme, port,
                parsed.rawPath.orEmpty(), parsed.rawQuery, parsed.rawFragment,
                decodePreview(parsed.rawPath.orEmpty()), parsed.rawQuery?.let(::decodePreview), hadUserInfo,
                assumedHttps, parsed.rawQuery.orEmpty().split('&').count(String::isNotEmpty), local.score,
                local.riskLevel, local.reasons, local.modelVersion, observations))
        } catch (_: Exception) {
            failure("The URL is malformed. Check its hostname, brackets, port and percent escapes.")
        }
    }

    private fun decodePreview(value: String): String? {
        if ('%' !in value) return null
        val decoded = URLDecoder.decode(value.replace("+", "%2B"), "UTF-8")
        if ('\uFFFD' in decoded) return null
        val safeDecoded = redactExplicitUserInfo(decoded)
        return buildString {
            safeDecoded.forEach { char ->
                if (char.code < 32 || char.code == 127 || Character.getType(char) == Character.FORMAT.toInt()) {
                    append("\\u%04X".format(char.code))
                } else append(char)
            }
        }.takeIf { it != value }
    }

    private fun redactExplicitUserInfo(text: String): String = explicitUserInfoDisplay.replace(text) { match ->
        match.groupValues[1] + "•".repeat((match.groupValues[2].length - 1).coerceAtLeast(0)) + "@"
    }

    private fun failure(message: String) = LinkInspectionResult(error = message)
}
