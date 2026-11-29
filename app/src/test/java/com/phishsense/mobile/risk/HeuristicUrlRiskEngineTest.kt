package com.phishsense.mobile.risk

import com.phishsense.mobile.risk.model.RiskLevel
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class HeuristicUrlRiskEngineTest {

    private val engine = HeuristicUrlRiskEngine()

    @Test
    fun unverifiedPromotionalLinksRequireReviewWithoutDeclaringPhishing() {
        for (url in listOf("https://gambah.com/?promo=steve10k", "https://example.com/?%70romo=offer", "https://example.com/?referral=friend")) {
            assertEquals(url, RiskLevel.MEDIUM, engine.analyze(url).riskLevel)
            assertTrue(engine.analyze(url).reasons.any { it.contains("review needed") })
        }
        for (url in listOf("https://amazon.in/?promo=sale", "https://example.com/?utm_source=mail", "https://example.com/promotions")) {
            assertEquals(url, RiskLevel.LOW, engine.analyze(url).riskLevel)
        }
    }

    @Test
    fun digitLookalikesEscalateWithoutFlaggingOfficialHostsOrPaths() {
        for (host in listOf("goog1e.com", "g00gle.com", "micr0soft.com", "paypa1.com", "app1e.com", "faceb00k.com", "google.com.evil.example")) {
            assertEquals(host, RiskLevel.MEDIUM, engine.analyze("https://$host").riskLevel)
        }
        for (url in listOf("https://google.com", "https://accounts.google.com", "https://example.com/google", "https://sbi.bank.in")) {
            assertEquals(url, RiskLevel.LOW, engine.analyze(url).riskLevel)
        }
    }

    @Test
    fun officialSbiDomainsStayLowButImpersonatorEscalates() {
        for (url in listOf("https://sbi.bank.in", "https://onlinesbi.sbi", "https://retail.onlinesbi.sbi/retail/login.htm")) {
            assertEquals(url, RiskLevel.LOW, engine.analyze(url).riskLevel)
        }
        assertEquals(RiskLevel.HIGH, engine.analyze("https://sbi-account-verify.example/login").riskLevel)
    }

    @Test
    fun exampleDomainIsLowRisk() {
        val result = engine.analyze("https://example.com")

        assertEquals(RiskLevel.LOW, result.riskLevel)
        assertEquals(0.0f, result.score, 0.0001f)
        assertEquals("heuristic-v1", result.modelVersion)
    }

    @Test
    fun brandDomainMismatchIsHighRisk() {
        val result = engine.analyze("https://amazon-login-security.example/signin")

        assertEquals(RiskLevel.HIGH, result.riskLevel)
        assertTrue(result.reasons.any { it.contains("Brand token 'amazon'") })
    }

    @Test
    fun rnMicrosoftLookalikeIsEscalatedButOfficialDomainIsNot() {
        val lookalike = engine.analyze("https://rnicrosoft.com")
        val official = engine.analyze("https://microsoft.com")

        assertEquals(RiskLevel.MEDIUM, lookalike.riskLevel)
        assertTrue(lookalike.reasons.any { it.contains("Visually similar brand token 'microsoft'") })
        assertEquals(RiskLevel.LOW, official.riskLevel)
    }

    @Test
    fun ipHostnameIsFlagged() {
        val result = engine.analyze("http://192.0.2.10/login")

        assertTrue(result.reasons.contains("Hostname is an IP address"))
        assertTrue(result.score > 0.0f)
    }

    @Test
    fun punycodeHostnameIsFlagged() {
        val result = engine.analyze("https://xn--example-test.invalid")

        assertTrue(result.reasons.contains("Punycode hostname detected"))
        assertTrue(result.score >= 0.32f)
    }

    @Test
    fun multipleSuspiciousFeaturesProduceHighRisk() {
        val result = engine.analyze(
            "http://amazon-login-security-12345.top/account/verify"
        )

        assertEquals(RiskLevel.HIGH, result.riskLevel)
        assertTrue(result.reasons.size >= 4)
        assertTrue(result.score <= 1.0f)
    }

    @Test
    fun scoringIsDeterministic() {
        val url = "https://amazon-login-security.example/signin"

        assertEquals(engine.analyze(url), engine.analyze(url))
    }

    @Test
    fun ordinaryFirstPartyLoginWordsAreExpected() {
        for (url in listOf(
            "https://account.apple.com/", "https://login.microsoftonline.com/",
            "https://github.com/login", "https://www.paypal.com/signin",
        )) {
            val result = engine.analyze(url)
            assertEquals(url, RiskLevel.LOW, result.riskLevel)
            assertEquals(url, 0f, result.score, 0.0001f)
            assertTrue(url, result.reasons.isEmpty())
        }
    }

    @Test
    fun userInformationAndNonstandardPortsRequireReview() {
        val cases = mapOf(
            "https://apple.com@review-required.example/login" to "user information",
            "https://support.apple.com:8080/login" to "nonstandard web port",
        )
        for ((url, reason) in cases) {
            val result = engine.analyze(url)
            assertEquals(url, RiskLevel.MEDIUM, result.riskLevel)
            assertTrue(url, result.reasons.any { reason in it })
        }
    }
}
