package com.phishsense.mobile.inspection

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class LinkInspectorTest {
    private fun inspect(value: String): LinkInspection {
        val result = LinkInspector.inspect(value)
        assertNull(result.error, result.error)
        return requireNotNull(result.inspection)
    }

    @Test fun preservesPathAndQueryWhileNormalizingSchemeAndHostname() {
        val link = inspect("HTTPS://Example.COM:8443/Docs/View?q=A%2Fb&lang=en#Part2")
        assertEquals("https://example.com:8443/Docs/View?q=A%2Fb&lang=en#Part2", link.normalizedUrl)
        assertEquals("example.com", link.hostname)
        assertEquals(8443, link.port)
        assertEquals("/Docs/View", link.path)
        assertEquals("q=A%2Fb&lang=en", link.query)
        assertEquals(2, link.queryParameterCount)
        assertEquals("Part2", link.fragment)
        assertFalse(link.assumedHttps)
    }

    @Test fun bareAndSharedBareLinksExplainAssumedScheme() {
        assertTrue(inspect("example.com/path").assumedHttps)
        val shared = inspect("Please check rnicrosoft.example/verify before opening it.")
        assertEquals("https://rnicrosoft.example/verify", shared.normalizedUrl)
        assertTrue(shared.assumedHttps)
    }

    @Test fun usesActualFullHostnameRatherThanBrandOrLastTwoLabels() {
        val link = inspect("https://login.bank.co.uk.evil.example/login?next=https%3A%2F%2Fmicrosoft.com")
        assertEquals("login.bank.co.uk.evil.example", link.hostname)
        assertEquals("login.bank.co.uk.evil.example", java.net.URI(link.normalizedUrl).host)
    }

    @Test fun userInfoIsNeverReturnedAndCannotBeSaved() {
        val link = inspect("https://microsoft.com:TOP_secret_425@evil.example/login")
        assertTrue(link.hadUserInfo)
        assertFalse(link.canSave)
        assertEquals("evil.example", link.hostname)
        assertEquals("https://evil.example/login", link.normalizedUrl)
        assertFalse(link.toString().contains("TOP_secret_425"))
        assertFalse(link.toString().contains("microsoft.com"))
    }

    @Test fun percentEncodedUserInfoIsAlsoConcealed() {
        val link = inspect("https://user%40name:p%40ss@evil.example/")
        assertFalse(link.canSave)
        assertFalse(link.toString().contains("user%40name"))
        assertFalse(link.toString().contains("p%40ss"))
    }

    @Test fun fieldCredentialMaskPreservesOffsetsAndHidesValues() {
        val value = "Check https://name:veryPrivate@evil.example/login and user@example.com"
        val redacted = LinkInspector.redactCredentialsForDisplay(value)
        assertEquals(value.length, redacted.length)
        assertFalse(redacted.contains("veryPrivate"))
        assertFalse(redacted.contains("name:"))
        assertTrue(redacted.contains("@evil.example/login"))
    }

    @Test fun masksCredentialsInsideWrappedQuotedAndEmbeddedUrls() {
        listOf("(https://user:privateValue@evil.example/login)",
            "\"https://user:privateValue@evil.example/login\"",
            "Read <https://user:privateValue@evil.example/login> now",
            "https://outer.example/?next=https://user:privateValue@evil.example/login",
            "prefixhttps://user:privateValue@evil.example/login").forEach { value ->
            val redacted = LinkInspector.redactCredentialsForDisplay(value)
            assertEquals(value, value.length, redacted.length)
            assertFalse(value, redacted.contains("privateValue"))
            assertFalse(value, redacted.contains("user:"))
            assertTrue(value, redacted.contains("@evil.example/login"))
        }
        val parsed = LinkInspector.inspect("https://user:privateValue@evil.example/login")
        assertFalse(parsed.toString().contains("privateValue"))
        assertFalse(requireNotNull(parsed.inspection).canSave)
    }

    @Test fun embeddedExplicitCredentialsAreRejectedBeforeReturningAnatomy() {
        val value = "https://outer.example/?next=https://user:privateValue@evil.example/login"
        assertTrue(LinkInspector.hasExplicitUserInfo(value))
        assertFalse(LinkInspector.hasExplicitUserInfo("https://example.com/path?q=public"))
        val result = LinkInspector.inspect(value)
        assertNull(result.inspection)
        assertTrue(result.error.orEmpty().contains("Remove"))
        assertFalse(result.toString().contains("privateValue"))
    }

    @Test fun rejectsEmailsUnsupportedSchemesAndMissingHosts() {
        listOf("user@example.com", "ftp://example.com/path", "file:///tmp/test", "javascript:alert(1)",
            "https:///path", "not-a-domain").forEach { value ->
            assertNull(value, LinkInspector.inspect(value).inspection)
            assertNotNull(value, LinkInspector.inspect(value).error)
        }
    }

    @Test fun multipleDistinctLinksRequireExplicitChoice() {
        val result = LinkInspector.inspect("First https://one.example/path then https://two.example/path")
        assertNull(result.inspection)
        assertTrue(result.error.orEmpty().contains("More than one"))
    }

    @Test fun unicodeHostnameHasVerifiedAsciiRoundtripPreview() {
        val link = inspect("https://bücher.example/catalogue")
        assertEquals("xn--bcher-kva.example", link.hostname)
        assertEquals("bücher.example", link.unicodeHostname)
        assertTrue(link.normalizedUrl.startsWith("https://xn--bcher-kva.example/"))
        assertTrue(link.observations.any { it.contains("Punycode") })
    }

    @Test fun visuallySimilarHostnameShowsExistingHeuristicFinding() {
        val link = inspect("https://rnicrosoft.example/verify")
        assertTrue(link.score >= .35f)
        assertTrue(link.reasons.any { it.contains("Visually similar brand") })
        assertEquals("heuristic-v1", link.engineVersion)
    }

    @Test fun decodedPreviewDoesNotModifyUrlOrTreatPlusAsSpace() {
        val link = inspect("https://example.com/a%2Fb?q=hello%20world+literal")
        assertEquals("/a/b", link.decodedPathPreview)
        assertEquals("q=hello world+literal", link.decodedQueryPreview)
        assertEquals("https://example.com/a%2Fb?q=hello%20world+literal", link.normalizedUrl)
    }

    @Test fun decodedControlsAreEscapedAndLossyUtf8IsNotDisplayed() {
        val link = inspect("https://example.com/%0A?x=%E2%80%AE")
        assertEquals("/\\u000A", link.decodedPathPreview)
        assertEquals("x=\\u202E", link.decodedQueryPreview)
        assertNull(inspect("https://example.com/%FF").decodedPathPreview)
        val preview = inspect("https://outer.example/?next=https%3A%2F%2Fuser%3AprivateValue%40evil.example").decodedQueryPreview.orEmpty()
        assertFalse(preview.contains("privateValue"))
        assertTrue(preview.contains("@evil.example"))
    }

    @Test fun rejectsMalformedAuthorityControlsAndEscapes() {
        listOf("https://example.com:70000/", "https://example.com:/", "https://example.com:abc/",
            "https://first@second@evil.example/", "https://example.com/%zz", "https://exa%2Fmple.com/",
            "https://example.com/\u202Eabc", "https://example.com/\u0085", "https://example.com\\path").forEach { value ->
            assertNull(value, LinkInspector.inspect(value).inspection)
        }
    }

    @Test fun bracketedLiteralIsParsedWithoutResolvingIt() {
        val link = inspect("https://[2001:db8::1]:8443/path")
        assertEquals("2001:db8::1", link.hostname)
        assertEquals("https://[2001:db8::1]:8443/path", link.normalizedUrl)
    }
}
