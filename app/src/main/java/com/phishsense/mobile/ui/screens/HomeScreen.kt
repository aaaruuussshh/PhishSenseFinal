package com.phishsense.mobile.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.phishsense.mobile.data.local.ScanEntity
import com.phishsense.mobile.risk.model.RiskLevel
import com.phishsense.mobile.ui.components.AnalysisSectionCard
import com.phishsense.mobile.ui.components.CyberActionRow
import com.phishsense.mobile.ui.components.CyberCard
import com.phishsense.mobile.ui.components.CyberMetricCard
import com.phishsense.mobile.ui.components.CyberTopBar
import com.phishsense.mobile.ui.components.ProtectionRadar
import com.phishsense.mobile.ui.components.SectionHeading
import com.phishsense.mobile.ui.theme.CyberHigh
import com.phishsense.mobile.ui.theme.CyberMedium
import com.phishsense.mobile.ui.theme.CyberMuted
import com.phishsense.mobile.ui.theme.CyberPrimary
import com.phishsense.mobile.ui.theme.CyberText

@Composable
fun HomeScreen(
    scans: List<ScanEntity>,
    liveProtectionEnabled: Boolean,
    notificationAccessEnabled: Boolean,
    onLiveProtectionChanged: (Boolean) -> Unit,
    onSettings: () -> Unit,
    onHistory: () -> Unit,
    onThreats: () -> Unit,
    onInspect: () -> Unit,
    onForensics: () -> Unit,
    onQrInspector: () -> Unit,
    onSafetyPulse: () -> Unit,
    onNotificationAccess: () -> Unit,
    onOpenScan: (String) -> Unit
) {
    val active = liveProtectionEnabled && notificationAccessEnabled
    val threats = scans.count { it.localRiskLevel != RiskLevel.LOW }
    val deepScans = scans.count { it.finalVerdict != null || it.deepScanStatus.name in setOf("UNAVAILABLE", "FAILED") }
    val latest = scans.firstOrNull()
    val status = when {
        !liveProtectionEnabled -> "PROTECTION PAUSED"
        !notificationAccessEnabled -> "SETUP REQUIRED"
        else -> "PROTECTION ACTIVE"
    }
    val statusDetail = when {
        !liveProtectionEnabled -> "Turn on Live Protection to monitor notifications"
        !notificationAccessEnabled -> "Enable notification access to monitor links"
        else -> "Monitoring notifications in real time"
    }

    Column(Modifier.fillMaxSize()) {
        CyberTopBar(title = "PhishSense", onSettings = onSettings)
        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(start = 18.dp, end = 18.dp, top = 4.dp, bottom = 22.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            item { ProtectionRadar(active, status, statusDetail) }
            item {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                    CyberMetricCard("Scans", scans.size.toString(), Modifier.weight(1f))
                    CyberMetricCard("Threats", threats.toString(), Modifier.weight(1f), CyberHigh)
                    CyberMetricCard("Deep scans", deepScans.toString(), Modifier.weight(1f), CyberMedium)
                }
            }
            item {
                CyberCard(accent = CyberPrimary.copy(alpha = 0.6f)) {
                    Row(Modifier.fillMaxWidth().padding(start = 16.dp, end = 10.dp, top = 8.dp, bottom = 8.dp), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                        Column(Modifier.weight(1f).padding(vertical = 6.dp)) {
                            Text("Live Protection", color = CyberText, style = MaterialTheme.typography.titleMedium)
                            Text(if (liveProtectionEnabled) "Listening for suspicious links" else "Monitoring is paused", color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                        }
                        Switch(
                            checked = liveProtectionEnabled,
                            onCheckedChange = onLiveProtectionChanged,
                            modifier = Modifier.semantics { contentDescription = "Live Protection" }
                        )
                    }
                }
            }
            if (!notificationAccessEnabled) {
                item {
                    CyberActionRow("Notification Access", "Required to detect links in notifications", glyph = "!", value = "Enable", onClick = onNotificationAccess)
                }
            }
            item { SectionHeading("Technical inspection", "Evidence") }
            item { CyberActionRow("Browser Forensics", "Inspect login forms, redirects and network destinations", glyph = "⌘", value = "Inspect", onClick = onForensics) }
            item { CyberActionRow("QR Link Inspector", "Read a QR link from a photo or camera", glyph = "▦", value = "Scan", onClick = onQrInspector) }
            item { SectionHeading("Explore & demonstrate", "Interactive") }
            item { CyberActionRow("Link X-Ray", "Paste or share a link to reveal its destination", glyph = "⌕", value = "Inspect", onClick = onInspect) }
            item { CyberActionRow("Safety Pulse", "Visual insights from your real saved scans", glyph = "▥", onClick = onSafetyPulse) }
            item { SectionHeading("Your protection") }
            item { CyberActionRow("Scan History", "Review saved link scans", glyph = "◷", onClick = onHistory) }
            item { CyberActionRow("Threat Intelligence", "Insights from your scan history", glyph = "⌁", onClick = onThreats) }
            item { CyberActionRow("Settings", "Protection and backend status", glyph = "⚙", onClick = onSettings) }
            item {
                SectionHeading("Recent Scan", if (latest == null) null else "Latest")
                Spacer(Modifier.height(2.dp))
                if (latest == null) {
                    AnalysisSectionCard("No scans yet") {
                        Text("Detected notification links will appear here after local analysis.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                    }
                } else {
                    HistoryScanCard(latest, Modifier.fillMaxWidth()) { onOpenScan(latest.scanId) }
                }
            }
        }
    }
}
