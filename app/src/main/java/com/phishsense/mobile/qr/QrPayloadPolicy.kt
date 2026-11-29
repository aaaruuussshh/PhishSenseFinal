package com.phishsense.mobile.qr

import com.phishsense.mobile.inspection.LinkInspector
import java.net.URLDecoder

data class QrPayloadInspection(
    val url: String? = null,
    val hostname: String? = null,
    val error: String? = null
)

/** A QR is a transport, not a safety verdict. Only one explicit web URL may leave this policy. */
object QrPayloadPolicy {
    private val webScheme = Regex("^https?://", RegexOption.IGNORE_CASE)
    private val embeddedWebScheme = Regex("https?://", RegexOption.IGNORE_CASE)
    private const val UNSUPPORTED = "This QR does not contain one supported HTTP(S) URL. Wi-Fi, payment, contact and other non-web payloads are not displayed."
    private const val CREDENTIALS = "This QR contains URL user information. Its contents are hidden; use a link without a username or password."

    fun inspect(payload: String?): QrPayloadInspection {
        if (payload == null || payload.length > 8192) return rejected()
        val candidate = payload.trim()
        if (candidate.isEmpty() || !webScheme.containsMatchIn(candidate) ||
            candidate.any { it.isWhitespace() || Character.isISOControl(it) ||
                Character.getType(it) == Character.FORMAT.toInt() }) return rejected()
        // Do not turn a message, concatenated links, or a decoded URI command into a web request.
        if (embeddedWebScheme.findAll(candidate).count() != 1) return rejected()
        var credentialPreview = candidate
        for (attempt in 0 until 3) {
            if (LinkInspector.hasExplicitUserInfo(credentialPreview)) {
                return QrPayloadInspection(error = CREDENTIALS)
            }
            credentialPreview = try {
                URLDecoder.decode(credentialPreview.replace("+", "%2B"), "UTF-8")
            } catch (_: IllegalArgumentException) {
                // A valid %25 escape may decode to a literal %, which is not another escape.
                // The original URI is still validated below by LinkInspector.
                break
            }
        }
        val link = LinkInspector.inspect(candidate).inspection ?: return rejected()
        if (link.hadUserInfo) return QrPayloadInspection(error = CREDENTIALS)
        return QrPayloadInspection(url = link.normalizedUrl, hostname = link.hostname)
    }

    private fun rejected() = QrPayloadInspection(error = UNSUPPORTED)
}
