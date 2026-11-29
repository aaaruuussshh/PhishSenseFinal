package com.phishsense.mobile.network.dto

import com.google.gson.annotations.SerializedName

data class AnalyzeRequestDto(
    val url: String,
    @SerializedName("preliminary_report") val preliminaryReport: Map<String, Any> = emptyMap()
)

data class AnalyzeResponseDto(
    val screenshotBase64: String? = null,
    val finalUrl: String? = null,
    val pageTitle: String? = null,
    val redirectChain: List<String>? = null,
    val forensicData: ForensicDataDto? = null,
    val redFlags: List<String>? = null,
    val totalRiskScore: Float? = null,
    val verdict: String? = null
)

data class BrowserCaptureDto(val status: String? = null, val screenshotBase64: String? = null,
    val finalUrl: String? = null, val pageTitle: String? = null, val detail: String? = null)

data class ForensicDataDto(
    val geminiAnalysis: GeminiAnalysisDto? = null,
    val technicalFlags: List<String>? = null,
    val heuristicAnalysis: HeuristicAnalysisDto? = null,
    val outgoingLinks: List<String>? = null,
    val pageObservations: PageObservationsDto? = null
)

data class PageObservationsDto(
    val status: String? = null,
    val claims: List<String?>? = null,
    val requests: List<String?>? = null,
    val declaredDestinations: List<PageDestinationDto?>? = null,
    val detail: String? = null
)

data class PageDestinationDto(
    val host: String? = null,
    val method: String? = null,
    val sensitiveFields: List<String?>? = null,
    val originRelation: String? = null
)

data class GeminiAnalysisDto(
    @SerializedName("ai_available") val aiAvailable: Boolean? = null,
    @SerializedName("is_phishing") val isPhishing: Boolean? = null,
    val confidence: Float? = null,
    @SerializedName("brand_impersonated") val brandImpersonated: String? = null,
    @SerializedName("red_flags") val redFlags: List<String>? = null,
    val reasoning: String? = null,
    val analysisProvider: String? = null,
    val analysisMode: String? = null,
    val fallbackUsed: Boolean? = null
)

data class HeuristicAnalysisDto(
    val score: Float? = null,
    val flags: List<String>? = null,
    val domainAge: String? = null,
    val whoisData: Map<String, Any>? = null,
    val isWhitelisted: Boolean? = null,
    val whitelistMatch: String? = null
)

data class HealthResponseDto(
    val status: String? = null,
    val heuristicEngine: Boolean? = null
)
