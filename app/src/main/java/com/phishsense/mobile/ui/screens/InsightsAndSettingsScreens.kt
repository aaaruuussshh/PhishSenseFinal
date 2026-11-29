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
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.Button
import androidx.compose.material3.OutlinedTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.runtime.remember
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.setValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.phishsense.mobile.data.local.ScanEntity
import com.phishsense.mobile.network.BackendHealth
import com.phishsense.mobile.risk.model.RiskLevel
import com.phishsense.mobile.ui.components.AnalysisSectionCard
import com.phishsense.mobile.ui.components.CyberActionRow
import com.phishsense.mobile.ui.components.CyberCard
import com.phishsense.mobile.ui.components.CyberMetricCard
import com.phishsense.mobile.ui.components.CyberTopBar
import com.phishsense.mobile.ui.components.EvidenceRow
import com.phishsense.mobile.ui.components.RiskBadge
import com.phishsense.mobile.ui.components.SectionHeading
import com.phishsense.mobile.ui.theme.CyberCyan
import com.phishsense.mobile.ui.theme.CyberHigh
import com.phishsense.mobile.ui.theme.CyberMedium
import com.phishsense.mobile.ui.theme.CyberMuted
import com.phishsense.mobile.ui.theme.CyberPrimary
import com.phishsense.mobile.ui.theme.CyberText

@Composable
fun ThreatIntelligenceScreen(scans: List<ScanEntity>, onOpenScan: (String) -> Unit) {
    val highCount = scans.count { effectiveThreatLevel(it) == RiskLevel.HIGH }
    val mediumCount = scans.count { effectiveThreatLevel(it) == RiskLevel.MEDIUM }
    val domains = scans.map { it.hostname }.filter { it.isNotBlank() }.distinct()
    val brands = scans.mapNotNull { it.detectedBrand?.takeIf(String::isNotBlank) }.distinct()
    val threats = scans.filter { effectiveThreatLevel(it) != RiskLevel.LOW }

    Column(Modifier.fillMaxSize()) {
        CyberTopBar(title = "Threat Intelligence")
        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(start = 18.dp, end = 18.dp, top = 2.dp, bottom = 24.dp),
            verticalArrangement = Arrangement.spacedBy(13.dp)
        ) {
            item {
                Text("Insights from your scan history", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                Spacer(Modifier.height(3.dp))
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                    CyberMetricCard("High risk", highCount.toString(), Modifier.weight(1f), CyberHigh)
                    CyberMetricCard("Medium", mediumCount.toString(), Modifier.weight(1f), CyberMedium)
                }
                Spacer(Modifier.height(9.dp))
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                    CyberMetricCard("Domains seen", domains.size.toString(), Modifier.weight(1f), CyberCyan)
                    CyberMetricCard("Brands found", brands.size.toString(), Modifier.weight(1f), CyberPrimary)
                }
            }
            item {
                AnalysisSectionCard("Observed brands") {
                    if (brands.isEmpty()) Text("No backend brand identifications are recorded.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                    else brands.forEach { EvidenceRow("Detected brand", it) }
                }
            }
            item { SectionHeading("Recent suspicious scans", "${threats.size} recorded") }
            if (threats.isEmpty()) {
                item {
                    AnalysisSectionCard("No suspicious scans recorded") {
                        Text("Threat counts and domains on this screen come from saved local scans.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                    }
                }
            } else {
                items(threats, key = { it.scanId }) { scan -> HistoryScanCard(scan, Modifier.fillMaxWidth()) { onOpenScan(scan.scanId) } }
            }
        }
    }
}

private fun effectiveThreatLevel(scan: ScanEntity): RiskLevel = when (scan.finalVerdict?.uppercase()) {
    "DANGEROUS" -> RiskLevel.HIGH
    "SUSPICIOUS" -> RiskLevel.MEDIUM
    "LIKELY SAFE" -> RiskLevel.LOW
    else -> scan.localRiskLevel
}

@Composable
fun SettingsScreen(
    lightModeEnabled: Boolean,
    onLightModeChanged: (Boolean) -> Unit,
    liveProtectionEnabled: Boolean,
    notificationAccessEnabled: Boolean,
    notificationPostingEnabled: Boolean,
    backendHealth: BackendHealth?,
    checkingBackend: Boolean,
    backendAddress: String,
    backendAccessKey: String,
    backendAddressError: String?,
    onSaveBackendAddress: (String, String) -> Unit,
    onLiveProtectionChanged: (Boolean) -> Unit,
    onNotificationAccess: () -> Unit,
    onNotificationPosting: () -> Unit,
    onRefreshBackend: () -> Unit
) {
    var addressInput by rememberSaveable(backendAddress) { mutableStateOf(backendAddress) }
    var accessKeyInput by remember(backendAccessKey) { mutableStateOf(backendAccessKey) }
    LaunchedEffect(Unit) { onRefreshBackend() }
    Column(Modifier.fillMaxSize()) {
        CyberTopBar(title = "Settings")
        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(start = 18.dp, end = 18.dp, top = 2.dp, bottom = 24.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            item {
                AnalysisSectionCard("Appearance") {
                    Row(
                        Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Column(Modifier.weight(1f)) {
                            Text("Light mode", color = CyberText, style = MaterialTheme.typography.titleMedium)
                            Text(
                                if (lightModeEnabled) "Light theme active" else "Dark theme active",
                                color = CyberMuted, style = MaterialTheme.typography.bodySmall
                            )
                        }
                        Switch(
                            checked = lightModeEnabled,
                            onCheckedChange = onLightModeChanged,
                            modifier = Modifier.semantics { contentDescription = "Light mode" }
                        )
                    }
                }
            }
            item {
                Text("Protection", color = CyberPrimary, style = MaterialTheme.typography.labelLarge)
                CyberCard {
                    Row(Modifier.fillMaxWidth().padding(horizontal = 15.dp, vertical = 8.dp), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text("Live Protection", color = CyberText, style = MaterialTheme.typography.titleMedium)
                            Text(if (liveProtectionEnabled) "On · new notifications are monitored" else "Off · new notifications are ignored", color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                        }
                        Switch(checked = liveProtectionEnabled, onCheckedChange = onLiveProtectionChanged)
                    }
                    SettingsDivider()
                    SettingsValueRow("Notification Access", if (notificationAccessEnabled) "Enabled" else "Required", notificationAccessEnabled)
                    if (!notificationAccessEnabled) {
                        SettingsDivider()
                        CyberActionRow("Open system settings", "Grant notification listener access", glyph = "↗", embedded = true, onClick = onNotificationAccess)
                    }
                    SettingsDivider()
                    SettingsValueRow("Warning Notifications", if (notificationPostingEnabled) "Enabled" else "Disabled", notificationPostingEnabled)
                    if (!notificationPostingEnabled) {
                        SettingsDivider()
                        CyberActionRow("Enable warning notifications", "Allow PhishSense to post alerts", glyph = "↗", embedded = true, onClick = onNotificationPosting)
                    }
                }
            }
            item {
                Text("Connectivity", color = CyberPrimary, style = MaterialTheme.typography.labelLarge)
                CyberCard {
                    Column(Modifier.fillMaxWidth().padding(15.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                        Text("Connect without USB", color = CyberText, style = MaterialTheme.typography.titleMedium)
                        Text("Connect your phone and laptop to the same Wi-Fi, then enter the phone address shown by the Phase 3 launcher. Keep the laptop backend running.", color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                        OutlinedTextField(
                            value = addressInput,
                            onValueChange = { addressInput = it },
                            label = { Text("Backend address") },
                            modifier = Modifier.fillMaxWidth(),
                            singleLine = true,
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Uri),
                            isError = backendAddressError != null
                        )
                        backendAddressError?.let { Text(it, color = CyberHigh, style = MaterialTheme.typography.bodySmall) }
                        OutlinedTextField(value = accessKeyInput, onValueChange = { accessKeyInput = it },
                            label = { Text("Backend access key (optional)") }, singleLine = true,
                            visualTransformation = PasswordVisualTransformation(), modifier = Modifier.fillMaxWidth())
                        Text("Use the backend access key only if configured. Never enter a Gemini/provider key here.", color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                        Button(onClick = { onSaveBackendAddress(addressInput, accessKeyInput) }, enabled = !checkingBackend) { Text("Save and check connection") }
                        if (backendAddress.startsWith("http://")) Text("Local Wi-Fi connection: use a trusted private network. Hosted servers should use HTTPS.", color = CyberMedium, style = MaterialTheme.typography.bodySmall)
                    }
                    SettingsDivider()
                    Row(Modifier.fillMaxWidth().padding(horizontal = 15.dp, vertical = 13.dp), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text("Backend Connection", color = CyberText, style = MaterialTheme.typography.titleMedium)
                            Text(when {
                                checkingBackend -> "Checking backend health…"
                                backendHealth == null -> "Not checked yet"
                                backendHealth.available -> backendHealth.detail
                                else -> backendHealth.detail
                            }, color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                        }
                        RiskBadge(
                            when {
                                checkingBackend -> "CHECKING"
                                backendHealth?.available == true -> "CONNECTED"
                                else -> "UNAVAILABLE"
                            },
                            when {
                                checkingBackend -> CyberCyan
                                backendHealth?.available == true -> CyberPrimary
                                else -> CyberMedium
                            }
                        )
                    }
                    SettingsDivider()
                    CyberActionRow("Check connection", "One-shot GET /health check", glyph = "↻", embedded = true, onClick = onRefreshBackend)
                }
            }
            item {
                Text("Application", color = CyberPrimary, style = MaterialTheme.typography.labelLarge)
                CyberCard {
                    SettingsValueRow("App Information", "PhishSense · Phase 3 development", true)
                    SettingsDivider()
                    SettingsValueRow("Privacy & Data", "Scans stored locally on this device", true)
                }
            }
            item {
                AnalysisSectionCard("Analysis sources") {
                    Text("Local URL analysis runs on this device. Only suspicious URLs are sent to the configured backend for deep analysis.", color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}

@Composable
private fun SettingsValueRow(title: String, detail: String, active: Boolean) {
    Row(Modifier.fillMaxWidth().padding(horizontal = 15.dp, vertical = 13.dp), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(title, color = CyberText, style = MaterialTheme.typography.titleMedium)
            Text(detail, color = if (active) CyberMuted else CyberMedium, style = MaterialTheme.typography.bodySmall)
        }
        if (title == "Notification Access") Text(if (active) "✓" else "!", color = if (active) CyberPrimary else CyberMedium, style = MaterialTheme.typography.titleLarge)
    }
}

@Composable
private fun SettingsDivider() {
    androidx.compose.material3.HorizontalDivider(color = com.phishsense.mobile.ui.theme.CyberDivider)
}
