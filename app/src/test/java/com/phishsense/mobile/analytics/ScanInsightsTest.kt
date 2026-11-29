package com.phishsense.mobile.analytics

import com.phishsense.mobile.data.local.ScanEntity
import com.phishsense.mobile.model.DeepScanStatus
import com.phishsense.mobile.risk.model.RiskLevel
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class ScanInsightsTest {
    private val now = Instant.parse("2026-11-13T12:00:00Z").toEpochMilli()
    private val utc = ZoneId.of("UTC")

    private fun scan(id: String, level: RiskLevel = RiskLevel.LOW, status: DeepScanStatus = DeepScanStatus.COMPLETE,
        verdict: String? = null, timestamp: Long = now, reasons: List<String> = emptyList(), hostname: String = "example.com") =
        ScanEntity(id, timestamp, "https://$hostname/path", hostname, null, null, .2f, level, reasons,
            "heuristic-v1", status, finalVerdict = verdict)

    @Test fun emptySummaryHasSevenZeroDaysAndNoInventedEvents() {
        val result = ScanInsights.summarize(emptyList(), now, utc)
        assertEquals(0, result.totalScans)
        assertEquals(0, result.uniqueDomains)
        assertTrue(result.localBands.all { it.count == 0 })
        assertTrue(result.deepOutcomes.values.all { it == 0 })
        assertEquals(7, result.activity.size)
        assertTrue(result.activity.all { it.count == 0 })
        assertTrue(result.reasons.isEmpty())
    }

    @Test fun localBandsAndDomainsComeFromActualRows() {
        val rows = listOf(scan("a", hostname = "Example.COM"), scan("b", level = RiskLevel.MEDIUM),
            scan("c", level = RiskLevel.HIGH, hostname = "second.example"), scan("d", hostname = ""))
        val result = ScanInsights.summarize(rows, now, utc)
        assertEquals(4, result.totalScans)
        assertEquals(2, result.uniqueDomains)
        assertEquals(listOf(2, 1, 1), result.localBands.map { it.count })
    }

    @Test fun deepCompletionExcludesLocalOnlyAndUnknownOutcomes() {
        val rows = listOf(scan("local"), scan("complete", level = RiskLevel.MEDIUM, verdict = "DANGEROUS"),
            scan("waiting", status = DeepScanStatus.RUNNING), scan("unavailable", status = DeepScanStatus.UNAVAILABLE),
            scan("failed", status = DeepScanStatus.FAILED), scan("unknown", level = RiskLevel.HIGH, verdict = "UNKNOWN"),
            scan("missing", level = RiskLevel.HIGH), scan("ai", verdict = "AI_UNAVAILABLE"))
        val result = ScanInsights.summarize(rows, now, utc)
        assertEquals(1, result.outcomeCount(SavedDeepOutcome.LOCAL_ONLY))
        assertEquals(1, result.outcomeCount(SavedDeepOutcome.COMPLETE))
        assertEquals(1, result.outcomeCount(SavedDeepOutcome.WAITING))
        assertEquals(2, result.outcomeCount(SavedDeepOutcome.UNAVAILABLE))
        assertEquals(1, result.outcomeCount(SavedDeepOutcome.FAILED))
        assertEquals(2, result.outcomeCount(SavedDeepOutcome.UNRECOGNIZED))
        assertEquals(rows.size, result.deepOutcomes.values.sum())
        assertEquals(1, result.comparableVerdicts)
        assertEquals(1, result.changedVerdicts)
    }

    @Test fun transitionsDescribeOnlyKnownCompletedBackendDecisions() {
        val result = ScanInsights.summarize(listOf(
            scan("a", level = RiskLevel.MEDIUM, verdict = " dangerous "),
            scan("b", level = RiskLevel.HIGH, verdict = "LIKELY SAFE"),
            scan("c", level = RiskLevel.MEDIUM, verdict = "SUSPICIOUS"),
            scan("d", level = RiskLevel.HIGH, status = DeepScanStatus.PENDING, verdict = "DANGEROUS"),
            scan("e", level = RiskLevel.HIGH, verdict = "not-a-verdict")
        ), now, utc)
        assertEquals(3, result.comparableVerdicts)
        assertEquals(2, result.changedVerdicts)
        assertEquals(3, result.transitions.sumOf { it.count })
        assertTrue(result.transitions.any { it.local == RiskLevel.HIGH && it.final == RiskLevel.LOW })
    }

    @Test fun exactReasonsCountOncePerScanAndTiesSortDeterministically() {
        val result = ScanInsights.summarize(listOf(
            scan("a", reasons = listOf(" IP host ", "IP host", "", "Brand mismatch")),
            scan("b", reasons = listOf("IP host", "HTTP link"))
        ), now, utc)
        assertEquals(listOf(ReasonCount("IP host", 2), ReasonCount("Brand mismatch", 1), ReasonCount("HTTP link", 1)), result.reasons)
    }

    @Test fun calendarBucketsUseSelectedZoneAndExcludeOldAndFutureTimestamps() {
        val boundaryNow = Instant.parse("2026-11-13T00:15:00Z").toEpochMilli()
        val rows = listOf(
            scan("today", timestamp = Instant.parse("2026-11-12T20:00:00Z").toEpochMilli()),
            scan("previous", timestamp = Instant.parse("2026-11-12T17:00:00Z").toEpochMilli()),
            scan("old", timestamp = Instant.parse("2026-11-06T00:00:00Z").toEpochMilli()),
            scan("future", timestamp = boundaryNow + 60_000)
        )
        val result = ScanInsights.summarize(rows, boundaryNow, ZoneId.of("Asia/Kolkata"))
        assertEquals(LocalDate.of(2026, 11, 13), result.activity.last().date)
        assertEquals(1, result.activity.last().count)
        assertEquals(1, result.activity[result.activity.lastIndex - 1].count)
        assertEquals(2, result.activity.sumOf { it.count })
        assertEquals(4, result.totalScans)
    }

    @Test fun daylightSavingTransitionStillGroupsByCalendarDate() {
        val ny = ZoneId.of("America/New_York")
        val now = Instant.parse("2026-11-02T12:00:00Z").toEpochMilli()
        val result = ScanInsights.summarize(listOf(
            scan("first-one-thirty", timestamp = Instant.parse("2026-11-01T05:30:00Z").toEpochMilli()),
            scan("second-one-thirty", timestamp = Instant.parse("2026-11-01T06:30:00Z").toEpochMilli())
        ), now, ny)
        assertEquals(2, result.activity.single { it.date == LocalDate.of(2026, 11, 1) }.count)
        assertEquals(7, result.activity.map { it.date }.distinct().size)
    }
}
