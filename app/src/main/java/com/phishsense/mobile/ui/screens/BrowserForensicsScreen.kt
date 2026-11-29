package com.phishsense.mobile.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import com.phishsense.mobile.network.BrowserForensicsResult
import com.phishsense.mobile.network.dto.BrowserForensicsFindingDto
import com.phishsense.mobile.network.dto.BrowserForensicsFormDto
import com.phishsense.mobile.ui.components.AnalysisSectionCard
import com.phishsense.mobile.ui.components.CyberCard
import com.phishsense.mobile.ui.components.CyberTopBar
import com.phishsense.mobile.ui.components.EvidenceRow
import com.phishsense.mobile.ui.components.RiskBadge
import com.phishsense.mobile.ui.components.SectionHeading
import com.phishsense.mobile.ui.theme.CyberCyan
import com.phishsense.mobile.ui.theme.CyberDivider
import com.phishsense.mobile.ui.theme.CyberHigh
import com.phishsense.mobile.ui.theme.CyberMedium
import com.phishsense.mobile.ui.theme.CyberMuted
import com.phishsense.mobile.ui.theme.CyberText

@Composable
fun BrowserForensicsScreen(
    url: String,
    result: BrowserForensicsResult?,
    running: Boolean,
    onUrlChanged: (String) -> Unit,
    onInspect: () -> Unit,
    onBack: () -> Unit
) {
    Column(Modifier.fillMaxSize()) {
        CyberTopBar(title = "Browser Forensics", onBack = onBack)
        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(18.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            item {
                CyberCard(accent = CyberCyan) {
                    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("Follow where a page sends data", color = CyberCyan,
                            style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                        Text("The backend browser observes form destinations, page navigation and requested network hosts. This is supporting evidence for your assessment.",
                            color = CyberText, style = MaterialTheme.typography.bodyMedium)
                        Text("Passive observation: no form filling or submission. Cross-origin destinations can be legitimate single sign-on (SSO) or payment services.",
                            color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
            item {
                AnalysisSectionCard("Inspect one URL") {
                    OutlinedTextField(
                        value = url, onValueChange = onUrlChanged, enabled = !running,
                        label = { Text("URL to inspect") },
                        modifier = Modifier.fillMaxWidth(),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Uri),
                        minLines = 2, maxLines = 4, isError = url.length > 8192
                    )
                    Text("Running this check sends the URL to your configured backend and loads the page in its isolated browser worker. The page stays outside the phone browser.",
                        modifier = Modifier.padding(top = 8.dp), color = CyberMuted,
                        style = MaterialTheme.typography.bodySmall)
                    Button(
                        onClick = onInspect,
                        enabled = !running && url.isNotBlank() && url.length <= 8192,
                        modifier = Modifier.fillMaxWidth().padding(top = 12.dp)
                    ) { Text(if (running) "Inspecting page…" else "Run forensic inspection") }
                    if (running) {
                        Row(Modifier.padding(top = 12.dp), verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                            CircularProgressIndicator()
                            Text("Waiting for actual browser observations…", color = CyberMuted,
                                style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }
            }
            result?.error?.let { error ->
                item {
                    AnalysisSectionCard("Inspection unavailable") {
                        Text(error, color = CyberMedium)
                        Text("No completed browser observation is available for this request.",
                            color = CyberMuted, style = MaterialTheme.typography.bodySmall,
                            modifier = Modifier.padding(top = 8.dp))
                    }
                }
            }
            // Hide the previous response while a fresh inspection runs.
            result?.response?.takeUnless { running }?.let { response ->
                val forms = response.forms.orEmpty().filterNotNull()
                val findings = response.findings.orEmpty().filterNotNull()
                val navigations = response.navigations.orEmpty().filterNotNull()
                val hosts = response.networkHosts.orEmpty().filterNotNull()
                item {
                    AnalysisSectionCard("Observation record") {
                        RiskBadge(if (response.status == "PARTIAL") "PARTIAL OBSERVATION" else "OBSERVATION COMPLETE",
                            if (response.status == "PARTIAL") CyberMedium else CyberCyan)
                        if (response.status == "PARTIAL") {
                            Text("Some page evidence could not be collected. Read the limitations below before interpreting these results.",
                                color = CyberMedium, style = MaterialTheme.typography.bodyMedium,
                                modifier = Modifier.padding(top = 10.dp))
                        }
                        ForensicsLabel("Requested URL")
                        ObservationValue(response.requestedUrl.orEmpty())
                        ForensicsLabel("Final observed URL")
                        ObservationValue(response.finalUrl?.takeIf { it.isNotBlank() } ?: "Not established")
                        if (!response.pageTitle.isNullOrBlank()) {
                            ForensicsLabel("Page title")
                            Text(response.pageTitle, color = CyberText, style = MaterialTheme.typography.bodyMedium)
                        }
                    }
                }
                item { SectionHeading("Browser findings", findings.size.toString()) }
                if (findings.isEmpty()) item {
                    AnalysisSectionCard("No configured finding produced") {
                        Text("The collected observations did not produce a configured browser finding. This does not establish that the page is safe.",
                            color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                    }
                }
                itemsIndexed(findings) { _, finding -> ForensicsFindingCard(finding) }
                item { SectionHeading("Form destinations", forms.size.toString()) }
                if (forms.isEmpty()) item {
                    AnalysisSectionCard("No form destination observed") {
                        Text("No form or sensitive control was recorded in the captured page. Dynamic, hidden or later interactions may be outside this observation.",
                            color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                    }
                }
                itemsIndexed(forms) { index, form -> ForensicsFormCard(index + 1, form) }
                item {
                    AnalysisSectionCard("Navigation trace · ${navigations.size}") {
                        if (navigations.isEmpty()) Text("No navigation event was recorded.", color = CyberMuted)
                        navigations.forEachIndexed { index, navigation ->
                            if (index > 0) HorizontalDivider(Modifier.padding(vertical = 10.dp), color = CyberDivider)
                            Text("${index + 1}. ${navigation.kind.orEmpty().replace('_', ' ')}${navigation.status?.let { " · HTTP $it" }.orEmpty()}",
                                color = CyberCyan, style = MaterialTheme.typography.labelLarge)
                            ObservationValue(navigation.url.orEmpty())
                        }
                    }
                }
                item {
                    AnalysisSectionCard("Requested network hosts · ${hosts.size}") {
                        Text("Counts describe observed browser requests; a request alone does not establish data transfer or malicious intent.",
                            color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                        if (hosts.isEmpty()) Text("No network host was recorded.", color = CyberMuted,
                            modifier = Modifier.padding(top = 10.dp))
                        hosts.forEach { host ->
                            Row(Modifier.fillMaxWidth().padding(top = 12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                                Text(host.host.orEmpty(), modifier = Modifier.weight(1f), color = CyberText,
                                    fontFamily = FontFamily.Monospace, style = MaterialTheme.typography.bodySmall)
                                Text("${host.count} requests", color = CyberCyan, style = MaterialTheme.typography.labelMedium)
                            }
                        }
                    }
                }
                item {
                    AnalysisSectionCard("Scope and limitations") {
                        response.limitations.orEmpty().filterNotNull().forEach { limitation ->
                            Text("• $limitation", color = if (response.status == "PARTIAL") CyberMedium else CyberMuted,
                                style = MaterialTheme.typography.bodyMedium, modifier = Modifier.padding(bottom = 8.dp))
                        }
                        Text("Findings describe the observed page and its destinations. Combine them with URL heuristics and deep analysis before making a decision.",
                            color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
    }
}

@Composable
private fun ForensicsFindingCard(finding: BrowserForensicsFindingDto) {
    val color: Color = when (finding.severity) {
        "HIGH" -> CyberHigh
        "MEDIUM" -> CyberMedium
        else -> CyberCyan
    }
    CyberCard(accent = color.copy(alpha = 0.6f)) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
            RiskBadge("${finding.severity} · EVIDENCE", color)
            Text(finding.summary.orEmpty(), color = CyberText,
                style = MaterialTheme.typography.titleMedium)
            Text(finding.code.orEmpty(), color = CyberMuted, fontFamily = FontFamily.Monospace,
                style = MaterialTheme.typography.labelSmall)
            ObservationValue(finding.evidence.orEmpty())
        }
    }
}

@Composable
private fun ForensicsFormCard(number: Int, form: BrowserForensicsFormDto) {
    AnalysisSectionCard("Form / control group $number") {
        EvidenceRow("Method", form.method.orEmpty())
        ForensicsLabel("Action destination")
        ObservationValue(form.actionUrl ?: "Unresolved JavaScript or undeclared form destination")
        EvidenceRow("Action host", form.actionHost ?: "Not established")
        EvidenceRow("Cross-origin action", when {
            form.actionUrl == null -> "Not established"
            form.crossOrigin == true -> "Yes · review context"
            else -> "No"
        }, if (form.crossOrigin == true) CyberMedium else CyberText)
        EvidenceRow("Insecure HTTP action", when {
            form.actionUrl == null -> "Not established"
            form.insecureTransport == true -> "Yes"
            else -> "No"
        }, if (form.insecureTransport == true) CyberHigh else CyberText)
        ForensicsLabel("Sensitive field categories")
        Text(form.sensitiveFields.orEmpty().filterNotNull().joinToString(", ").ifBlank { "No listed category observed" },
            color = CyberText, style = MaterialTheme.typography.bodyMedium)
        Text("Categories only; field values are not collected or displayed.", color = CyberMuted,
            style = MaterialTheme.typography.bodySmall, modifier = Modifier.padding(top = 8.dp))
    }
}

@Composable
private fun ForensicsLabel(text: String) {
    Text(text, color = CyberMuted, style = MaterialTheme.typography.labelMedium,
        modifier = Modifier.padding(top = 12.dp, bottom = 4.dp))
}

@Composable
private fun ObservationValue(text: String) {
    Text(text, color = CyberText, fontFamily = FontFamily.Monospace,
        style = MaterialTheme.typography.bodySmall, modifier = Modifier.fillMaxWidth())
}
