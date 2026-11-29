package com.phishsense.mobile.risk.v6

import com.phishsense.mobile.risk.UrlRiskEngine
import com.phishsense.mobile.risk.model.LocalUrlResult
import com.phishsense.mobile.risk.model.RiskLevel
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class V6UrlRiskEngineTest {
    private val low = LocalUrlResult("https://example.org/reference", 0f, RiskLevel.LOW, emptyList(), "rules")

    private fun engine(local: LocalUrlResult, model: V6Score?) =
        V6UrlRiskEngine(object : UrlRiskEngine {
            override fun analyze(url: String) = local.copy(url = url)
        }) { model }

    @Test
    fun modelCanRequestReviewOfAnOtherwiseLowRiskLink() {
        val result = engine(low, V6Score(0.8, true)).analyze(low.url)
        assertEquals(RiskLevel.MEDIUM, result.riskLevel)
        assertTrue(result.reasons.any { it.startsWith("V6 URL model") })
    }

    @Test
    fun routineFirstPartyLinksDoNotEscalateOnModelSignalAlone() {
        val model = engine(low, V6Score(0.8, true))
        for (url in listOf(
            "https://apple.com", "https://www.apple.com/in/iphone/",
            "https://account.apple.com/", "https://login.microsoftonline.com/",
            "https://github.com/login?return_to=%2Fpython%2Fcpython",
            "https://www.adobe.com/", "https://stackoverflow.com/help",
            "https://www.axisbank.com/", "https://www.axis.bank.in/", "https://paytm.com/",
            "https://www.icici.bank.in/",
            "https://www.kotak.bank.in/en/home.html", "https://www.primevideo.com/",
            "https://canarabank.com/", "https://www.canarabank.bank.in/",
            "https://www.cloudflare.com/",
            "https://go.dev/", "https://groww.in/", "https://www.yesbank.in/", "https://www.yes.bank.in/",
        )) {
            val result = model.analyze(url)
            assertEquals(url, RiskLevel.LOW, result.riskLevel)
            assertEquals(url, 0f, result.score, 0.0001f)
            assertTrue(url, result.reasons.isEmpty())
            assertEquals("rules + V6", result.modelVersion)
        }
    }

    @Test
    fun firstPartyRuleDoesNotCoverLookalikesOrForwardedLinks() {
        val model = engine(low, V6Score(0.8, true))
        for (url in listOf(
            "https://apple.com.lookalike.example/", "https://account.apple.com@lookalike.example/",
            "https://support.apple.com:8443/", "http://apple.com/",
            "https://apple.com/?redirect=https%3A%2F%2Flookalike.example",
            "https://support.apple.com/?next=%2F%2Flookalike.example%2F",
            "https://www.google.com/url?q=https%3A%2F%2Flookalike.example",
            "https://github.com/example-user/unverified-repository",
            "https://docs.google.com/forms/example",
            "https://www.adobe.com.example/", "https://stackoverflow.com/questions/1/example",
            "https://www.axis.bank.in.example/", "https://paytm.com/?next=https%3A%2F%2Flookalike.example",
        )) {
            assertEquals(url, RiskLevel.MEDIUM, model.analyze(url).riskLevel)
        }
    }

    @Test
    fun modelCannotClearAHeuristicWarning() {
        val high = low.copy(score = 0.9f, riskLevel = RiskLevel.HIGH, reasons = listOf("Heuristic warning"))
        val result = engine(high, V6Score(0.1, false)).analyze(high.url)
        assertEquals(high.copy(modelVersion = "rules + V6"), result)
        val officialResult = engine(high, V6Score(0.8, true)).analyze("https://apple.com/")
        assertEquals(RiskLevel.HIGH, officialResult.riskLevel)
        assertTrue("Heuristic warning" in officialResult.reasons)
    }

    @Test
    fun unavailableModelKeepsTheHeuristicResult() {
        assertEquals(low, engine(low, null).analyze(low.url))
    }
}
