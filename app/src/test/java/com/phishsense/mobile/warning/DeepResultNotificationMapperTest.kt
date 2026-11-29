package com.phishsense.mobile.warning

import com.phishsense.mobile.model.DeepScanResult
import com.phishsense.mobile.model.DeepScanStatus
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class DeepResultNotificationMapperTest {
    private fun content(verdict: String, score: Float? = null, status: DeepScanStatus = DeepScanStatus.COMPLETE) =
        DeepResultNotificationMapper.fromResult(DeepScanResult("scan", score, verdict, null, null, emptyList(), status))!!

    @Test fun likelySafeOnBackend100PointScaleDoesNotBecomeHigh() {
        for (score in listOf(5f, 45f, 99f, null)) {
            val result = content("LIKELY SAFE", score)
            assertEquals("LOW", result.risk)
            assertTrue(result.title.contains("LOW"))
            assertFalse(result.title.contains("HIGH"))
        }
    }

    @Test fun suspiciousUsesMediumRegardlessOfNumericScore() {
        assertEquals("MEDIUM", content("SUSPICIOUS", 45f).risk)
        assertEquals("MEDIUM", content("SUSPICIOUS", 99f).risk)
        assertTrue(content("SUSPICIOUS", 45f).title.contains("MEDIUM"))
    }

    @Test fun dangerousUsesHighEvenWithMissingOrSmallScore() {
        assertEquals("HIGH", content("DANGEROUS", null).risk)
        assertEquals("HIGH", content("DANGEROUS", 0f).risk)
        assertTrue(content("DANGEROUS", 90f).title.contains("HIGH"))
    }

    @Test fun aiUnavailableUsesUnavailableWording() {
        val result = content("AI_UNAVAILABLE", null, DeepScanStatus.UNAVAILABLE)
        assertEquals("UNAVAILABLE", result.risk)
        assertTrue(result.title.contains("unavailable"))
        assertEquals("UNAVAILABLE", content("AI_UNAVAILABLE").risk)
    }

    @Test fun failuresAndUnavailableStatusesNeverDisplaySafeOrHigh() {
        assertEquals("UNAVAILABLE", content("FAILED", null, DeepScanStatus.FAILED).risk)
        assertEquals("UNAVAILABLE", content("UNAVAILABLE", null, DeepScanStatus.UNAVAILABLE).risk)
        assertEquals("UNAVAILABLE", content("DANGEROUS", 99f, DeepScanStatus.FAILED).risk)
    }

    @Test fun unknownVerdictIsUnavailableRatherThanSafe() {
        assertEquals("UNAVAILABLE", content("UNKNOWN", 0f).risk)
    }

    @Test fun unfinishedResultsDoNotPostFinalNotification() {
        for (status in listOf(DeepScanStatus.PENDING, DeepScanStatus.RUNNING)) {
            assertNull(DeepResultNotificationMapper.fromResult(DeepScanResult("scan", 99f, "DANGEROUS", null, null, emptyList(), status)))
        }
    }
}
