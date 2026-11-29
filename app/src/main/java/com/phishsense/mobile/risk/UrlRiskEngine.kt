package com.phishsense.mobile.risk

import com.phishsense.mobile.risk.model.LocalUrlResult

interface UrlRiskEngine {
    fun analyze(url: String): LocalUrlResult
}
