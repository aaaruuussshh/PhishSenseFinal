package com.phishsense.mobile.ui.screens

import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.Button
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import com.phishsense.mobile.qr.QrDecodeResult
import com.phishsense.mobile.qr.QrPayloadPolicy
import com.phishsense.mobile.qr.QrPhotoCapture
import com.phishsense.mobile.ui.components.AnalysisSectionCard
import com.phishsense.mobile.ui.components.CyberTopBar
import com.phishsense.mobile.ui.theme.CyberCyan
import com.phishsense.mobile.ui.theme.CyberHigh
import com.phishsense.mobile.ui.theme.CyberMuted
import com.phishsense.mobile.ui.theme.CyberText

@Composable
fun QrInspectorScreen(
    result: QrDecodeResult?,
    reading: Boolean,
    onReadPhoto: (Uri, Boolean) -> Unit,
    onInspectUrl: (String) -> Unit,
    onBack: () -> Unit
) {
    val context = LocalContext.current
    val clipboard = LocalClipboardManager.current
    var pendingCapture by rememberSaveable { mutableStateOf<Uri?>(null) }
    var cameraError by rememberSaveable { mutableStateOf<String?>(null) }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        uri?.let { onReadPhoto(it, false) }
    }
    val camera = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { saved ->
        val uri = pendingCapture
        pendingCapture = null
        if (uri != null) {
            if (saved) onReadPhoto(uri, true)
            else QrPhotoCapture.discard(context, uri)
        }
    }

    fun takePhoto() {
        if (pendingCapture != null) return
        cameraError = null
        runCatching {
            val uri = QrPhotoCapture.create(context)
            pendingCapture = uri
            camera.launch(uri)
        }.onFailure {
            pendingCapture?.let { QrPhotoCapture.discard(context, it) }
            pendingCapture = null
            cameraError = "Couldn’t open the camera. You can choose a saved photo."
        }
    }

    // Recheck the boundary before rendering: unsupported raw QR payloads must never enter the UI.
    val inspected = remember(result?.payload) { result?.payload?.let(QrPayloadPolicy::inspect) }
    var copied by remember(inspected?.url) { mutableStateOf(false) }
    val photoActionsEnabled = !reading && pendingCapture == null
    Column(Modifier.fillMaxSize()) {
        CyberTopBar(title = "QR Link Inspector", onBack = onBack)
        LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(18.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)) {
            item {
                AnalysisSectionCard("Scan a QR code") {
                    Text("Choose an image or take a photo of a QR code to reveal its link.", color = CyberText,
                        style = MaterialTheme.typography.bodyLarge)
                    Row(Modifier.fillMaxWidth().padding(top = 10.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(
                            onClick = {
                                cameraError = null
                                picker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
                            },
                            enabled = photoActionsEnabled,
                            modifier = Modifier.weight(1f)
                        ) {
                            Text("Choose photo")
                        }
                        OutlinedButton(onClick = ::takePhoto, enabled = photoActionsEnabled, modifier = Modifier.weight(1f)) {
                            Text("Take photo")
                        }
                    }
                    Text("PNG, JPEG or WebP · Up to 12 MB", modifier = Modifier.padding(top = 5.dp),
                        color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                    cameraError?.let {
                        Text(it, modifier = Modifier.padding(top = 8.dp), color = CyberHigh,
                            style = MaterialTheme.typography.bodyMedium)
                    }
                }
            }
            if (reading) {
                item {
                    AnalysisSectionCard("Reading photo on this device") {
                        LinearProgressIndicator(Modifier.fillMaxWidth())
                    }
                }
            } else if (inspected?.url != null) {
                item {
                    AnalysisSectionCard("QR destination") {
                        Text("HOSTNAME", color = CyberCyan, style = MaterialTheme.typography.labelLarge)
                        Text(inspected.hostname.orEmpty(), color = CyberCyan, fontFamily = FontFamily.Monospace,
                            style = MaterialTheme.typography.titleMedium)
                        Text(inspected.url, modifier = Modifier.padding(vertical = 8.dp), color = CyberText, fontFamily = FontFamily.Monospace,
                            style = MaterialTheme.typography.bodySmall)
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            Button(onClick = { onInspectUrl(inspected.url) }, modifier = Modifier.weight(1f)) {
                                Text("Analyze link")
                            }
                            OutlinedButton(
                                onClick = {
                                    clipboard.setText(AnnotatedString(inspected.url))
                                    copied = true
                                },
                                modifier = Modifier.weight(1f)
                            ) {
                                Text(if (copied) "Link copied" else "Copy link")
                            }
                        }
                        Text("Link X-Ray can analyze this URL on your device while the website stays closed.",
                            color = CyberMuted, style = MaterialTheme.typography.bodySmall)
                    }
                }
            } else if (result != null) {
                item {
                    AnalysisSectionCard("No supported web URL extracted") {
                        Text(inspected?.error ?: result.error ?: "Choose a clearer image containing one web-link QR code.",
                            color = CyberHigh, style = MaterialTheme.typography.bodyMedium)
                    }
                }
            }
        }
    }
}
