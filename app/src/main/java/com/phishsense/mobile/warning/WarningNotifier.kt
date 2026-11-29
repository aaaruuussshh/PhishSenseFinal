package com.phishsense.mobile.warning

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import com.phishsense.mobile.MainActivity
import com.phishsense.mobile.WARNING_SCAN_ID
import com.phishsense.mobile.risk.model.LocalUrlResult
import com.phishsense.mobile.risk.model.RiskLevel
import com.phishsense.mobile.data.local.ScanEntity
import com.phishsense.mobile.model.DeepScanResult
import java.net.URI

object WarningNotifier {
    private const val channelId = "phishsense_warnings"
    fun showLocalWarning(context: Context, scanId: String, result: LocalUrlResult, contextReasons: List<String> = emptyList()) {
        if (!NotificationManagerCompat.from(context).areNotificationsEnabled()) return
        val manager = context.getSystemService(NotificationManager::class.java)
        manager.createNotificationChannel(NotificationChannel(channelId, "PhishSense warnings", NotificationManager.IMPORTANCE_HIGH))
        val host = runCatching { URI(result.url).host }.getOrNull() ?: result.url.take(70)
        val contextReview = result.riskLevel == RiskLevel.LOW && contextReasons.isNotEmpty()
        val title = when {
            contextReview -> "PhishSense: message needs review"
            result.riskLevel == RiskLevel.HIGH -> "Possible phishing / smishing link detected"
            else -> "PhishSense detected a suspicious link"
        }
        val reason = if (contextReview) contextReasons.joinToString("\n") else result.reasons.firstOrNull().orEmpty()
        val summary = if (contextReview) "Message context · $host" else "${result.riskLevel}: $host"
        val resultIntent = PendingIntent.getActivity(context, scanId.hashCode(), Intent(context, MainActivity::class.java)
            .putExtra(WARNING_SCAN_ID, scanId).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        NotificationManagerCompat.from(context).notify(scanId.hashCode(), NotificationCompat.Builder(context, channelId)
            .setSmallIcon(android.R.drawable.ic_dialog_alert).setContentTitle(title)
            .setContentText("$summary. ${reason.lineSequence().firstOrNull().orEmpty()}")
            .setStyle(NotificationCompat.BigTextStyle().bigText("$summary\n$reason"))
            .setContentIntent(resultIntent).setAutoCancel(true).build())
    }

    fun showDeepResult(context: Context, scan: ScanEntity, result: DeepScanResult) {
        val content = DeepResultNotificationMapper.fromResult(result) ?: return
        if (!NotificationManagerCompat.from(context).areNotificationsEnabled()) return
        val manager = context.getSystemService(NotificationManager::class.java)
        manager.createNotificationChannel(NotificationChannel(channelId, "PhishSense warnings", NotificationManager.IMPORTANCE_HIGH))
        val pending = PendingIntent.getActivity(context, scan.scanId.hashCode(), Intent(context, MainActivity::class.java).putExtra(WARNING_SCAN_ID, scan.scanId), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        NotificationManagerCompat.from(context).notify(scan.scanId.hashCode() + 1, NotificationCompat.Builder(context, channelId)
            .setSmallIcon(android.R.drawable.ic_dialog_alert).setContentTitle(content.title).setContentText("${content.risk}: ${result.verdict}")
            .setContentIntent(pending).setAutoCancel(true).build())
    }
}
