package com.phishsense.mobile.warning

import com.phishsense.mobile.model.DeepScanResult
import com.phishsense.mobile.model.DeepScanStatus

data class DeepResultNotificationContent(val risk: String, val title: String)

object DeepResultNotificationMapper {
    fun fromResult(result: DeepScanResult): DeepResultNotificationContent? {
        if (result.status == DeepScanStatus.PENDING || result.status == DeepScanStatus.RUNNING) return null
        val risk = if (result.status != DeepScanStatus.COMPLETE) "UNAVAILABLE" else when (result.verdict.trim().uppercase()) {
            "DANGEROUS" -> "HIGH"
            "SUSPICIOUS" -> "MEDIUM"
            "LIKELY SAFE" -> "LOW"
            else -> "UNAVAILABLE"
        }
        val title = if (risk == "UNAVAILABLE") "PhishSense deep analysis unavailable" else "PhishSense deep analysis: $risk risk"
        return DeepResultNotificationContent(risk, title)
    }
}
