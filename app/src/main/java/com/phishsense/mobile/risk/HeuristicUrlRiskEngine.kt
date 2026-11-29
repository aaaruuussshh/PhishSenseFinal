package com.phishsense.mobile.risk

import com.phishsense.mobile.risk.model.LocalUrlResult
import com.phishsense.mobile.risk.model.RiskLevel
import java.net.URI
import java.net.URLDecoder
import java.util.Locale
import kotlin.math.min

class HeuristicUrlRiskEngine : UrlRiskEngine {

    override fun analyze(url: String): LocalUrlResult {
        val normalized = url.trim()
        val parsed = runCatching { URI(normalized) }.getOrNull()
        val host = extractHost(normalized, parsed)
        val routineFirstParty = FirstPartyUrlPolicy.isRoutine(parsed)
        val lowercaseUrl = normalized.lowercase(Locale.ROOT)
        val reasons = mutableListOf<String>()
        var score = 0f

        if (!routineFirstParty && normalized.length > Thresholds.longUrlLength) {
            score += 0.08f
            reasons += "URL is unusually long"
        }

        if (host.length > Thresholds.longHostnameLength) {
            score += 0.08f
            reasons += "Hostname is unusually long"
        }

        val subdomainCount = countSubdomains(host)
        if (subdomainCount >= Thresholds.manySubdomains) {
            score += 0.10f
            reasons += "Multiple subdomains detected"
        }

        if (!routineFirstParty) {
            val keywordMatches = suspiciousKeywords.filter(lowercaseUrl::contains)
            if (keywordMatches.isNotEmpty()) {
                score += min(0.20f, keywordMatches.size * 0.10f)
                reasons += "Suspicious keyword(s): ${keywordMatches.joinToString(", ")}"
            }
        }

        if (isIpAddress(host)) {
            score += 0.38f
            reasons += "Hostname is an IP address"
        }

        if (host.contains("xn--")) {
            score += 0.32f
            reasons += "Punycode hostname detected"
        }

        val topLevelDomain = host.substringAfterLast('.', "").lowercase(Locale.ROOT)
        if (topLevelDomain in suspiciousTlds) {
            score += 0.16f
            reasons += "Suspicious top-level domain: .$topLevelDomain"
        }

        val digitCount = host.count(Char::isDigit)
        if (digitCount >= Thresholds.manyHostnameDigits) {
            score += 0.10f
            reasons += "Excessive digits in hostname"
        }

        val hyphenCount = host.count { it == '-' }
        if (hyphenCount >= Thresholds.manyHostnameHyphens) {
            score += 0.10f
            reasons += "Excessive hyphens in hostname"
        }

        val scheme = parsed?.scheme?.lowercase(Locale.ROOT)
            ?: normalized.substringBefore("://", "").lowercase(Locale.ROOT)
        if (scheme != "https") {
            score += 0.08f
            reasons += "URL does not use HTTPS"
        }

        if (parsed?.rawUserInfo != null) {
            score = maxOf(score, Thresholds.mediumRiskScore)
            reasons += "URL contains user information before the hostname"
        }
        val port = parsed?.port ?: -1
        val defaultPort = if (scheme == "https") 443 else 80
        if (port != -1 && port != defaultPort) {
            score = maxOf(score, Thresholds.mediumRiskScore)
            reasons += "URL uses a nonstandard web port"
        }

        val brandMismatch = findBrandMismatch(host)
        if (brandMismatch != null) {
            val visuallySimilarBrand = !host.contains(brandMismatch) &&
                visualSkeleton(host).contains(visualSkeleton(brandMismatch))
            if (visuallySimilarBrand) {
                // A one-step visual substitution such as "rnicrosoft" for
                // "microsoft" is sufficient to require backend review.
                score += maxOf(0.35f - score, 0.0f)
                reasons += "Visually similar brand token '$brandMismatch' detected"
            } else {
                score += maxOf(0.35f - score, 0.30f)
                reasons += "Brand token '$brandMismatch' does not match the domain"
            }
        }

        val queryKeys = parsed?.rawQuery.orEmpty().split('&').map { parameter ->
            runCatching { URLDecoder.decode(parameter.substringBefore('='), "UTF-8") }
                .getOrDefault("").lowercase(Locale.ROOT)
        }
        val knownOfficialHost = routineFirstParty || FirstPartyUrlPolicy.belongsToKnownBrand(host)
        if (!knownOfficialHost && queryKeys.any { it in promotionalParameters }) {
            score = maxOf(score, 0.35f)
            reasons += "Promotional or referral offer on an unverified domain; backend review needed"
        }

        val boundedScore = score.coerceIn(0.0f, 1.0f)
        return LocalUrlResult(
            url = normalized,
            score = boundedScore,
            riskLevel = riskLevelFor(boundedScore),
            reasons = reasons,
            modelVersion = MODEL_VERSION
        )
    }

    private fun extractHost(url: String, parsed: URI?): String {
        val parsedHost = parsed?.host?.let(FirstPartyUrlPolicy::canonicalHost)
        if (!parsedHost.isNullOrEmpty()) return parsedHost

        return url.substringAfter("://", url)
            .substringBeforeAny('/', '?', '#')
            .substringAfterLast('@')
            .lowercase(Locale.ROOT)
    }

    private fun countSubdomains(host: String): Int {
        val labels = host.split('.').filter { it.isNotEmpty() }
        return (labels.size - 2).coerceAtLeast(0)
    }

    private fun isIpAddress(host: String): Boolean {
        val octets = host.split('.')
        return octets.size == 4 && octets.all { it.toIntOrNull()?.let { value -> value in 0..255 } == true }
    }

    private fun findBrandMismatch(host: String): String? {
        val confusableNormalizedHost = visualSkeleton(host)
        return FirstPartyUrlPolicy.brandDomains.entries.firstOrNull { (brand, domains) ->
            (host.contains(brand) || confusableNormalizedHost.contains(visualSkeleton(brand))) &&
                domains.none { FirstPartyUrlPolicy.matchesDomain(host, it) }
        }?.key
    }

    private fun visualSkeleton(host: String): String = host
        .replace("rn", "m").replace('0', 'o').replace('1', 'l')

    private fun riskLevelFor(score: Float): RiskLevel = when {
        score >= Thresholds.highRiskScore -> RiskLevel.HIGH
        score >= Thresholds.mediumRiskScore -> RiskLevel.MEDIUM
        else -> RiskLevel.LOW
    }

    private fun String.substringBeforeAny(vararg delimiters: Char): String {
        val index = indexOfAny(delimiters)
        return if (index >= 0) substring(0, index) else this
    }

    private object Thresholds {
        const val longUrlLength = 100
        const val longHostnameLength = 40
        const val manySubdomains = 3
        const val manyHostnameDigits = 5
        const val manyHostnameHyphens = 2
        const val mediumRiskScore = 0.35f
        const val highRiskScore = 0.60f
    }

    private companion object {
        const val MODEL_VERSION = "heuristic-v1"

        val suspiciousKeywords = listOf(
            "login",
            "signin",
            "verify",
            "verification",
            "account",
            "password",
            "secure",
            "update",
            "payment",
            "wallet",
            "suspended",
            "confirm"
        )

        val suspiciousTlds = setOf("click", "gq", "ml", "tk", "top", "work", "support", "zip")
        val promotionalParameters = setOf("promo", "promocode", "promo_code", "bonus", "referral", "refcode", "referral_code", "invitecode")

    }
}
