package com.phishsense.mobile.network

import com.google.gson.Gson
import com.phishsense.mobile.network.dto.BrowserForensicsFindingDto
import com.phishsense.mobile.network.dto.BrowserForensicsFormDto
import com.phishsense.mobile.network.dto.BrowserForensicsHostDto
import com.phishsense.mobile.network.dto.BrowserForensicsNavigationDto
import com.phishsense.mobile.network.dto.BrowserForensicsResponseDto
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class BrowserForensicsMapperTest {
    private fun valid() = BrowserForensicsResponseDto(
        status = "COMPLETE",
        requestedUrl = "https://example.com/start",
        finalUrl = "https://example.com/sign-in",
        pageTitle = "Sign in",
        forms = listOf(BrowserForensicsFormDto(
            actionUrl = "https://identity.example.org/session", actionHost = "identity.example.org",
            method = "POST", sensitiveFields = listOf("password", "email"),
            crossOrigin = true, insecureTransport = false
        )),
        navigations = listOf(
            BrowserForensicsNavigationDto("https://example.com/start", 302, "initial"),
            BrowserForensicsNavigationDto("https://example.com/sign-in", 200, "http_redirect")
        ),
        networkHosts = listOf(BrowserForensicsHostDto("example.com", 2)),
        findings = listOf(BrowserForensicsFindingDto("CROSS_ORIGIN_FORM", "MEDIUM",
            "Sensitive form uses another origin", "Action host: identity.example.org")),
        limitations = listOf("Passive observation; forms were not submitted")
    )

    @Test fun preservesObservedDestinationsAndEvidenceWithoutConvertingToAVerdict() {
        val result = BrowserForensicsMapper.map(valid())
        assertNull(result.error)
        assertEquals("COMPLETE", result.response?.status)
        assertEquals("https://identity.example.org/session", result.response?.forms?.first()?.actionUrl)
        assertEquals("MEDIUM", result.response?.findings?.first()?.severity)
        assertEquals(302, result.response?.navigations?.first()?.status)
    }

    @Test fun partialCaptureFailureRemainsPartialAndExplainsItsLimit() {
        val partial = valid().copy(status = "PARTIAL", finalUrl = null, pageTitle = null,
            forms = emptyList(), navigations = emptyList(), networkHosts = emptyList(),
            findings = emptyList(), limitations = listOf("Page navigation timed out; capture incomplete"))
        val result = BrowserForensicsMapper.map(partial)
        assertNull(result.error)
        assertEquals("PARTIAL", result.response?.status)
        assertTrue(result.response?.limitations?.first().orEmpty().contains("timed out"))
        assertNull(BrowserForensicsMapper.map(partial.copy(limitations = emptyList())).response)
    }

    @Test fun unavailableAndUnknownStatusesNeverBecomeCompletedObservations() {
        val unavailable = BrowserForensicsMapper.map(BrowserForensicsResponseDto(
            status = "UNAVAILABLE", limitations = listOf("Browser executable missing")))
        assertNull(unavailable.response)
        assertEquals("Browser executable missing", unavailable.error)
        listOf(null, "SAFE", "FAILED", "complete").forEach { status ->
            assertNull(BrowserForensicsMapper.map(valid().copy(status = status)).response)
        }
    }

    @Test fun acceptsUnknownJavascriptDestinationWithoutInventingAHost() {
        val form = BrowserForensicsFormDto(method = "JAVASCRIPT", sensitiveFields = listOf("password"),
            crossOrigin = false, insecureTransport = false)
        val result = BrowserForensicsMapper.map(valid().copy(forms = listOf(form)))
        assertNotNull(result.response)
        assertNull(result.response?.forms?.first()?.actionUrl)
        assertNull(result.response?.forms?.first()?.actionHost)
        // A native form may use an unsupported action URL; its known method does not establish a destination.
        assertNotNull(BrowserForensicsMapper.map(valid().copy(forms = listOf(form.copy(method = "POST")))).response)
        assertNull(BrowserForensicsMapper.map(valid().copy(forms = listOf(form.copy(method = null)))).response)
    }

    @Test fun rejectsMissingArraysAndNullJsonElementsInsteadOfShowingAnEmptySuccess() {
        val gson = Gson()
        val incomplete = gson.fromJson("""{"status":"COMPLETE","requestedUrl":"https://example.com/"}""",
            BrowserForensicsResponseDto::class.java)
        assertNull(BrowserForensicsMapper.map(incomplete).response)
        listOf(
            valid().copy(forms = null), valid().copy(navigations = null),
            valid().copy(networkHosts = null), valid().copy(findings = null),
            valid().copy(limitations = null), valid().copy(forms = listOf(null)),
            valid().copy(navigations = listOf(null)), valid().copy(findings = listOf(null)),
            valid().copy(networkHosts = listOf(null)), valid().copy(limitations = listOf(null))
        ).forEach { assertNull(BrowserForensicsMapper.map(it).response) }
    }

    @Test fun rejectsMalformedEvidenceAndImpossibleCounts() {
        listOf(
            valid().copy(networkHosts = listOf(BrowserForensicsHostDto("example.com", -1))),
            valid().copy(networkHosts = listOf(BrowserForensicsHostDto("example.com", null))),
            valid().copy(navigations = listOf(BrowserForensicsNavigationDto("https://example.com/", 999, "initial"))),
            valid().copy(findings = listOf(BrowserForensicsFindingDto("CODE", "SAFE", "Summary", "Evidence"))),
            valid().copy(findings = listOf(BrowserForensicsFindingDto("CODE", "HIGH", "Summary", null))),
            valid().copy(forms = listOf(valid().forms!!.first()!!.copy(sensitiveFields = null))),
            valid().copy(forms = listOf(valid().forms!!.first()!!.copy(crossOrigin = null))),
            valid().copy(requestedUrl = "")
        ).forEach { assertNull(BrowserForensicsMapper.map(it).response) }
    }

    @Test fun emptySuccessfulEnvelopeIsRejectedButAnObservedEmptyPageIsValid() {
        val empty = valid().copy(finalUrl = null, forms = emptyList(), navigations = emptyList(),
            networkHosts = emptyList(), findings = emptyList())
        assertNull(BrowserForensicsMapper.map(empty).response)
        assertNotNull(BrowserForensicsMapper.map(empty.copy(finalUrl = "https://example.com/empty")).response)
    }
}
