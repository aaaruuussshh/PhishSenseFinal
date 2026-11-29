package com.phishsense.mobile.network.dto

/** Browser observations only. None of these fields is an overall safety verdict. */
data class BrowserForensicsResponseDto(
    val status: String? = null,
    val requestedUrl: String? = null,
    val finalUrl: String? = null,
    val pageTitle: String? = null,
    val screenshotBase64: String? = null,
    val forms: List<BrowserForensicsFormDto?>? = null,
    val navigations: List<BrowserForensicsNavigationDto?>? = null,
    val networkHosts: List<BrowserForensicsHostDto?>? = null,
    val findings: List<BrowserForensicsFindingDto?>? = null,
    val limitations: List<String?>? = null,
    val detail: String? = null
)

data class BrowserForensicsFormDto(
    val actionUrl: String? = null,
    val actionHost: String? = null,
    val method: String? = null,
    val sensitiveFields: List<String?>? = null,
    val crossOrigin: Boolean? = null,
    val insecureTransport: Boolean? = null
)

data class BrowserForensicsNavigationDto(
    val url: String? = null,
    val status: Int? = null,
    val kind: String? = null
)

data class BrowserForensicsHostDto(val host: String? = null, val count: Int? = null)

data class BrowserForensicsFindingDto(
    val code: String? = null,
    val severity: String? = null,
    val summary: String? = null,
    val evidence: String? = null
)
