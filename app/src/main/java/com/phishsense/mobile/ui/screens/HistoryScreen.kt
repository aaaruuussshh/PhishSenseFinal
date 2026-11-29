package com.phishsense.mobile.ui.screens

import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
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
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.phishsense.mobile.data.local.ScanEntity
import com.phishsense.mobile.risk.model.RiskLevel
import com.phishsense.mobile.ui.components.AnalysisSectionCard
import com.phishsense.mobile.ui.components.CyberCard
import com.phishsense.mobile.ui.components.CyberTopBar
import com.phishsense.mobile.ui.components.RiskBadge
import com.phishsense.mobile.ui.components.RiskSymbol
import com.phishsense.mobile.ui.components.SectionHeading
import com.phishsense.mobile.ui.theme.CyberDivider
import com.phishsense.mobile.ui.theme.CyberHigh
import com.phishsense.mobile.ui.theme.CyberLow
import com.phishsense.mobile.ui.theme.CyberMedium
import com.phishsense.mobile.ui.theme.CyberMuted
import com.phishsense.mobile.ui.theme.CyberPrimary
import com.phishsense.mobile.ui.theme.CyberSurfaceRaised
import com.phishsense.mobile.ui.theme.CyberText
import java.text.DateFormat
import java.util.Date

@Composable
fun HistoryScreen(scans: List<ScanEntity>, onOpenScan: (String) -> Unit) {
    var search by rememberSaveable { mutableStateOf("") }
    var selectedFilter by rememberSaveable { mutableStateOf("All") }
    val visibleScans = scans.filter { scan ->
        val riskMatches = selectedFilter == "All" || scan.localRiskLevel.name.equals(selectedFilter, ignoreCase = true)
        val phrase = search.trim()
        val searchMatches = phrase.isBlank() || listOf(scan.hostname, scan.url, scan.localRiskLevel.name, scan.finalVerdict.orEmpty(), scan.localReasons.joinToString(" "))
            .any { it.contains(phrase, ignoreCase = true) }
        riskMatches && searchMatches
    }
    val filters = listOf("All", "High", "Medium", "Low")

    Column(Modifier.fillMaxSize()) {
        CyberTopBar(title = "Scan History")
        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(start = 18.dp, end = 18.dp, top = 0.dp, bottom = 24.dp),
            verticalArrangement = Arrangement.spacedBy(11.dp)
        ) {
            item {
                OutlinedTextField(
                    value = search,
                    onValueChange = { search = it },
                    modifier = Modifier.fillMaxWidth().height(58.dp),
                    singleLine = true,
                    shape = RoundedCornerShape(15.dp),
                    placeholder = { Text("Search URLs, domains, or results…", color = CyberMuted) },
                    leadingIcon = { Text("⌕", color = CyberPrimary, style = MaterialTheme.typography.titleLarge) },
                    colors = OutlinedTextFieldDefaults.colors(
                        focusedContainerColor = CyberSurfaceRaised,
                        unfocusedContainerColor = CyberSurfaceRaised,
                        focusedBorderColor = CyberPrimary,
                        unfocusedBorderColor = CyberDivider,
                        focusedTextColor = CyberText,
                        unfocusedTextColor = CyberText,
                        cursorColor = CyberPrimary
                    )
                )
            }
            item {
                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    filters.forEach { filter ->
                        val count = when (filter) {
                            "All" -> scans.size
                            else -> scans.count { it.localRiskLevel.name.equals(filter, ignoreCase = true) }
                        }
                        FilterChip(
                            selected = selectedFilter == filter,
                            onClick = { selectedFilter = filter },
                            label = { Text("$filter ($count)") },
                            shape = RoundedCornerShape(50),
                            colors = FilterChipDefaults.filterChipColors(
                                containerColor = CyberSurfaceRaised,
                                labelColor = CyberMuted,
                                selectedContainerColor = CyberPrimary.copy(alpha = 0.14f),
                                selectedLabelColor = CyberPrimary
                            )
                        )
                    }
                }
            }
            item {
                SectionHeading("Your Scans", "${visibleScans.size} results")
            }
            if (visibleScans.isEmpty()) {
                item {
                    AnalysisSectionCard(if (scans.isEmpty()) "No history yet" else "No matching scans") {
                        Text(
                            if (scans.isEmpty()) "Detected notification links will be saved here." else "Try another search or risk filter.",
                            color = CyberMuted,
                            style = MaterialTheme.typography.bodyMedium
                        )
                    }
                }
            } else {
                items(visibleScans, key = { it.scanId }) { scan -> HistoryScanCard(scan, Modifier.fillMaxWidth()) { onOpenScan(scan.scanId) } }
            }
        }
    }
}

@Composable
fun HistoryScanCard(scan: ScanEntity, modifier: Modifier = Modifier, onClick: () -> Unit) {
    val tint = localRiskColor(scan.localRiskLevel)
    CyberCard(modifier = modifier.clickable(onClick = onClick), accent = tint.copy(alpha = 0.45f)) {
        Row(Modifier.fillMaxWidth().padding(13.dp), horizontalArrangement = Arrangement.spacedBy(11.dp)) {
            RiskSymbol(tint, "${scan.localRiskLevel.name.lowercase()} local risk")
            Column(Modifier.weight(1f)) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text(scan.hostname.ifBlank { "Unknown domain" }, modifier = Modifier.weight(1f), color = CyberText, style = MaterialTheme.typography.titleMedium, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    Text(relativeTime(scan.timestamp), color = CyberMuted, style = MaterialTheme.typography.labelSmall, modifier = Modifier.padding(start = 6.dp))
                }
                Row(Modifier.fillMaxWidth().padding(top = 4.dp), horizontalArrangement = Arrangement.SpaceBetween) {
                    RiskBadge("${scan.localRiskLevel.name} RISK", tint)
                    if (scan.finalVerdict != null) Text("Deep: ${scan.finalVerdict}", color = CyberPrimary, style = MaterialTheme.typography.labelSmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
                }
                val reason = scan.localReasons.firstOrNull() ?: scan.finalVerdict ?: "No suspicious URL indicators found"
                Text(reason, modifier = Modifier.padding(top = 5.dp), color = CyberMuted, style = MaterialTheme.typography.bodySmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
            }
        }
    }
}

@Composable
private fun localRiskColor(level: RiskLevel) = when (level) {
    RiskLevel.LOW -> CyberLow
    RiskLevel.MEDIUM -> CyberMedium
    RiskLevel.HIGH -> CyberHigh
}

private fun relativeTime(timestamp: Long): String {
    val age = System.currentTimeMillis() - timestamp
    val minute = 60_000L
    return when {
        age < minute -> "Just now"
        age < 60 * minute -> "${age / minute}m ago"
        age < 24 * 60 * minute -> "${age / (60 * minute)}h ago"
        age < 48 * 60 * minute -> "Yesterday"
        else -> DateFormat.getDateInstance(DateFormat.MEDIUM).format(Date(timestamp))
    }
}
