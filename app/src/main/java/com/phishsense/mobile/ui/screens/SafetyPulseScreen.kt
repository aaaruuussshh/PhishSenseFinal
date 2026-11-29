package com.phishsense.mobile.ui.screens

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.phishsense.mobile.analytics.LocalBandCount
import com.phishsense.mobile.analytics.SavedDeepOutcome
import com.phishsense.mobile.analytics.ScanInsights
import com.phishsense.mobile.analytics.ScanInsightsSummary
import com.phishsense.mobile.data.local.ScanEntity
import com.phishsense.mobile.risk.model.RiskLevel
import com.phishsense.mobile.ui.components.AnalysisSectionCard
import com.phishsense.mobile.ui.components.CyberMetricCard
import com.phishsense.mobile.ui.components.CyberTopBar
import com.phishsense.mobile.ui.components.EvidenceRow
import com.phishsense.mobile.ui.theme.CyberCyan
import com.phishsense.mobile.ui.theme.CyberDivider
import com.phishsense.mobile.ui.theme.CyberHigh
import com.phishsense.mobile.ui.theme.CyberLow
import com.phishsense.mobile.ui.theme.CyberMedium
import com.phishsense.mobile.ui.theme.CyberMuted
import com.phishsense.mobile.ui.theme.CyberPrimary
import com.phishsense.mobile.ui.theme.CyberSurfaceRaised
import com.phishsense.mobile.ui.theme.CyberText
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import kotlinx.coroutines.delay

@Composable
fun SafetyPulseScreen(scans: List<ScanEntity>, onBack: () -> Unit) {
    var nowMillis by remember { mutableLongStateOf(System.currentTimeMillis()) }
    LaunchedEffect(scans) {
        nowMillis = System.currentTimeMillis()
        while (true) {
            delay(60_000)
            nowMillis = System.currentTimeMillis()
        }
    }
    val zone = ZoneId.systemDefault()
    val summary = remember(scans, nowMillis, zone) { ScanInsights.summarize(scans, nowMillis, zone) }
    Column(Modifier.fillMaxSize()) {
        CyberTopBar(title = "Safety Pulse", onBack = onBack)
        LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(18.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
            item {
                Text("A picture of your saved scans", color = CyberText, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                Text("Every count below comes from records on this device. These charts do not measure detection accuracy or attacks blocked.",
                    color = CyberMuted, style = MaterialTheme.typography.bodySmall, modifier = Modifier.padding(top = 4.dp))
            }
            item {
                AnalysisSectionCard("Local risk distribution") {
                    LocalDistribution(summary.localBands, summary.totalScans)
                    summary.localBands.forEach { EvidenceRow("${it.level.name} · local", "${it.count} scans", pulseColor(it.level)) }
                    if (summary.totalScans == 0) Text("No saved scans yet. Check a link or receive a supported notification to populate this view.", color = CyberMuted,
                        style = MaterialTheme.typography.bodyMedium)
                }
            }
            item {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    CyberMetricCard("Hostnames seen", summary.uniqueDomains.toString(), Modifier.weight(1f), CyberCyan)
                    CyberMetricCard("Last 7 days", summary.activity.sumOf { it.count }.toString(), Modifier.weight(1f), CyberPrimary)
                }
            }
            item { ActivityCard(summary) }
            item {
                AnalysisSectionCard("Deep analysis outcomes") {
                    EvidenceRow("Completed with verdict", summary.outcomeCount(SavedDeepOutcome.COMPLETE).toString(), CyberPrimary)
                    EvidenceRow("Waiting / running", summary.outcomeCount(SavedDeepOutcome.WAITING).toString(), CyberCyan)
                    EvidenceRow("Unavailable", summary.outcomeCount(SavedDeepOutcome.UNAVAILABLE).toString(), CyberMedium)
                    EvidenceRow("Failed", summary.outcomeCount(SavedDeepOutcome.FAILED).toString(), CyberHigh)
                    EvidenceRow("Local-only completion", summary.outcomeCount(SavedDeepOutcome.LOCAL_ONLY).toString())
                    EvidenceRow("Unrecognized / incomplete", summary.outcomeCount(SavedDeepOutcome.UNRECOGNIZED).toString(), CyberMuted)
                    Text("LOW scans completed locally are separate from completed backend verdicts.", color = CyberMuted,
                        style = MaterialTheme.typography.bodySmall, modifier = Modifier.padding(top = 6.dp))
                }
            }
            item {
                AnalysisSectionCard("When the backend changed the local view") {
                    if (summary.comparableVerdicts == 0) {
                        Text("No completed backend verdicts are available to compare yet.", color = CyberMuted)
                    } else {
                        Text("${summary.changedVerdicts} of ${summary.comparableVerdicts} saved backend verdicts differ from the local band.",
                            color = CyberText, style = MaterialTheme.typography.bodyMedium)
                        summary.transitions.forEach {
                            EvidenceRow("${it.local.name} → ${it.final.name}", "${it.count} scans", if (it.local == it.final) CyberMuted else CyberCyan)
                        }
                    }
                    Text("Differences describe saved decisions, not proven errors or accuracy. Unavailable and unknown outcomes are excluded.", color = CyberMuted,
                        style = MaterialTheme.typography.bodySmall, modifier = Modifier.padding(top = 6.dp))
                }
            }
            item {
                AnalysisSectionCard("Most frequent local signals") {
                    if (summary.reasons.isEmpty()) Text("No local rule reasons are saved yet.", color = CyberMuted)
                    else {
                        val maximum = summary.reasons.first().count.coerceAtLeast(1)
                        summary.reasons.take(5).forEach { reason ->
                            Text(reason.reason, color = CyberText, style = MaterialTheme.typography.bodyMedium, modifier = Modifier.padding(top = 8.dp))
                            Row(Modifier.fillMaxWidth().padding(top = 4.dp), verticalAlignment = Alignment.CenterVertically) {
                                Box(Modifier.weight(1f).height(6.dp).clip(RoundedCornerShape(6.dp)).background(CyberSurfaceRaised)) {
                                    Box(Modifier.fillMaxWidth(reason.count.toFloat() / maximum).height(6.dp).background(CyberCyan))
                                }
                                Spacer(Modifier.width(10.dp))
                                Text("${reason.count} scans", color = CyberCyan, style = MaterialTheme.typography.labelMedium)
                            }
                        }
                    }
                    Text("Each reason counts once per scan. Only the five most frequent exact stored reasons are shown.", color = CyberMuted,
                        style = MaterialTheme.typography.bodySmall, modifier = Modifier.padding(top = 10.dp))
                }
            }
        }
    }
}

@Composable
private fun LocalDistribution(bands: List<LocalBandCount>, total: Int) {
    val trackColor = CyberDivider
    val bandColors = bands.map { pulseColor(it.level) }
    var appeared by remember { mutableStateOf(false) }
    LaunchedEffect(Unit) { appeared = true }
    val progress by animateFloatAsState(if (appeared) 1f else 0f, tween(850), label = "local-distribution-reveal")
    val description = "Local risk distribution: ${bands.joinToString { "${it.count} ${it.level.name.lowercase()}" }}. $total saved scans."
    Box(Modifier.fillMaxWidth().padding(vertical = 12.dp), contentAlignment = Alignment.Center) {
        Canvas(Modifier.size(216.dp).clearAndSetSemantics { contentDescription = description }) {
            val stroke = 20.dp.toPx()
            val inset = stroke / 2f
            val arcSize = Size(size.width - stroke, size.height - stroke)
            drawArc(trackColor, -90f, 360f, false, topLeft = androidx.compose.ui.geometry.Offset(inset, inset), size = arcSize,
                style = Stroke(stroke, cap = StrokeCap.Butt))
            var start = -90f
            bands.forEachIndexed { index, band ->
                val sweep = if (total == 0) 0f else band.count.toFloat() / total * 360f
                if (sweep > 0f) drawArc(bandColors[index], start, sweep * progress, false,
                    topLeft = androidx.compose.ui.geometry.Offset(inset, inset), size = arcSize,
                    style = Stroke(stroke, cap = StrokeCap.Butt))
                start += sweep
            }
        }
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text(total.toString(), color = CyberText, style = MaterialTheme.typography.displayMedium, fontWeight = FontWeight.Bold)
            Text("saved scans", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
            Text("LOCAL BANDS", color = CyberCyan, style = MaterialTheme.typography.labelSmall, modifier = Modifier.padding(top = 5.dp))
        }
    }
}

@Composable
private fun ActivityCard(summary: ScanInsightsSummary) {
    val maxCount = summary.activity.maxOfOrNull { it.count }?.coerceAtLeast(1) ?: 1
    val dateFormat = DateTimeFormatter.ofPattern("MMM d")
    AnalysisSectionCard("Activity · last 7 calendar days") {
        Row(Modifier.fillMaxWidth().padding(top = 10.dp), horizontalArrangement = Arrangement.spacedBy(7.dp), verticalAlignment = Alignment.Bottom) {
            summary.activity.forEach { day ->
                val target = day.count.toFloat() / maxCount
                val fraction by animateFloatAsState(target, tween(600), label = "activity-${day.date}")
                Column(Modifier.weight(1f), horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(day.count.toString(), color = CyberText, style = MaterialTheme.typography.labelMedium)
                    Box(Modifier.fillMaxWidth().height(90.dp).padding(horizontal = 3.dp, vertical = 5.dp)
                        .clip(RoundedCornerShape(8.dp)).background(CyberSurfaceRaised)
                        .clearAndSetSemantics { contentDescription = "${day.date}: ${day.count} saved scans" },
                        contentAlignment = Alignment.BottomCenter) {
                        Box(Modifier.fillMaxWidth().height((80 * fraction).dp).clip(RoundedCornerShape(8.dp)).background(CyberPrimary))
                    }
                    Text(day.date.format(dateFormat), color = CyberMuted, style = MaterialTheme.typography.labelSmall)
                }
            }
        }
        Text("Calendar days in ${summary.zoneId}. Future-dated records are omitted from this chart.", color = CyberMuted,
            style = MaterialTheme.typography.bodySmall, modifier = Modifier.padding(top = 8.dp))
    }
}

@Composable
private fun pulseColor(level: RiskLevel): Color = when (level) {
    RiskLevel.LOW -> CyberLow
    RiskLevel.MEDIUM -> CyberMedium
    RiskLevel.HIGH -> CyberHigh
}
