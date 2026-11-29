package com.phishsense.mobile.risk

import java.net.URI
import java.net.URLDecoder
import java.util.Locale

/** Identifies routine addresses for applying the URL-only model in context. */
internal object FirstPartyUrlPolicy {
    val brandDomains = mapOf(
        "amazon" to setOf("amazon.com", "amazon.in"),
        "apple" to setOf("apple.com", "icloud.com"),
        "facebook" to setOf("facebook.com"),
        "google" to setOf("google.com"),
        "instagram" to setOf("instagram.com"),
        "microsoft" to setOf("microsoft.com", "microsoftonline.com", "live.com"),
        "netflix" to setOf("netflix.com"),
        "paypal" to setOf("paypal.com"),
        "sbi" to setOf("sbi.co.in", "onlinesbi.sbi", "sbi.bank.in", "bank.sbi")
    )

    private val brandApexDomains = brandDomains.values.flatten().toSet()
    private val domains = brandApexDomains + setOf(
        "adobe.com", "axis.bank.in", "axisbank.com", "canarabank.bank.in", "canarabank.com", "cloudflare.com",
        "flipkart.com", "github.com", "go.dev", "groww.in", "hdfc.bank.in",
        "hdfcbank.com", "icici.bank.in", "icicibank.com", "india.gov.in", "kotak.bank.in",
        "kotak.com", "linkedin.com", "npci.org.in", "paytm.com", "primevideo.com", "rbi.org.in",
        "stackoverflow.com", "yes.bank.in", "yesbank.in", "youtube.com"
    )
    private val serviceHosts = setOf(
        "account.apple.com", "appleid.apple.com", "apps.apple.com", "developer.apple.com", "support.apple.com",
        "docs.github.com", "support.github.com",
        "accounts.google.com", "developers.google.com", "play.google.com", "support.google.com",
        "account.microsoft.com", "learn.microsoft.com", "login.live.com", "login.microsoftonline.com",
        "support.microsoft.com", "help.instagram.com", "help.netflix.com",
        "onlinesbi.sbi.bank.in", "retail.onlinesbi.sbi"
    )
    private val firstPartySections = mapOf(
        "github.com" to setOf(
            "", "about", "enterprise", "explore", "features", "join", "login",
            "password_reset", "pricing", "security", "signup"
        ),
        "stackoverflow.com" to setOf("", "help")
    )
    private val forwardingSections = setOf("external", "l.php", "out", "redirect", "url")
    private val forwardingParameters = setOf(
        "callback", "callbackurl", "continue", "dest", "destination", "next", "redirect",
        "redirectto", "redirecturi", "redirecturl", "return", "returnto", "returnurl", "target", "url"
    )

    fun canonicalHost(host: String): String = host.lowercase(Locale.ROOT).removeSuffix(".")

    fun matchesDomain(host: String, domain: String): Boolean = host == domain || host.endsWith(".$domain")

    fun belongsToKnownBrand(host: String): Boolean = brandApexDomains.any { matchesDomain(host, it) }

    fun isRoutine(uri: URI?): Boolean {
        if (uri == null || !uri.scheme.equals("https", ignoreCase = true) ||
            uri.rawUserInfo != null || (uri.port != -1 && uri.port != 443)
        ) return false

        val host = canonicalHost(uri.host ?: return false)
        val domain = host.removePrefix("www.")
        if (domain !in domains && host !in serviceHosts) return false

        val path = uri.path.orEmpty()
        if (path.startsWith("//") || path.any { it == '\\' || it.isISOControl() }) return false
        if (path.split('/').any { it == "." || it == ".." }) return false
        val section = path.removePrefix("/").substringBefore('/').lowercase(Locale.ROOT)
        if (section in forwardingSections) return false
        val allowedSections = firstPartySections[domain]
        if (allowedSections != null && section !in allowedSections) return false
        if (looksLikeAddress(uri.fragment.orEmpty())) return false
        return !hasForwardingQuery(uri.rawQuery)
    }

    private fun hasForwardingQuery(query: String?): Boolean {
        if (query.isNullOrBlank()) return false
        return query.split('&', ';').any { parameter ->
            val name = decode(parameter.substringBefore('=')).lowercase(Locale.ROOT).filter(Char::isLetterOrDigit)
            val value = decode(parameter.substringAfter('=', "")).trim()
            looksLikeAddress(value) || (name in forwardingParameters && value.isNotEmpty() && !isInternalPath(value))
        }
    }

    private fun looksLikeAddress(value: String): Boolean =
        value.startsWith("//") || value.startsWith("https:", ignoreCase = true) || value.startsWith("http:", ignoreCase = true)

    private fun isInternalPath(value: String): Boolean =
        value.startsWith("/") && "//" !in value &&
            value.all { it.isLetterOrDigit() || it in "/._~-" } &&
            value.split('/').none { it == "." || it == ".." }

    private fun decode(value: String): String =
        runCatching { URLDecoder.decode(value, "UTF-8") }.getOrDefault(value)
}
