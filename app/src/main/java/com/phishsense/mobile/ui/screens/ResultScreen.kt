package com.phishsense.mobile.ui.screens

import com.phishsense.mobile.network.PAGE_OBSERVATION_PREFIX

import androidx.compose.foundation.background
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ScrollableTabRow
import androidx.compose.material3.Tab
import androidx.compose.material3.Text
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.produceState
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.graphics.asImageBitmap
import com.phishsense.mobile.evidence.ScreenshotStore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.phishsense.mobile.data.local.ScanEntity
import com.phishsense.mobile.model.DeepScanStatus
import com.phishsense.mobile.risk.model.RiskLevel
import com.phishsense.mobile.ui.components.AnalysisSectionCard
import com.phishsense.mobile.ui.components.CyberCard
import com.phishsense.mobile.ui.components.CyberTopBar
import com.phishsense.mobile.ui.components.EvidenceRow
import com.phishsense.mobile.ui.components.MonoValue
import com.phishsense.mobile.ui.components.RiskBadge
import com.phishsense.mobile.ui.components.RiskSymbol
import com.phishsense.mobile.ui.components.SectionHeading
import com.phishsense.mobile.ui.components.riskColorForName
import com.phishsense.mobile.ui.theme.CyberBackground
import com.phishsense.mobile.ui.theme.CyberCyan
import com.phishsense.mobile.ui.theme.CyberHigh
import com.phishsense.mobile.ui.theme.CyberLow
import com.phishsense.mobile.ui.theme.CyberMedium
import com.phishsense.mobile.ui.theme.CyberMuted
import com.phishsense.mobile.ui.theme.CyberPrimary
import com.phishsense.mobile.ui.theme.CyberSurface
import com.phishsense.mobile.ui.theme.CyberSurfaceRaised
import com.phishsense.mobile.ui.theme.CyberText
import java.text.DateFormat
import java.util.Date
import java.util.Locale

private enum class ResultTab(val title: String) { OVERVIEW("Overview"), EVIDENCE("Evidence"), SCREENSHOT("Screenshot"), AI("AI Analysis") }

@Composable
fun ResultScreen(scan: ScanEntity?, onBack: () -> Unit, capturingScreenshot: Boolean=false,
    screenshotRevision: Int=0, screenshotError: String?=null, onCaptureScreenshot: (() -> Unit)?=null,
    requestingDeepScan: Boolean = false, manualReviewError: String? = null, onCheckAnyway: (() -> Unit)? = null
) {
    var selectedTabIndex by rememberSaveable(scan?.scanId) { mutableIntStateOf(0) }
    Column(Modifier.fillMaxSize()) {
        CyberTopBar(title = "Scan Result", onBack = onBack)
        if (scan == null) {
            Column(Modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.Center) {
                AnalysisSectionCard("Scan not found") { Text("This scan is no longer available in local history.", color = CyberMuted) }
            }
        } else {
            val tabs = ResultTab.entries
            ScrollableTabRow(
                selectedTabIndex = selectedTabIndex,
                edgePadding = 12.dp,
                containerColor = CyberBackground,
                contentColor = CyberPrimary,
                divider = {}
            ) {
                tabs.forEachIndexed { index, tab ->
                    Tab(selected = index == selectedTabIndex, onClick = { selectedTabIndex = index }, text = {
                        Text(tab.title, maxLines = 1, style = MaterialTheme.typography.labelLarge, color = if (index == selectedTabIndex) CyberPrimary else CyberMuted)
                    })
                }
            }
            when (tabs[selectedTabIndex]) {
                ResultTab.OVERVIEW -> OverviewTab(scan, requestingDeepScan, manualReviewError, onCheckAnyway)
                ResultTab.EVIDENCE -> EvidenceTab(scan)
                ResultTab.SCREENSHOT -> ScreenshotTab(scan,capturingScreenshot,screenshotRevision,screenshotError,onCaptureScreenshot)
                ResultTab.AI -> AiAnalysisTab(scan)
            }
        }
    }
}

@Composable
private fun OverviewTab(
    scan: ScanEntity,
    requestingDeepScan: Boolean,
    manualReviewError: String?,
    onCheckAnyway: (() -> Unit)?
) {
    ResultScroll {
        ResultBanner(scan)
        SectionHeading("Analysis Summary")
        AnalysisSectionCard("Local analysis") {
            EvidenceRow("URL risk", "${scan.localRiskLevel.name} · ${localScore(scan.localUrlScore)}", localColor(scan.localRiskLevel))
            EvidenceRow("Model", scan.localModelVersion)
            if (scan.localReasons.isEmpty()) Text("No suspicious URL indicators found. Website safety has not been verified.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
            else scan.localReasons.take(4).forEach { EvidenceBullet(it, localColor(scan.localRiskLevel)) }
        }
        MessageContextCard(scan.messageContextReasons)
        AnalysisSectionCard("Deep analysis") {
            when (scan.deepScanStatus) {
                DeepScanStatus.PENDING -> Text("Deep analysis is queued. Waiting for background processing and network access.", color = CyberCyan, style = MaterialTheme.typography.bodyMedium)
                DeepScanStatus.RUNNING -> Text("Requesting deeper backend analysis.", color = CyberCyan, style = MaterialTheme.typography.bodyMedium)
                DeepScanStatus.UNAVAILABLE -> Text("The backend could not complete analysis. Local ${scan.localRiskLevel.name.lowercase()} risk remains visible above.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                DeepScanStatus.FAILED -> Text("The backend returned an error. The local result remains ${scan.localRiskLevel.name.lowercase()} risk.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                DeepScanStatus.COMPLETE -> if (scan.finalVerdict == null) {
                    Text("Deep analysis was not requested for this link.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                    if (scan.localRiskLevel == RiskLevel.LOW && onCheckAnyway != null) {
                        Text("Check anyway sends this URL to the configured backend for deeper analysis.", color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                        Button(onClick = onCheckAnyway, enabled = !requestingDeepScan) {
                            Text(if (requestingDeepScan) "Requesting check…" else "Check anyway")
                        }
                    }
                } else {
                    EvidenceRow("Backend verdict", scan.finalVerdict, riskColorForName(scan.finalVerdict))
                    scan.finalRisk?.let { EvidenceRow("Backend risk score", backendScore(it)) }
                    scan.detectedBrand?.let { EvidenceRow("Brand identified", it) }
                    scan.brandDomainMismatch?.let { EvidenceRow("Brand/domain mismatch", if (it) "Yes" else "No", if (it) CyberHigh else CyberLow) }
                    if (scan.deepEvidence.isEmpty()) Text("No additional backend evidence was returned.", color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                }
            }
            if (manualReviewError != null) {
                Text(manualReviewError, color = CyberMedium, style = MaterialTheme.typography.bodySmall)
            }
            if (scan.deepScanStatus != DeepScanStatus.COMPLETE && scan.deepEvidence.isNotEmpty()) scan.deepEvidence.take(3).forEach { EvidenceBullet(it, CyberMuted) }
        }
        UrlPanel(scan)
    }
}

@Composable
private fun ResultBanner(scan: ScanEntity) {
    val unavailable = scan.deepScanStatus == DeepScanStatus.UNAVAILABLE || scan.deepScanStatus == DeepScanStatus.FAILED
    val analyzing = scan.deepScanStatus == DeepScanStatus.PENDING || scan.deepScanStatus == DeepScanStatus.RUNNING
    val backendRisk = scan.finalVerdict?.let(::verdictRisk)
    val color = when {
        unavailable -> CyberMedium
        analyzing -> CyberCyan
        backendRisk != null -> riskColorForName(backendRisk)
        else -> localColor(scan.localRiskLevel)
    }
    val title = when {
        unavailable -> if (scan.deepScanStatus == DeepScanStatus.FAILED) "DEEP ANALYSIS FAILED" else "DEEP ANALYSIS UNAVAILABLE"
        scan.deepScanStatus == DeepScanStatus.PENDING -> "DEEP ANALYSIS QUEUED"
        analyzing -> "ANALYZING LINK"
        backendRisk != null -> "${backendRisk} RISK"
        else -> "${scan.localRiskLevel.name} RISK"
    }
    val summary = when {
        unavailable -> "Local ${scan.localRiskLevel.name.lowercase()} risk assessment is preserved. Deep analysis could not be completed."
        scan.deepScanStatus == DeepScanStatus.PENDING -> "Local result: ${scan.localRiskLevel.name.lowercase()} risk. Waiting for background processing and a backend connection."
        analyzing -> "Local result: ${scan.localRiskLevel.name.lowercase()} risk. Requesting deeper backend analysis."
        scan.finalVerdict.equals("DANGEROUS", true) -> "The backend identified dangerous indicators for this link."
        scan.finalVerdict.equals("SUSPICIOUS", true) -> "The backend found suspicious indicators for this link."
        scan.finalVerdict.equals("LIKELY SAFE", true) -> "The backend did not identify clear phishing indicators."
        scan.localRiskLevel == RiskLevel.HIGH -> "This link is likely a phishing attempt based on local URL analysis."
        scan.localRiskLevel == RiskLevel.MEDIUM -> "This link looks suspicious based on local URL analysis."
        else -> "This link appears to be low risk based on local URL analysis."
    }
    CyberCard(accent = color) {
        Column(
            Modifier.fillMaxWidth().clip(RoundedCornerShape(18.dp)).background(color.copy(alpha = 0.10f)).padding(17.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            RiskSymbol(color, title)
            Text(title, modifier = Modifier.padding(top = 8.dp), color = color, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.ExtraBold)
            Text(summary, modifier = Modifier.padding(top = 4.dp), color = CyberText, style = MaterialTheme.typography.bodyMedium)
            Row(Modifier.fillMaxWidth().padding(top = 12.dp).clip(RoundedCornerShape(12.dp)).background(CyberSurfaceRaised).padding(10.dp), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                MonoValue(scan.url, Modifier.weight(1f))
                RiskBadge("LOCAL ${scan.localRiskLevel.name}", localColor(scan.localRiskLevel), Modifier.padding(start = 7.dp))
            }
        }
    }
}

@Composable
private fun EvidenceTab(scan: ScanEntity) {
    val (pageObservations, backendEvidence) = scan.deepEvidence.partition { it.startsWith(PAGE_OBSERVATION_PREFIX) }
    ResultScroll {
        UrlPanel(scan)
        AnalysisSectionCard("URL structure analysis") {
            EvidenceRow("Local classification", scan.localRiskLevel.name, localColor(scan.localRiskLevel))
            EvidenceRow("Local URL score", localScore(scan.localUrlScore))
            EvidenceRow("Model version", scan.localModelVersion)
            if (scan.localReasons.isEmpty()) Text("No suspicious URL indicators found by the local engine.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
            else scan.localReasons.forEach { EvidenceBullet(it, localColor(scan.localRiskLevel)) }
        }
        MessageContextCard(scan.messageContextReasons)
        AnalysisSectionCard("Backend evidence") {
            if (scan.finalVerdict != null) {
                EvidenceRow("Verdict", scan.finalVerdict, riskColorForName(scan.finalVerdict))
                scan.finalRisk?.let { EvidenceRow("Risk score", backendScore(it)) }
                scan.detectedBrand?.let { EvidenceRow("Brand identified", it) }
                scan.brandDomainMismatch?.let { EvidenceRow("Brand/domain mismatch", if (it) "Yes" else "No") }
            }
            when (scan.deepScanStatus) {
                DeepScanStatus.PENDING -> Text("Deep analysis is queued; a backend result has not arrived.", color = CyberCyan, style = MaterialTheme.typography.bodyMedium)
                DeepScanStatus.RUNNING -> Text("Requesting backend analysis.", color = CyberCyan, style = MaterialTheme.typography.bodyMedium)
                DeepScanStatus.UNAVAILABLE -> Text("Backend is unavailable. No backend verdict is being presented as safe.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                DeepScanStatus.FAILED -> Text("Backend analysis failed. The local result remains available.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                DeepScanStatus.COMPLETE -> if (scan.finalVerdict == null) Text("No deep backend analysis was saved for this scan.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
            }
            backendEvidence.forEach { EvidenceBullet(it, CyberCyan) }
        }
        if (pageObservations.isNotEmpty()) {
            AnalysisSectionCard("Page observations") {
                pageObservations.forEach { EvidenceBullet(it.removePrefix(PAGE_OBSERVATION_PREFIX), CyberCyan) }
            }
        }
        AnalysisSectionCard("Scan details") {
            EvidenceRow("Captured at", DateFormat.getDateTimeInstance(DateFormat.MEDIUM, DateFormat.SHORT).format(Date(scan.timestamp)))
            scan.sourcePackage?.let { EvidenceRow("Source app", it) }
            scan.sender?.let { EvidenceRow("Sender", it) }
            EvidenceRow("Deep status", deepStatusLabel(scan))
        }
    }
}

@Composable
private fun MessageContextCard(reasons: List<String>) {
    if (reasons.isEmpty()) return
    AnalysisSectionCard("Message context") {
        Text("Notification cues that triggered deeper review.", color = CyberMuted, style = MaterialTheme.typography.bodySmall)
        reasons.forEach { EvidenceBullet(it, CyberMedium) }
    }
}

@Composable
private fun ScreenshotTab(scan: ScanEntity, capturing: Boolean, revision: Int, error: String?, onCapture: (() -> Unit)?) {
    val context=LocalContext.current
    val bitmap by produceState<android.graphics.Bitmap?>(null,scan.scanId,scan.deepScanStatus,revision) {
        value=withContext(Dispatchers.IO) { ScreenshotStore.load(context,scan.scanId) }
    }
    ResultScroll {
        AnalysisSectionCard("Backend browser capture") {
            Text("A static image captured by the backend browser. No website runs on your phone. The image may show a redirected page; it does not establish that the site is safe.", color=CyberMuted)
            Text("Requested URL",color=CyberCyan,modifier=Modifier.padding(top=8.dp))
            MonoValue(scan.url,Modifier.fillMaxWidth())
            if(bitmap==null && !capturing) Text("No saved image is available for this scan. Capture the page below, or retry if a previous browser load failed.",color=CyberMuted,modifier=Modifier.padding(top=8.dp))
            if(capturing) { CircularProgressIndicator(Modifier.padding(top=12.dp)); Text("Capturing on the backend…",color=CyberCyan) }
            error?.let { Text(it,color=CyberHigh,modifier=Modifier.padding(top=8.dp)) }
            onCapture?.let { Button(onClick=it,enabled=!capturing,modifier=Modifier.padding(top=10.dp)) { Text(if(bitmap==null) "Capture page screenshot" else "Refresh page screenshot") } }
        }
        bitmap?.let { image ->
            Image(bitmap=image.asImageBitmap(),contentDescription="Static backend page capture for the saved scan",
                modifier=Modifier.fillMaxWidth().aspectRatio(image.width.toFloat()/image.height))
            Text("Saved privately on this device. Links and forms in this image are not interactive.",color=CyberMuted,style=MaterialTheme.typography.bodySmall)
        }
    }
}

@Composable
private fun AiAnalysisTab(scan: ScanEntity) {
    val hasBackendData = scan.finalVerdict != null || scan.deepEvidence.isNotEmpty()
    val analysisEvidence = scan.deepEvidence.filterNot { it.startsWith(PAGE_OBSERVATION_PREFIX) }
    ResultScroll {
        AnalysisSectionCard("Backend analysis") {
            RiskBadge(if (hasBackendData) "BACKEND RESULT" else deepStatusLabel(scan), riskColorForName(scan.finalVerdict ?: scan.deepScanStatus.name))
            Spacer(Modifier.height(12.dp))
            when {
                scan.deepScanStatus == DeepScanStatus.UNAVAILABLE -> Text("Deep analysis could not be completed. The server or its AI provider may be unavailable. Your local ${scan.localRiskLevel.name.lowercase()} assessment is preserved; see the saved details below.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                scan.deepScanStatus == DeepScanStatus.FAILED -> Text("The backend analysis failed. No safe verdict was inferred from this failure.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
                scan.deepScanStatus == DeepScanStatus.PENDING -> Text("Deep analysis is queued. Waiting for background processing and network access.", color = CyberCyan, style = MaterialTheme.typography.bodyMedium)
                scan.deepScanStatus == DeepScanStatus.RUNNING -> Text("Requesting backend analysis.", color = CyberCyan, style = MaterialTheme.typography.bodyMedium)
                scan.finalVerdict != null -> {
                    Text("${scan.finalVerdict} · ${scan.finalRisk?.let(::backendScore) ?: "score not provided"}", color = riskColorForName(scan.finalVerdict), style = MaterialTheme.typography.titleMedium)
                    scan.detectedBrand?.let { Text("Brand identified: $it", modifier = Modifier.padding(top = 8.dp), color = CyberText, style = MaterialTheme.typography.bodyMedium) }
                }
                else -> Text("No backend analysis was requested for this low-risk link.", color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
            }
        }
        if (analysisEvidence.isNotEmpty()) {
            AnalysisSectionCard("Key findings") { analysisEvidence.forEach { EvidenceBullet(it, CyberCyan) } }
        }
        AnalysisSectionCard("Analysis guidance") {
            val guidance = when {
                hasBackendData -> "Backend findings are supporting evidence. Continue to use local URL checks and your judgment."
                scan.deepScanStatus == DeepScanStatus.COMPLETE -> "This low-risk link was assessed on-device; backend analysis was not requested."
                scan.deepScanStatus == DeepScanStatus.UNAVAILABLE || scan.deepScanStatus == DeepScanStatus.FAILED -> "No backend findings are available. A failed connection does not mean the link is safe."
                scan.deepScanStatus == DeepScanStatus.PENDING -> "The request is queued. The local assessment remains visible while it waits."
                else -> "Requesting backend analysis. The local assessment remains visible in the Overview and Evidence tabs."
            }
            Text(guidance, color = CyberMuted, style = MaterialTheme.typography.bodySmall)
        }
    }
}

private fun deepStatusLabel(scan: ScanEntity): String = when {
    scan.deepScanStatus == DeepScanStatus.COMPLETE && scan.finalVerdict == null && scan.deepEvidence.isEmpty() -> "NOT REQUESTED"
    else -> scan.deepScanStatus.name.replace('_', ' ')
}

@Composable
private fun UrlPanel(scan: ScanEntity) {
    AnalysisSectionCard("Link details") {
        Text(scan.hostname, color = CyberText, style = MaterialTheme.typography.titleMedium, maxLines = 1, overflow = TextOverflow.Ellipsis)
        MonoValue(scan.url, Modifier.fillMaxWidth().padding(top = 6.dp), CyberCyan)
    }
}

@Composable
private fun EvidenceBullet(text: String, tint: androidx.compose.ui.graphics.Color) {
    Row(Modifier.fillMaxWidth().padding(vertical = 4.dp), horizontalArrangement = Arrangement.spacedBy(9.dp), verticalAlignment = Alignment.Top) {
        Text("•", color = tint, style = MaterialTheme.typography.titleMedium)
        Text(text, modifier = Modifier.weight(1f), color = CyberText, style = MaterialTheme.typography.bodyMedium)
    }
}

@Composable
private fun ResultScroll(content: @Composable ColumnScope.() -> Unit) {
    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal = 18.dp, vertical = 14.dp),
        verticalArrangement = Arrangement.spacedBy(13.dp),
        content = content
    )
}

@Composable
private fun localColor(level: RiskLevel) = when (level) {
    RiskLevel.LOW -> CyberLow
    RiskLevel.MEDIUM -> CyberMedium
    RiskLevel.HIGH -> CyberHigh
}

private fun localScore(value: Float) = "${(value.coerceIn(0f, 1f) * 100).toInt()} / 100"
private fun backendScore(value: Float) = "${value.coerceIn(0f, 100f).toInt()} / 100"
private fun verdictRisk(verdict: String) = when (verdict.uppercase(Locale.ROOT)) {
    "DANGEROUS" -> "HIGH"
    "SUSPICIOUS" -> "MEDIUM"
    "LIKELY SAFE" -> "LOW"
    else -> null
}
