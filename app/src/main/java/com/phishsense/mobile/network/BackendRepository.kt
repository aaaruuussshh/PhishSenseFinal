package com.phishsense.mobile.network

import com.google.gson.JsonParseException
import com.phishsense.mobile.BuildConfig
import com.phishsense.mobile.model.DeepScanRequest
import com.phishsense.mobile.model.DeepScanResult
import com.phishsense.mobile.model.DeepScanStatus
import com.phishsense.mobile.network.dto.AnalyzeRequestDto
import com.phishsense.mobile.network.dto.AnalyzeResponseDto
import java.io.IOException
import java.net.SocketTimeoutException
import java.util.concurrent.TimeUnit
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import retrofit2.HttpException
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

interface BackendRepository {
    suspend fun analyze(request: DeepScanRequest): DeepScanResult
    suspend fun checkHealth(): BackendHealth
    suspend fun captureScreenshot(url: String): com.phishsense.mobile.network.dto.BrowserCaptureDto
}

data class BackendHealth(val available: Boolean, val detail: String)

class ConfigurableBackendRepository(
    private val baseUrl: () -> String = { BuildConfig.PHISHSENSE_BACKEND_BASE_URL },
    private val accessKey: () -> String = { "" }
) : BackendRepository {
    private val analysisClient = OkHttpClient.Builder()
        .connectTimeout(10, TimeUnit.SECONDS).readTimeout(240, TimeUnit.SECONDS)
        .callTimeout(250, TimeUnit.SECONDS).build()
    private val healthClient = analysisClient.newBuilder()
        .connectTimeout(5, TimeUnit.SECONDS).readTimeout(5, TimeUnit.SECONDS)
        .callTimeout(6, TimeUnit.SECONDS).build()

    override suspend fun captureScreenshot(url: String) = withContext(Dispatchers.IO) {
        val api=configuredApi() ?: throw IOException("Backend address is not configured")
        api.capture(AnalyzeRequestDto(url), configuredApiKey())
    }

    override suspend fun analyze(request: DeepScanRequest): DeepScanResult = withContext(Dispatchers.IO) {
        val api = configuredApi() ?: return@withContext BackendFailureMapper.unavailable(request.scanId, "Deep analysis is not configured")
        try {
            val response = api.analyze(AnalyzeRequestDto(url = request.url), configuredApiKey())
            BackendResponseMapper.toDeepScanResult(request.scanId, response)
        } catch (exception: Exception) {
            if (exception is CancellationException) throw exception
            BackendFailureMapper.fromException(request.scanId, exception)
        }
    }

    override suspend fun checkHealth(): BackendHealth = withContext(Dispatchers.IO) {
        val api = configuredApi(healthClient) ?: return@withContext BackendHealth(false, "Set a valid backend address in Settings")
        try {
            val health = api.health()
            val available = health.status?.contains("PhishSense", ignoreCase = true) == true
            BackendHealth(available, if (available) "PhishSense backend is reachable. AI availability is checked per scan." else "This address did not return PhishSense health")
        } catch (exception: Exception) {
            if (exception is CancellationException) throw exception
            BackendHealth(false, BackendFailureMapper.reasonFor(exception))
        }
    }

    private fun configuredApi(client: OkHttpClient = analysisClient): PhishSenseApi? {
        val endpoint = BackendEndpoint.normalize(baseUrl(), BuildConfig.DEBUG) ?: return null
        return Retrofit.Builder()
            .baseUrl(endpoint)
            .client(client)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(PhishSenseApi::class.java)
    }

    private fun configuredApiKey(): String? = accessKey().trim().takeIf { it.isNotEmpty() }
}

internal const val PAGE_OBSERVATION_PREFIX = "Page observation · "

object BackendResponseMapper {
    fun toDeepScanResult(scanId: String, response: AnalyzeResponseDto): DeepScanResult {
        val verdict = response.verdict?.trim()?.uppercase()
            ?: return BackendFailureMapper.failed(scanId, "Backend response did not include a verdict")
        val evidence = buildList {
            response.forensicData?.geminiAnalysis?.let { ai ->
                ai.analysisProvider?.takeIf(String::isNotBlank)?.let { add("Analysis source: $it") }
                when (ai.analysisMode) {
                    "url_text_only" -> add("Evidence: URL and domain only. Page content was not inspected.")
                    "captured_page" -> add("Evidence: captured webpage")
                }
                if (ai.fallbackUsed == true) add("Local AI fallback was used")
            }
            addAll(response.redFlags.orEmpty())
            addAll(response.forensicData?.technicalFlags.orEmpty())
            response.forensicData?.pageObservations?.let { page ->
                page.claims.orEmpty().filterNotNull().filter(String::isNotBlank).take(8).forEach {
                    add(PAGE_OBSERVATION_PREFIX + "Organization mentioned in page text (unverified): ${it.take(80)}")
                }
                page.requests.orEmpty().filterNotNull().filter(String::isNotBlank).take(8).forEach {
                    add(PAGE_OBSERVATION_PREFIX + it.take(100))
                }
                page.declaredDestinations.orEmpty().filterNotNull().take(8).forEach { destination ->
                    val host = destination.host?.takeIf(String::isNotBlank)?.take(253) ?: "Unknown"
                    val method = destination.method?.takeIf(String::isNotBlank)?.take(16) ?: "Unknown"
                    val fields = destination.sensitiveFields.orEmpty().filterNotNull().take(6).joinToString(", ")
                    val relation = when (destination.originRelation) {
                        "SAME_ORIGIN" -> "same origin"
                        "CROSS_ORIGIN" -> "different origin"
                        else -> "origin unknown"
                    }
                    val summary = "Declared form destination: $host ($method, $relation)"
                    add(PAGE_OBSERVATION_PREFIX + if (fields.isEmpty()) summary else "$summary. Field types: $fields")
                }
                val detail = page.detail?.takeIf(String::isNotBlank) ?: when (page.status) {
                    "PARTIAL" -> "The browser could inspect only part of this page."
                    "UNAVAILABLE" -> "Page observations are unavailable."
                    else -> null
                }
                detail?.let { add(PAGE_OBSERVATION_PREFIX + it.take(260)) }
            }
            addAll(response.forensicData?.geminiAnalysis?.redFlags.orEmpty())
            response.forensicData?.geminiAnalysis?.reasoning?.takeIf { it.isNotBlank() }?.let(::add)
        }.distinct()
        val brand = response.forensicData?.geminiAnalysis?.brandImpersonated
        if (response.forensicData?.geminiAnalysis?.aiAvailable == false && verdict != "AI_UNAVAILABLE") {
            return BackendFailureMapper.unavailable(scanId, "Backend AI did not produce a valid result")
        }
        if (verdict in setOf("DANGEROUS", "SUSPICIOUS", "LIKELY SAFE") &&
            (response.totalRiskScore == null || !response.totalRiskScore.isFinite() || response.totalRiskScore !in 0f..100f)) {
            return BackendFailureMapper.failed(scanId, "Backend result has no valid risk score")
        }
        return when (verdict) {
            "DANGEROUS", "SUSPICIOUS", "LIKELY SAFE" -> DeepScanResult(scanId, response.totalRiskScore, verdict, brand, null, evidence, DeepScanStatus.COMPLETE)
            "AI_UNAVAILABLE" -> DeepScanResult(scanId, null, "AI_UNAVAILABLE", null, null, evidence.ifEmpty { listOf("Backend AI analysis is unavailable") }, DeepScanStatus.UNAVAILABLE)
            else -> BackendFailureMapper.failed(scanId, "Unknown backend verdict: $verdict")
        }.copy(screenshotBase64 = response.screenshotBase64)
    }
}

object BackendFailureMapper {
    fun fromException(scanId: String, exception: Exception): DeepScanResult = when (exception) {
        is HttpException -> when (exception.code()) {
            403 -> failed(scanId, "Backend authorization was rejected")
            429 -> unavailable(scanId, "Backend rate limit reached")
            in 500..599 -> unavailable(scanId, "Backend server error: ${exception.code()}")
            else -> failed(scanId, "Backend request failed: ${exception.code()}")
        }
        is SocketTimeoutException, is IOException -> unavailable(scanId, "Deep analysis unavailable: ${reasonFor(exception)}")
        is JsonParseException -> failed(scanId, "Backend returned invalid JSON")
        else -> failed(scanId, "Backend response failed: ${reasonFor(exception)}")
    }

    fun reasonFor(exception: Exception): String = exception.javaClass.simpleName
    fun unavailable(scanId: String, reason: String) = DeepScanResult(scanId, null, "UNAVAILABLE", null, null, listOf(reason), DeepScanStatus.UNAVAILABLE)
    fun failed(scanId: String, reason: String) = DeepScanResult(scanId, null, "FAILED", null, null, listOf(reason), DeepScanStatus.FAILED)
}
