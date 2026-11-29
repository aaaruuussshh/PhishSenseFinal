package com.phishsense.mobile.qr

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test

class QrPayloadPolicyTest {
    @Test fun normalizesHostWhilePreservingEncodedPathQueryAndFragment() {
        val result = QrPayloadPolicy.inspect(" HTTPS://Example.COM:8443/docs/a%2Fb?next=%2Faccount&tag=A+B#section ")
        assertEquals("https://example.com:8443/docs/a%2Fb?next=%2Faccount&tag=A+B#section", result.url)
        assertEquals("example.com", result.hostname)
        assertNull(result.error)
    }

    @Test fun nonWebPayloadsAreNeitherReturnedNorReflectedInErrors() {
        listOf("WIFI:T:WPA;S:Home;P:TOP_SECRET_429;;", "mailto:private@example.com", "upi://pay?pa=private@bank",
            "geo:12.97,77.59", "javascript:alert('private')", "BEGIN:VCARD\nFN:Private Name\nEND:VCARD",
            "example.com/account", "Visit https://example.com", "https%3A%2F%2Fexample.com").forEach { input ->
            val result = QrPayloadPolicy.inspect(input)
            assertNull(input, result.url)
            assertNull(result.hostname)
            assertNotNull(result.error)
            assertFalse(result.toString().contains("TOP_SECRET_429"))
            assertFalse(result.toString().contains("private@example.com"))
        }
    }

    @Test fun credentialsIncludingEncodedNestedUserInfoAreHidden() {
        listOf("https://user:TOP_SECRET_429@example.com/", "https://user%40name:p%40ss@example.com/",
            "https://example.com/?next=https%3A%2F%2Fuser%3ATOP_SECRET_429%40other.example%2F").forEach {
            val result = QrPayloadPolicy.inspect(it)
            assertNull(result.url)
            assertFalse(result.toString().contains("TOP_SECRET_429"))
            assertFalse(result.toString().contains("p%40ss"))
        }
    }

    @Test fun multipleCandidatesAndMalformedInputAreRejected() {
        listOf("https://a.example https://b.example", "https://a.example\nhttps://b.example",
            "https://a.example,https://b.example", "https://a.example/?next=https://b.example",
            "https://example.com/%zz", "https://example.com:99999", "https://example.com/\u200Bprivate",
            "https://example.com/\\other", "https://example.com/" + "a".repeat(8192)).forEach {
            assertNull(it, QrPayloadPolicy.inspect(it).url)
        }
    }

    @Test fun misleadingBrandStillReturnsActualHostnameForOfflineInspection() {
        val result = QrPayloadPolicy.inspect("https://microsoft.com.evil.example/login")
        assertEquals("microsoft.com.evil.example", result.hostname)
        assertEquals("https://microsoft.com.evil.example/login", result.url)
    }

    @Test fun legitimateLiteralPercentEscapesAreNotMistakenForInvalidSecondLayer() {
        assertEquals("https://example.com/offers/50%25", QrPayloadPolicy.inspect("https://example.com/offers/50%25").url)
    }
}
