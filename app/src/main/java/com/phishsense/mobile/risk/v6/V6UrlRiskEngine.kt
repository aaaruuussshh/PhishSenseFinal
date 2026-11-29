package com.phishsense.mobile.risk.v6

import com.phishsense.mobile.risk.OnnxUrlRiskEngine
import com.phishsense.mobile.risk.FirstPartyUrlPolicy
import com.phishsense.mobile.risk.UrlRiskEngine
import com.phishsense.mobile.risk.model.LocalUrlResult
import com.phishsense.mobile.risk.model.RiskLevel
import java.net.URI

internal class V6UrlRiskEngine(
    private val rules: UrlRiskEngine,
    private val score: (String) -> V6Score?,
) : OnnxUrlRiskEngine {
    override fun analyze(url: String): LocalUrlResult {
        val local = rules.analyze(url)
        val v6 = score(url) ?: return local
        val version = "${local.modelVersion} + V6"
        if (!v6.review) return local.copy(modelVersion = version)
        if (local.riskLevel == RiskLevel.LOW && local.reasons.isEmpty() &&
            FirstPartyUrlPolicy.isRoutine(runCatching { URI(local.url) }.getOrNull())
        ) return local.copy(modelVersion = version)
        val promote = local.riskLevel == RiskLevel.LOW
        return local.copy(
            score = if (promote) maxOf(local.score, v6.value.toFloat()) else local.score,
            riskLevel = if (promote) RiskLevel.MEDIUM else local.riskLevel,
            reasons = local.reasons + "V6 URL model flagged this link for deeper review.",
            modelVersion = version,
        )
    }
}
