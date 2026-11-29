package com.phishsense.mobile.manual

import com.phishsense.mobile.risk.model.RiskLevel
import org.junit.Assert.*
import org.junit.Test

class ManualScanPolicyTest {
    @Test fun acceptsInspectedHttpUrlsWithTheirExactPathAndQuery() {
        assertNull(ManualScanPolicy.validate("https://example.com/docs?file=A%2Fb#part"))
        assertNull(ManualScanPolicy.validate("http://example.com/"))
    }

    @Test fun rejectsCredentialsAndUnsupportedOrMalformedInputs() {
        listOf("https://name:secret@example.com", "https://outer.example/?next=https://name:secret@inner.example", "javascript:alert(1)", "ftp://example.com", "example.com",
            "https://exa mple.com", "https://example.com/%zz", "https://example.com:0", "https://example.com:").forEach {
            assertNotNull(it, ManualScanPolicy.validate(it))
        }
    }

    @Test fun onlySuspiciousBandsRequestDeepWork() {
        assertFalse(ManualScanPolicy.needsDeepScan(RiskLevel.LOW))
        assertTrue(ManualScanPolicy.needsDeepScan(RiskLevel.MEDIUM))
        assertTrue(ManualScanPolicy.needsDeepScan(RiskLevel.HIGH))
    }
}
