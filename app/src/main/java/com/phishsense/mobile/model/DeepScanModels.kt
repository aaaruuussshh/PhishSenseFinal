package com.phishsense.mobile.model

enum class DeepScanStatus { PENDING, RUNNING, COMPLETE, FAILED, UNAVAILABLE }

data class DeepScanRequest(
    val scanId: String,
    val url: String,
    val localUrlScore: Float?,
    val localMessageScore: Float? = null,
    val claimedBrand: String? = null,
    val modelVersion: String? = null
)

data class DeepScanResult(
    val scanId: String,
    val finalRisk: Float?,
    val verdict: String,
    val detectedBrand: String?,
    val brandDomainMismatch: Boolean?,
    val evidence: List<String>,
    val status: DeepScanStatus,
    val screenshotBase64: String? = null
)
