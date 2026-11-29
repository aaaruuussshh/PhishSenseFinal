package com.phishsense.mobile.ui.components

import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.defaultMinSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.phishsense.mobile.ui.theme.CyberBackground
import com.phishsense.mobile.ui.theme.CyberCyan
import com.phishsense.mobile.ui.theme.CyberDivider
import com.phishsense.mobile.ui.theme.CyberHigh
import com.phishsense.mobile.ui.theme.CyberLow
import com.phishsense.mobile.ui.theme.CyberMedium
import com.phishsense.mobile.ui.theme.CyberMuted
import com.phishsense.mobile.ui.theme.CyberPrimary
import com.phishsense.mobile.ui.theme.CyberSurface
import com.phishsense.mobile.ui.theme.CyberSurfaceRaised
import com.phishsense.mobile.ui.theme.CyberText
import com.phishsense.mobile.ui.theme.CyberUnavailable
import com.phishsense.mobile.ui.theme.ShieldCheckColor

@Composable
fun CyberCard(
    modifier: Modifier = Modifier,
    accent: Color = CyberDivider,
    content: @Composable ColumnScope.() -> Unit
) {
    Card(
        modifier = modifier.border(1.dp, accent.copy(alpha = 0.8f), RoundedCornerShape(18.dp)),
        shape = RoundedCornerShape(18.dp),
        colors = CardDefaults.cardColors(containerColor = CyberSurface)
    ) {
        Column(content = content)
    }
}

@Composable
fun CyberTopBar(
    title: String,
    onBack: (() -> Unit)? = null,
    onSettings: (() -> Unit)? = null
) {
    Row(
        modifier = Modifier.fillMaxWidth().height(64.dp).padding(horizontal = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        if (onBack != null) {
            HeaderAction("‹", "Back", onBack)
            Text(title, modifier = Modifier.weight(1f).padding(horizontal = 8.dp), color = CyberText, style = MaterialTheme.typography.titleLarge, maxLines = 1, overflow = TextOverflow.Ellipsis)
        } else {
            Row(Modifier.weight(1f), verticalAlignment = Alignment.CenterVertically) {
                ShieldMark(30.dp)
                Spacer(Modifier.width(9.dp))
                Text(title.ifBlank { "PhishSense" }, color = CyberText, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
            }
        }
        if (onSettings != null) HeaderAction("⚙", "Settings", onSettings)
    }
}

@Composable
private fun HeaderAction(glyph: String, description: String, onClick: () -> Unit) {
    Box(
        modifier = Modifier.size(48.dp).clip(CircleShape).clickable(onClick = onClick).semantics { contentDescription = description },
        contentAlignment = Alignment.Center
    ) {
        Text(glyph, color = CyberCyan, fontSize = 24.sp, fontWeight = FontWeight.Medium)
    }
}

@Composable
fun ShieldMark(size: androidx.compose.ui.unit.Dp, color: Color = CyberPrimary) {
    val checkColor = ShieldCheckColor
    Canvas(Modifier.size(size).semantics { contentDescription = "PhishSense shield" }) {
        val w = this.size.width
        val h = this.size.height
        val shield = Path().apply {
            moveTo(w * 0.5f, h * 0.04f)
            lineTo(w * 0.9f, h * 0.2f)
            lineTo(w * 0.85f, h * 0.59f)
            quadraticTo(w * 0.8f, h * 0.82f, w * 0.5f, h * 0.98f)
            quadraticTo(w * 0.2f, h * 0.82f, w * 0.15f, h * 0.59f)
            lineTo(w * 0.1f, h * 0.2f)
            close()
        }
        drawPath(shield, color)
        drawLine(checkColor, Offset(w * 0.31f, h * 0.52f), Offset(w * 0.44f, h * 0.65f), strokeWidth = w * 0.075f, cap = StrokeCap.Round)
        drawLine(checkColor, Offset(w * 0.44f, h * 0.65f), Offset(w * 0.7f, h * 0.36f), strokeWidth = w * 0.075f, cap = StrokeCap.Round)
    }
}

@Composable
fun ProtectionRadar(active: Boolean, title: String, subtitle: String) {
    val radarColor = if (active) CyberPrimary else CyberMuted
    val transition = rememberInfiniteTransition(label = "radar")
    val pulse by transition.animateFloat(
        initialValue = 0.88f,
        targetValue = 1f,
        animationSpec = infiniteRepeatable(tween(1900), RepeatMode.Reverse),
        label = "radar-pulse"
    )
    Column(horizontalAlignment = Alignment.CenterHorizontally, modifier = Modifier.fillMaxWidth()) {
        Box(Modifier.fillMaxWidth().height(228.dp), contentAlignment = Alignment.Center) {
            Canvas(Modifier.size(224.dp)) {
                val center = Offset(size.width / 2f, size.height / 2f)
                val radius = size.minDimension * 0.47f
                for (ring in 1..5) {
                    drawCircle(
                        color = radarColor.copy(alpha = if (ring == 5) 0.28f else 0.13f),
                        radius = radius * ring / 5f,
                        center = center,
                        style = Stroke(width = if (ring == 5) 2.dp.toPx() else 1.dp.toPx())
                    )
                }
                val sweepEnd = Offset(center.x + radius * 0.78f, center.y - radius * 0.34f)
                drawLine(radarColor.copy(alpha = 0.55f), center, sweepEnd, strokeWidth = 1.5.dp.toPx())
            }
            Box(
                Modifier.size(106.dp).scale(if (active) pulse else 1f).clip(CircleShape)
                    .background(CyberPrimary.copy(alpha = if (active) 0.16f else 0.06f))
                    .border(1.dp, (if (active) CyberPrimary else CyberMuted).copy(alpha = 0.5f), CircleShape),
                contentAlignment = Alignment.Center
            ) {
                ShieldMark(62.dp, if (active) CyberPrimary else CyberMuted)
            }
        }
        Text(title, color = if (active) CyberPrimary else CyberMedium, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
        Text(subtitle, color = CyberMuted, style = MaterialTheme.typography.bodyMedium, modifier = Modifier.padding(top = 3.dp))
    }
}

@Composable
fun CyberMetricCard(label: String, value: String, modifier: Modifier = Modifier, accent: Color = CyberPrimary) {
    CyberCard(modifier = modifier, accent = accent.copy(alpha = 0.55f)) {
        Column(Modifier.fillMaxWidth().defaultMinSize(minHeight = 82.dp).padding(horizontal = 8.dp, vertical = 12.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
            Text(value, color = accent, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold, maxLines = 1)
            Text(label, color = CyberMuted, style = MaterialTheme.typography.labelSmall, maxLines = 2, overflow = TextOverflow.Ellipsis)
        }
    }
}

@Composable
fun SectionHeading(title: String, trailing: String? = null) {
    Row(Modifier.fillMaxWidth().padding(top = 4.dp, bottom = 1.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
        Text(title, color = CyberText, style = MaterialTheme.typography.titleLarge)
        if (trailing != null) Text(trailing, color = CyberPrimary, style = MaterialTheme.typography.labelLarge)
    }
}

@Composable
fun CyberActionRow(title: String, subtitle: String? = null, glyph: String = "›", value: String? = null, embedded: Boolean = false, onClick: () -> Unit) {
    val shape = RoundedCornerShape(15.dp)
    val surfaceModifier = if (embedded) Modifier else Modifier.clip(shape)
        .background(CyberSurface)
        .border(1.dp, CyberDivider, shape)
    Row(
        modifier = Modifier.fillMaxWidth().defaultMinSize(minHeight = 58.dp)
            .then(surfaceModifier).clickable(onClick = onClick).padding(horizontal = 15.dp, vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Box(Modifier.size(34.dp).clip(CircleShape).background(CyberPrimary.copy(alpha = 0.12f)), contentAlignment = Alignment.Center) {
            Text(glyph, color = CyberPrimary, fontSize = 18.sp, fontWeight = FontWeight.Bold)
        }
        Column(Modifier.weight(1f).padding(start = 11.dp)) {
            Text(title, color = CyberText, style = MaterialTheme.typography.titleMedium)
            if (subtitle != null) Text(subtitle, color = CyberMuted, style = MaterialTheme.typography.bodySmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
        if (value != null) Text(value, color = CyberPrimary, style = MaterialTheme.typography.labelLarge)
        else Text("›", color = CyberCyan, fontSize = 24.sp)
    }
}

@Composable
fun RiskBadge(label: String, color: Color, modifier: Modifier = Modifier) {
    Surface(modifier = modifier, shape = RoundedCornerShape(50), color = color.copy(alpha = 0.16f), contentColor = color) {
        Text(label, modifier = Modifier.padding(horizontal = 10.dp, vertical = 5.dp), style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold)
    }
}

@Composable
fun RiskSymbol(color: Color, label: String, modifier: Modifier = Modifier) {
    Box(modifier.size(38.dp).clip(CircleShape).background(color.copy(alpha = 0.16f)).border(1.dp, color.copy(alpha = 0.42f), CircleShape).semantics { contentDescription = label }, contentAlignment = Alignment.Center) {
        Text(if (color == CyberLow || color == CyberPrimary) "✓" else "!", color = color, fontSize = 20.sp, fontWeight = FontWeight.Bold)
    }
}

@Composable
fun EvidenceRow(label: String, value: String, valueColor: Color = CyberText) {
    Row(Modifier.fillMaxWidth().padding(vertical = 9.dp), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.Top) {
        Text(label, modifier = Modifier.weight(0.9f), color = CyberMuted, style = MaterialTheme.typography.bodyMedium)
        Text(value, modifier = Modifier.weight(1.1f), color = valueColor, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.Medium)
    }
}

@Composable
fun AnalysisSectionCard(title: String, content: @Composable ColumnScope.() -> Unit) {
    CyberCard {
        Column(Modifier.fillMaxWidth().padding(16.dp)) {
            Text(title, color = CyberText, style = MaterialTheme.typography.titleMedium)
            Spacer(Modifier.height(7.dp))
            content()
        }
    }
}

@Composable
fun MonoValue(text: String, modifier: Modifier = Modifier, color: Color = CyberText) {
    Text(text, modifier = modifier, color = color, fontFamily = FontFamily.Monospace, style = MaterialTheme.typography.bodySmall, maxLines = 3, overflow = TextOverflow.Ellipsis)
}

@Composable
fun riskColorForName(name: String?): Color = when (name?.uppercase()) {
    "LOW", "LIKELY SAFE" -> CyberLow
    "MEDIUM", "SUSPICIOUS" -> CyberMedium
    "HIGH", "DANGEROUS" -> CyberHigh
    "UNAVAILABLE", "FAILED", "AI_UNAVAILABLE" -> CyberUnavailable
    else -> CyberCyan
}
