package com.phishsense.mobile.manual

import com.phishsense.mobile.risk.model.RiskLevel
import com.phishsense.mobile.inspection.LinkInspector
import java.net.URI

object ManualScanPolicy {
    fun validate(url: String): String? {
        if (url.isBlank() || url.length > 8192 || url.any { it.isWhitespace() || it.code < 32 || it.code == 127 } || '\\' in url) {
            return "Inspect one valid URL of at most 8192 characters first"
        }
        val parsed = runCatching { URI(url) }.getOrNull()
            ?: return "The URL could not be parsed"
        if (parsed.scheme?.lowercase() !in setOf("http", "https") || parsed.host.isNullOrBlank()) {
            return "Only valid HTTP and HTTPS URLs can be saved"
        }
        if (parsed.rawUserInfo != null || LinkInspector.hasExplicitUserInfo(url)) return "Remove usernames or passwords from the URL before saving or sending it for analysis"
        if (parsed.port !in -1..65535 || parsed.port == 0 || parsed.rawAuthority?.endsWith(':') == true) {
            return "The URL port is invalid"
        }
        return null
    }

    fun needsDeepScan(level: RiskLevel): Boolean = level != RiskLevel.LOW
}
