package com.phishsense.mobile.risk.model

data class LocalUrlResult(
    val url: String,
    val score: Float,
    val riskLevel: RiskLevel,
    val reasons: List<String>,
    val modelVersion: String
)
