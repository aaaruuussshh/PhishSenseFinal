package com.phishsense.mobile.message.context

import com.phishsense.mobile.message.url.UrlExtractor
import okhttp3.HttpUrl.Companion.toHttpUrlOrNull

/** Uses notification wording to request review without changing the URL score. */
object MessageContextReview {
    const val PAYMENT_REQUEST = "Message asks for payment or a voucher code"
    const val CREDENTIAL_REQUEST = "Message asks for a password, PIN or verification code"
    const val REWARD_REQUEST = "Message asks you to claim a reward or refund"
    const val TIME_PRESSURE = "Message uses a deadline, threat or urgency"
    const val DOMAIN_MISMATCH = "A named organization does not match the link's domain"

    fun reasons(text: String, sender: String?, urls: List<String>): List<String> {
        // A notification with several destinations cannot reliably associate a request with any one of them.
        val url = urls.singleOrNull()?.toHttpUrlOrNull() ?: return emptyList()
        if (url.username.isNotEmpty() || url.password.isNotEmpty()) return emptyList()
        val host = url.host.trimEnd('.')
        if (host.isEmpty() || url.topPrivateDomain() == null
            || localSuffixes.any { host == it || host.endsWith(".$it") }) return emptyList()

        val body = UrlExtractor.withoutUrls(text.take(2_000))
        val claims = UrlExtractor.withoutUrls(sender.orEmpty().take(120)) + " " + body
        val hasPressure = pressure.containsMatchIn(body)
        val organization = organizations.singleOrNull { it.name.containsMatchIn(claims) }
        val approvedDestination = organization?.domains?.any { domain ->
            host == domain || host.endsWith(".$domain")
        } == true
        val mismatchedDestination = organization != null && !approvedDestination
        if (!hasPressure && !mismatchedDestination) return emptyList()

        val requests = requestPatterns.filter { (_, pattern) ->
            pattern.findAll(body).any { match ->
                val before = body.substring(maxOf(0, match.range.first - 24), match.range.first)
                !negation.containsMatchIn(before)
            }
        }.keys
        if (requests.isEmpty()) return emptyList()
        return buildList {
            addAll(requests)
            if (hasPressure) add(TIME_PRESSURE)
            if (mismatchedDestination) add(DOMAIN_MISMATCH)
        }
    }

    private fun cue(pattern: String) = Regex(pattern, RegexOption.IGNORE_CASE)

    private val requestPatterns = mapOf(
        PAYMENT_REQUEST to cue("""\b(?:pay|transfer|send|purchase|buy)\s+(?:us\s+)?(?:₹\s*\d|rs\.?\s*\d|inr\s*\d|(?:the\s+|a\s+|your\s+)?(?:fee|money|payment|gift[ -]?cards?|gift[ -]?vouchers?|vouchers?)\b)|\b(?:share|send|enter|submit)\s+(?:your\s+|the\s+)?(?:gift[ -]?)?voucher\s+codes?\b"""),
        CREDENTIAL_REQUEST to cue("""\b(?:share|send|enter|submit|provide|confirm)\s+(?:your\s+|the\s+|a\s+)?(?:password|upi\s+pin|pin|otp|one[- ]time\s+(?:code|passcode|password)|verification\s+code)\b"""),
        REWARD_REQUEST to cue("""\b(?:claim|redeem|collect)\s+(?:your\s+|the\s+|a\s+)?(?:voucher|refund|cashback|reward|prize)\b""")
    )
    private val pressure = cue("""\b(?:urgent(?:ly)?|immediately|right now|action required|expires?|deadline|last chance|will be (?:blocked|suspended|closed)|(?:by|before|due)\s+(?:midnight|tonight|today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday)|within\s+\d+\s*(?:mins?|minutes?|hours?|days?))\b""")
    private val negation = cue("""\b(?:never|do not|don't|no need to|not required to)\s*(?:\w+\s+){0,2}$""")
    private val localSuffixes = setOf("localhost", "local", "internal", "home.arpa", "test", "example", "invalid", "onion")
    private data class Organization(val name: Regex, val domains: Set<String>)

    private val organizations = listOf(
        Organization(cue("""\bhdfc\b"""), setOf("hdfc.bank.in", "hdfcbank.com")),
        Organization(cue("""\bicici\b"""), setOf("icici.bank.in", "icicibank.com")),
        Organization(cue("""\b(?:sbi|state bank of india)\b"""), setOf("sbi.bank.in", "sbi.co.in", "onlinesbi.sbi")),
        Organization(cue("""\bmicrosoft\b"""), setOf("microsoft.com", "microsoftonline.com", "live.com")),
        Organization(cue("""\bamazon\b"""), setOf("amazon.com", "amazon.in")),
        Organization(cue("""\bflipkart\b"""), setOf("flipkart.com"))
    )
}
