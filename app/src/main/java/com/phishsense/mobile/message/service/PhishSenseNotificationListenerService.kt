package com.phishsense.mobile.message.service

import android.app.Notification
import android.service.notification.NotificationListenerService
import android.service.notification.StatusBarNotification
import androidx.core.app.NotificationCompat
import androidx.work.await
import com.phishsense.mobile.PhishSenseApplication
import com.phishsense.mobile.message.model.IncomingMessage
import com.phishsense.mobile.message.context.MessageContextReview
import com.phishsense.mobile.message.url.UrlExtractor
import com.phishsense.mobile.model.DeepScanStatus
import com.phishsense.mobile.warning.WarningNotifier
import com.phishsense.mobile.worker.DeepScanWorker
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

class PhishSenseNotificationListenerService : NotificationListenerService() {

    private val serviceScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    override fun onNotificationPosted(statusBarNotification: StatusBarNotification) {
        val app = applicationContext as PhishSenseApplication
        if (!app.protectionSettings.liveProtectionEnabled) return
        if (statusBarNotification.packageName == packageName) return
        val notification = statusBarNotification.notification
        // WhatsApp posts conversation notifications plus an aggregate summary.
        if (notification.flags and Notification.FLAG_GROUP_SUMMARY != 0) return
        val extras = notification.extras ?: return
        val title = extras.getCharSequence(Notification.EXTRA_TITLE)?.toString()?.trim()
        val style = runCatching { NotificationCompat.MessagingStyle.extractMessagingStyleFromNotification(notification) }.getOrNull()
        if (style != null && style.messages.isNotEmpty()) {
            style.messages.forEach { item ->
                val body = item.text?.toString().orEmpty()
                val sender = item.sender?.toString() ?: title
                val timestamp = item.timestamp.takeIf { it > 0 } ?: statusBarNotification.postTime
                scanMessage(IncomingMessage(
                    id = "${statusBarNotification.packageName}:$sender:$timestamp",
                    sourcePackage = statusBarNotification.packageName, sender = sender,
                    text = body, timestamp = timestamp, urls = UrlExtractor.extract(body)
                ))
            }
            return
        }
        val notificationText = buildNotificationText(extras)
        val textForExtraction = listOfNotNull(title?.takeIf { it.isNotEmpty() }, notificationText.takeIf { it.isNotEmpty() })
            .joinToString("\n")
        if (textForExtraction.isEmpty()) return

        val urls = UrlExtractor.extract(textForExtraction)
        if (urls.isEmpty()) return

        val message = IncomingMessage(
            id = "${statusBarNotification.key}:${notification.`when`.takeIf { it > 0 } ?: statusBarNotification.postTime}:$title",
            sourcePackage = statusBarNotification.packageName, sender = title?.takeIf { it.isNotEmpty() },
            text = notificationText.ifEmpty { title.orEmpty() }, timestamp = statusBarNotification.postTime, urls = urls
        )
        scanMessage(message)
    }

    private fun scanMessage(message: IncomingMessage) {
        val app = applicationContext as PhishSenseApplication
        if (message.urls.isEmpty()) return
        val contextReasons = MessageContextReview.reasons(message.text, message.sender, message.urls)
        val scanMetadata = message.copy(text = "")
        serviceScope.launch {
            scanMetadata.urls.forEach { url ->
                if (!recentEvents.claim(scanMetadata.id, url)) return@forEach
                val localRiskResult = withContext(Dispatchers.Default) { app.urlRiskEngine.analyze(url) }
                val scan = app.scanRepository.create(scanMetadata, localRiskResult, contextReasons)
                if (scan.deepScanStatus == DeepScanStatus.PENDING) {
                    try {
                        DeepScanWorker.enqueue(applicationContext, scan.scanId).await()
                    } catch (exception: Exception) {
                        if (exception is CancellationException) throw exception
                        app.scanRepository.markQueueFailed(scan.scanId)
                    }
                    WarningNotifier.showLocalWarning(applicationContext, scan.scanId, localRiskResult, contextReasons)
                }
            }
        }
    }

    private companion object {
        // Retained across listener-service reconnects in the same app process.
        val recentEvents = RecentScanEvents()
    }

    private fun buildNotificationText(extras: android.os.Bundle): String {
        val lines = extras.getCharSequenceArray(Notification.EXTRA_TEXT_LINES)
            ?.mapNotNull { it?.toString()?.trim()?.takeIf(String::isNotEmpty) }
            .orEmpty()
        val body = extras.getCharSequence(Notification.EXTRA_BIG_TEXT)?.toString()?.trim()
            ?.takeIf { it.isNotEmpty() }
            ?: extras.getCharSequence(Notification.EXTRA_TEXT)?.toString()?.trim()
                ?.takeIf { it.isNotEmpty() }

        return (lines + listOfNotNull(body))
            .distinct()
            .joinToString("\n")
    }

}
