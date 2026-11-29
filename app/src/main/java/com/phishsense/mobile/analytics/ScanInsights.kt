package com.phishsense.mobile.analytics

import com.phishsense.mobile.data.local.ScanEntity
import com.phishsense.mobile.model.DeepScanStatus
import com.phishsense.mobile.risk.model.RiskLevel
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.util.Locale

enum class SavedDeepOutcome { LOCAL_ONLY, COMPLETE, WAITING, UNAVAILABLE, FAILED, UNRECOGNIZED }

data class LocalBandCount(val level: RiskLevel, val count: Int)
data class DailyScanCount(val date: LocalDate, val count: Int)
data class ReasonCount(val reason: String, val count: Int)
data class VerdictTransition(val local: RiskLevel, val final: RiskLevel, val count: Int)

data class ScanInsightsSummary(
    val totalScans: Int,
    val uniqueDomains: Int,
    val localBands: List<LocalBandCount>,
    val deepOutcomes: Map<SavedDeepOutcome, Int>,
    val comparableVerdicts: Int,
    val changedVerdicts: Int,
    val transitions: List<VerdictTransition>,
    val reasons: List<ReasonCount>,
    val activity: List<DailyScanCount>,
    val zoneId: String
) {
    fun outcomeCount(outcome: SavedDeepOutcome): Int = deepOutcomes[outcome] ?: 0
}

/** Describes saved decisions. It does not infer model accuracy or attacks prevented. */
object ScanInsights {
    fun summarize(
        scans: List<ScanEntity>,
        nowMillis: Long,
        zone: ZoneId
    ): ScanInsightsSummary {
        val today = Instant.ofEpochMilli(nowMillis).atZone(zone).toLocalDate()
        val dates = (6L downTo 0L).map(today::minusDays)
        val activityCounts = scans.asSequence()
            .filter { it.timestamp <= nowMillis }
            .map { Instant.ofEpochMilli(it.timestamp).atZone(zone).toLocalDate() }
            .filter { it in dates }
            .groupingBy { it }.eachCount()

        val outcomeCounts = scans.groupingBy(::outcome).eachCount()
        val compared = scans.mapNotNull { scan ->
            if (outcome(scan) != SavedDeepOutcome.COMPLETE) null
            else finalBand(scan.finalVerdict)?.let { scan.localRiskLevel to it }
        }
        val transitions = compared.groupingBy { it }.eachCount()
            .map { (pair, count) -> VerdictTransition(pair.first, pair.second, count) }
            .sortedWith(compareByDescending<VerdictTransition> { it.count }
                .thenBy { it.local.ordinal }.thenBy { it.final.ordinal })
        val reasons = scans.asSequence()
            .flatMap { scan -> scan.localReasons.map(String::trim).filter(String::isNotEmpty).distinct().asSequence() }
            .groupingBy { it }.eachCount()
            .map { (reason, count) -> ReasonCount(reason, count) }
            .sortedWith(compareByDescending<ReasonCount> { it.count }
                .thenBy { it.reason.lowercase(Locale.ROOT) }.thenBy { it.reason })

        return ScanInsightsSummary(
            totalScans = scans.size,
            uniqueDomains = scans.map { it.hostname.trim().lowercase(Locale.ROOT) }.filter(String::isNotEmpty).distinct().size,
            localBands = RiskLevel.entries.map { level -> LocalBandCount(level, scans.count { it.localRiskLevel == level }) },
            deepOutcomes = SavedDeepOutcome.entries.associateWith { outcomeCounts[it] ?: 0 },
            comparableVerdicts = compared.size,
            changedVerdicts = compared.count { it.first != it.second },
            transitions = transitions,
            reasons = reasons,
            activity = dates.map { DailyScanCount(it, activityCounts[it] ?: 0) },
            zoneId = zone.id
        )
    }

    fun finalBand(verdict: String?): RiskLevel? = when (verdict?.trim()?.uppercase(Locale.ROOT)) {
        "DANGEROUS" -> RiskLevel.HIGH
        "SUSPICIOUS" -> RiskLevel.MEDIUM
        "LIKELY SAFE" -> RiskLevel.LOW
        else -> null
    }

    private fun outcome(scan: ScanEntity): SavedDeepOutcome = when (scan.deepScanStatus) {
        DeepScanStatus.FAILED -> SavedDeepOutcome.FAILED
        DeepScanStatus.UNAVAILABLE -> SavedDeepOutcome.UNAVAILABLE
        DeepScanStatus.PENDING, DeepScanStatus.RUNNING -> SavedDeepOutcome.WAITING
        DeepScanStatus.COMPLETE -> when {
            finalBand(scan.finalVerdict) != null -> SavedDeepOutcome.COMPLETE
            scan.finalVerdict?.trim()?.uppercase(Locale.ROOT) in setOf("AI_UNAVAILABLE", "UNAVAILABLE") -> SavedDeepOutcome.UNAVAILABLE
            scan.finalVerdict.isNullOrBlank() && scan.localRiskLevel == RiskLevel.LOW -> SavedDeepOutcome.LOCAL_ONLY
            else -> SavedDeepOutcome.UNRECOGNIZED
        }
    }
}
