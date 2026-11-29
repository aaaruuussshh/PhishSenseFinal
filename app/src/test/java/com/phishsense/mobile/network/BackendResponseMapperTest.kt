package com.phishsense.mobile.network

import com.google.gson.JsonSyntaxException
import com.google.gson.Gson
import com.phishsense.mobile.model.DeepScanStatus
import com.phishsense.mobile.network.dto.AnalyzeResponseDto
import com.phishsense.mobile.network.dto.ForensicDataDto
import com.phishsense.mobile.network.dto.GeminiAnalysisDto
import com.phishsense.mobile.network.dto.AnalyzeRequestDto
import java.net.SocketTimeoutException
import okhttp3.ResponseBody.Companion.toResponseBody
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import retrofit2.HttpException
import retrofit2.Response

class BackendResponseMapperTest {
    @Test fun analyzeRequestContainsOnlyUrlAndEmptyPreliminaryReport() {
        assertEquals(
            "{\"url\":\"https://example.com\",\"preliminary_report\":{}}",
            Gson().toJson(AnalyzeRequestDto("https://example.com"))
        )
    }

    @Test fun dangerousMapsToCompletedDangerousState() {
        val result = BackendResponseMapper.toDeepScanResult("scan", response("DANGEROUS", 88f, "SBI"))
        assertEquals(DeepScanStatus.COMPLETE, result.status)
        assertEquals("DANGEROUS", result.verdict)
        assertEquals("SBI", result.detectedBrand)
        assertNull(result.brandDomainMismatch)
    }

    @Test fun suspiciousWithMissingGeminiFieldsRemainsCompleted() {
        val result = BackendResponseMapper.toDeepScanResult("scan", AnalyzeResponseDto(verdict = "SUSPICIOUS", totalRiskScore = 42f))
        assertEquals(DeepScanStatus.COMPLETE, result.status)
        assertEquals("SUSPICIOUS", result.verdict)
    }

    @Test fun likelySafeMapsOnlyFromExplicitServerVerdict() {
        val result = BackendResponseMapper.toDeepScanResult("scan", response("LIKELY SAFE", 3f, null))
        assertEquals(DeepScanStatus.COMPLETE, result.status)
        assertEquals("LIKELY SAFE", result.verdict)
    }

    @Test fun aiUnavailableNeverMapsToSafeAndPreservesNullScore() {
        val result = BackendResponseMapper.toDeepScanResult("scan", AnalyzeResponseDto(verdict = "AI_UNAVAILABLE", totalRiskScore = null))
        assertEquals(DeepScanStatus.UNAVAILABLE, result.status)
        assertEquals("AI_UNAVAILABLE", result.verdict)
        assertNull(result.finalRisk)
    }

    @Test fun passiveObservationsSurviveAnUnavailableAiResult() {
        val response = Gson().fromJson("""
            {
              "verdict":"AI_UNAVAILABLE",
              "forensicData": {
                "pageObservations": {
                  "status":"PARTIAL",
                  "claims":["SBI"],
                  "requests":["Payment or transfer wording"],
                  "declaredDestinations":[
                    {"host":"example.com","method":"POST","sensitiveFields":["password"],"originRelation":"CROSS_ORIGIN"}
                  ]
                }
              }
            }
        """.trimIndent(), AnalyzeResponseDto::class.java)
        val result = BackendResponseMapper.toDeepScanResult("scan", response)
        assertEquals(DeepScanStatus.UNAVAILABLE, result.status)
        assertNull(result.finalRisk)
        assertTrue(result.evidence.contains(PAGE_OBSERVATION_PREFIX + "Payment or transfer wording"))
        assertTrue(result.evidence.any { it.contains("Declared form destination: example.com (POST, different origin)") })
        assertTrue(result.evidence.any { it.contains("could inspect only part") })
    }

    @Test fun timeoutMapsToUnavailable() {
        assertEquals(DeepScanStatus.UNAVAILABLE, BackendFailureMapper.fromException("scan", SocketTimeoutException()).status)
    }

    @Test fun persistsProviderAndEvidenceLimitThroughExistingEvidenceStorage() {
        val ai = GeminiAnalysisDto(aiAvailable = true, analysisProvider = "qwen3-vl:4b-instruct",
            analysisMode = "url_text_only", fallbackUsed = true)
        val result = BackendResponseMapper.toDeepScanResult("scan", AnalyzeResponseDto(
            verdict = "SUSPICIOUS", totalRiskScore = 42f, forensicData = ForensicDataDto(geminiAnalysis = ai)))
        assertTrue(result.evidence.any { it.contains("qwen3-vl:4b-instruct") })
        assertTrue(result.evidence.any { it.contains("Page content was not inspected") })
    }

    @Test fun contradictoryOrInvalidSuccessfulResultNeverCompletesAsSafe() {
        listOf<Float?>(null, Float.NaN, Float.POSITIVE_INFINITY, -1f, 101f).forEach { score ->
            assertEquals(DeepScanStatus.FAILED, BackendResponseMapper.toDeepScanResult("scan",
                AnalyzeResponseDto(verdict = "LIKELY SAFE", totalRiskScore = score)).status)
        }
        val result = BackendResponseMapper.toDeepScanResult("scan", AnalyzeResponseDto(
            verdict = "LIKELY SAFE", totalRiskScore = 5f,
            forensicData = ForensicDataDto(geminiAnalysis = GeminiAnalysisDto(aiAvailable = false))))
        assertEquals(DeepScanStatus.UNAVAILABLE, result.status)
        assertNull(result.finalRisk)
    }

    @Test fun http403MapsToFailed() {
        assertEquals(DeepScanStatus.FAILED, httpFailure(403).status)
    }

    @Test fun http429And500MapToUnavailable() {
        assertEquals(DeepScanStatus.UNAVAILABLE, httpFailure(429).status)
        assertEquals(DeepScanStatus.UNAVAILABLE, httpFailure(500).status)
    }

    @Test fun invalidJsonMapsToFailedNotSafe() {
        val result = BackendFailureMapper.fromException("scan", JsonSyntaxException("bad json"))
        assertEquals(DeepScanStatus.FAILED, result.status)
        assertTrue(result.verdict != "LIKELY SAFE")
    }

    private fun response(verdict: String, score: Float?, brand: String?) = AnalyzeResponseDto(
        verdict = verdict,
        totalRiskScore = score,
        forensicData = ForensicDataDto(geminiAnalysis = GeminiAnalysisDto(brandImpersonated = brand, reasoning = "Server evidence"))
    )

    private fun httpFailure(code: Int) = BackendFailureMapper.fromException(
        "scan", HttpException(Response.error<Any>(code, "error".toResponseBody())))
}
