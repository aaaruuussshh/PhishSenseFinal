package com.phishsense.mobile.ui.screens

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.semantics.ProgressBarRangeInfo
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.password
import androidx.compose.ui.semantics.progressBarRangeInfo
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.OffsetMapping
import androidx.compose.ui.text.input.TransformedText
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import com.phishsense.mobile.inspection.LinkInspection
import com.phishsense.mobile.inspection.LinkInspectionResult
import com.phishsense.mobile.inspection.LinkInspector
import com.phishsense.mobile.risk.model.RiskLevel
import com.phishsense.mobile.ui.components.AnalysisSectionCard
import com.phishsense.mobile.ui.components.CyberCard
import com.phishsense.mobile.ui.components.CyberTopBar
import com.phishsense.mobile.ui.components.EvidenceRow
import com.phishsense.mobile.ui.components.MonoValue
import com.phishsense.mobile.ui.theme.CyberCyan
import com.phishsense.mobile.ui.theme.CyberDivider
import com.phishsense.mobile.ui.theme.CyberHigh
import com.phishsense.mobile.ui.theme.CyberLow
import com.phishsense.mobile.ui.theme.CyberMedium
import com.phishsense.mobile.ui.theme.CyberMuted
import com.phishsense.mobile.ui.theme.CyberPrimary
import com.phishsense.mobile.ui.theme.CyberText
import java.util.Locale
import kotlinx.coroutines.launch

private val credentialMask = VisualTransformation { text ->
    TransformedText(AnnotatedString(LinkInspector.redactCredentialsForDisplay(text.text)), OffsetMapping.Identity)
}

@Composable
fun LinkXRayScreen(initialText: String, saving: Boolean, error: String?,
    onInspect: suspend (String) -> LinkInspectionResult,
    onSaveScan: (String) -> Unit, onBack: () -> Unit, onForensics: (String) -> Unit = {}) {
    var input by rememberSaveable(initialText) { mutableStateOf(initialText) }
    var inspection by remember(initialText) { mutableStateOf<LinkInspection?>(null) }
    var inputError by rememberSaveable(initialText) { mutableStateOf<String?>(null) }
    var showDecoded by rememberSaveable(initialText) { mutableStateOf(false) }
    var inspecting by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    val clipboard = LocalClipboardManager.current
    val credentialsMasked = LinkInspector.redactCredentialsForDisplay(input) != input

    fun updateInput(value: String) {
        input = value
        inspection = null
        inputError = null
        showDecoded = false
    }

    Column(Modifier.fillMaxSize()) {
        CyberTopBar(title = "Link X-Ray", onBack = onBack)
        LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(18.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)) {
            item {
                AnalysisSectionCard("See where a link really points") {
                    Text("Inspect the hostname and URL structure without opening the website.",
                        color = CyberText, style = MaterialTheme.typography.bodyLarge)
                    Text("Offline inspection does not check DNS, redirects, page content, reputation or connection security.",
                        color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                }
            }
            item {
                AnalysisSectionCard("Inspect one link") {
                    OutlinedTextField(value = input, onValueChange = ::updateInput, enabled = !saving && !inspecting,
                        modifier = Modifier.fillMaxWidth().semantics { if (credentialsMasked) password() },
                        label = { Text("Paste a URL or shared text") }, minLines = 2, maxLines = 5,
                        visualTransformation = credentialMask,
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Uri),
                        isError = inputError != null || input.length > 8192)
                    Row(Modifier.fillMaxWidth().padding(top = 10.dp), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        OutlinedButton(enabled = !saving && !inspecting, modifier = Modifier.weight(1f),
                            onClick = { updateInput(clipboard.getText()?.text.orEmpty()) }) { Text("Paste") }
                        Button(enabled = !saving && !inspecting && input.isNotBlank() && input.length <= 8192,
                            modifier = Modifier.weight(1f), onClick = {
                                val current = input
                                updateInput(current)
                                inspecting = true
                                scope.launch {
                                    try {
                                        val result = onInspect(current)
                                        inspection = result.inspection
                                        inputError = result.error
                                    } finally {
                                        inspecting = false
                                    }
                                }
                            }) { Text(if (inspecting) "Inspecting…" else "Inspect link") }
                    }
                    if (input.length > 8192) Text("Keep the input within 8192 characters.", color = CyberHigh)
                    inputError?.let { Text(it, color = CyberHigh, style = MaterialTheme.typography.bodyMedium) }
                    if (credentialsMasked) Text("User information before @ is masked in the input.", color = CyberMedium,
                        style = MaterialTheme.typography.bodySmall)
                }
            }
            inspection?.let { link ->
                item {
                    CyberCard(accent = CyberCyan) {
                        Column(Modifier.fillMaxWidth().padding(17.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            Text("ACTUAL HOSTNAME", color = CyberCyan, style = MaterialTheme.typography.labelLarge)
                            Text(link.hostname, color = CyberText, fontFamily = FontFamily.Monospace,
                                style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                            Text("This is the parsed host, not a verified owner or a checked destination.",
                                color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                            link.unicodeHostname?.let { EvidenceRow("Unicode preview", it, CyberMedium) }
                        }
                    }
                }
                if (link.hadUserInfo) {
                    item {
                        CyberCard(accent = CyberHigh) {
                            Column(Modifier.padding(17.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
                                Text("The @ destination trap", color = CyberHigh, style = MaterialTheme.typography.titleMedium)
                                Text("Text before @ is user information. It is not the hostname. Its value is hidden here.", color = CyberText)
                                Text("Saving is disabled. Remove user information from the input and inspect it again before submitting anything.",
                                    color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                            }
                        }
                    }
                }
                item {
                    AnalysisSectionCard("Local link assessment") {
                        LocalScoreGauge(link.score, link.riskLevel)
                        Text("${link.engineVersion} · On-device URL check", color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                        if (link.reasons.isEmpty()) Text("No local flags found. Website safety has not been verified.", color = CyberMuted)
                        else link.reasons.forEach { reason -> Text("• $reason", color = CyberText,
                            modifier = Modifier.padding(vertical = 3.dp), style = MaterialTheme.typography.bodyMedium) }
                    }
                }
                item {
                    AnalysisSectionCard("URL anatomy") {
                        EvidenceRow("Requested scheme", link.scheme.uppercase(Locale.ROOT))
                        EvidenceRow("ASCII hostname", link.hostname)
                        EvidenceRow("Explicit port", link.port?.toString() ?: "Not specified")
                        EvidenceRow("Path", link.path.ifEmpty { "(empty path)" })
                        EvidenceRow("Query parameters", link.queryParameterCount.toString())
                        link.query?.let { MonoValue("?$it", Modifier.fillMaxWidth().padding(top = 5.dp)) }
                        link.fragment?.let { EvidenceRow("Fragment", "#$it") }
                        link.observations.filterNot { link.hadUserInfo && it.startsWith("Text before @") }.forEach {
                            Text(it, color = CyberMuted, modifier = Modifier.padding(top = 7.dp), style = MaterialTheme.typography.bodySmall)
                        }
                        if (link.decodedPathPreview != null || link.decodedQueryPreview != null) {
                            TextButton(onClick = { showDecoded = !showDecoded }) { Text(if (showDecoded) "Hide decoded preview" else "Reveal percent-encoded text") }
                            if (showDecoded) {
                                Text("Preview only: the original URL is preserved. Decoding can make delimiters look different; it does not change the actual hostname above.",
                                    color = CyberMedium, style = MaterialTheme.typography.bodySmall)
                                link.decodedPathPreview?.let { EvidenceRow("Decoded path preview", it) }
                                link.decodedQueryPreview?.let { EvidenceRow("Decoded query preview", it) }
                            }
                        }
                    }
                }
                item {
                    AnalysisSectionCard("Inspect page behavior") {
                        Text("Continue to Browser Forensics to inspect forms, redirects and requested hosts. The next screen lets you choose when to load the page on the backend.",
                            color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                        OutlinedButton(enabled = !saving && link.canSave, modifier = Modifier.fillMaxWidth(),
                            onClick = { onForensics(link.normalizedUrl) }) { Text("Prepare browser inspection") }
                    }
                }
                item {
                    AnalysisSectionCard("Save this assessment") {
                        Text("Saving adds a real scan to this device's history. LOW stays local; MEDIUM/HIGH queues the existing backend deep-analysis flow.",
                            color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                        if (!link.canSave) Text("Remove user information before saving; no credentials will be sent.",
                            color = CyberMedium, style = MaterialTheme.typography.bodySmall)
                        error?.let { Text(it, color = CyberHigh, style = MaterialTheme.typography.bodyMedium) }
                        Button(enabled = !saving && link.canSave, modifier = Modifier.fillMaxWidth().padding(top = 10.dp),
                            onClick = { onSaveScan(link.normalizedUrl) }) {
                            Text(if (saving) "Saving scan…" else "Save scan & review")
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun LocalScoreGauge(score: Float, level: RiskLevel) {
    val trackColor = CyberDivider
    val bounded = score.coerceIn(0f, 1f)
    val animated by animateFloatAsState(bounded, animationSpec = tween(800), label = "local-rule-gauge")
    val color: Color = when (level) { RiskLevel.LOW -> CyberLow; RiskLevel.MEDIUM -> CyberMedium; RiskLevel.HIGH -> CyberHigh }
    Box(Modifier.fillMaxWidth().padding(vertical = 8.dp), contentAlignment = Alignment.Center) {
        Box(Modifier.size(195.dp).semantics(mergeDescendants = true) {
            contentDescription = "Local screening score ${(bounded * 100).toInt()} out of 100, ${level.name} risk."
            progressBarRangeInfo = ProgressBarRangeInfo(bounded, 0f..1f)
        }, contentAlignment = Alignment.Center) {
            Canvas(Modifier.fillMaxSize()) {
                val inset = 12.dp.toPx()
                val arcSize = Size(size.width - inset * 2, size.height - inset * 2)
                val stroke = Stroke(12.dp.toPx(), cap = StrokeCap.Round)
                drawArc(trackColor, 135f, 270f, false, Offset(inset, inset), arcSize, style = stroke)
                if (animated > 0f) drawArc(color, 135f, 270f * animated, false, Offset(inset, inset), arcSize, style = stroke)
            }
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Text("${(bounded * 100).toInt()}", color = color, style = MaterialTheme.typography.displaySmall, fontWeight = FontWeight.Bold)
                Text("${level.name} · screening score", color = CyberText, style = MaterialTheme.typography.labelLarge)
                Text("not a probability", color = CyberMuted, style = MaterialTheme.typography.labelSmall)
            }
        }
    }
}
