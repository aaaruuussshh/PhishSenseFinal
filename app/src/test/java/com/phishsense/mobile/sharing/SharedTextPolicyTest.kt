package com.phishsense.mobile.sharing

import org.junit.Assert.*
import org.junit.Test

class SharedTextPolicyTest {
    @Test fun acceptsExplicitPlainTextShareAndSelectionOnly() {
        assertEquals("https://example.com/path?q=1", SharedTextPolicy.receive("android.intent.action.SEND", "text/plain", " https://example.com/path?q=1 "))
        assertEquals("example.com", SharedTextPolicy.receive("android.intent.action.PROCESS_TEXT", "text/plain", "example.com"))
        assertNull(SharedTextPolicy.receive("android.intent.action.VIEW", "text/plain", "https://example.com"))
        assertNull(SharedTextPolicy.receive("android.intent.action.SEND", "image/png", "https://example.com"))
    }

    @Test fun blankMissingAndOversizedSharesDoNotRetainOriginalContent() {
        assertNull(SharedTextPolicy.receive("android.intent.action.SEND", "text/plain", "  "))
        assertNull(SharedTextPolicy.receive("android.intent.action.SEND", "text/plain", null))
        val response = SharedTextPolicy.receive("android.intent.action.SEND", "text/plain", "private".repeat(5000))
        assertEquals("Shared text is too long. Paste a single URL instead.", response)
    }
}
