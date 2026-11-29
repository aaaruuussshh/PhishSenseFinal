package com.phishsense.mobile.network

import com.phishsense.mobile.BuildConfig
import com.phishsense.mobile.network.dto.BrowserForensicsResponseDto
import java.io.IOException
import java.net.SocketTimeoutException
import java.util.concurrent.TimeUnit
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import retrofit2.HttpException
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.Body
import retrofit2.http.Header
import retrofit2.http.POST

data class BrowserForensicsResult(
    val response: BrowserForensicsResponseDto? = null,
    val error: String? = null
)

class BrowserForensicsRepository(
    private val baseUrl: () -> String,
    private val accessKey: () -> String
) {
    private val client = OkHttpClient.Builder()
        .connectTimeout(10, TimeUnit.SECONDS)
        .readTimeout(38, TimeUnit.SECONDS)
        .callTimeout(40, TimeUnit.SECONDS)
        .build()

    suspend fun inspect(url: String): BrowserForensicsResult = withContext(Dispatchers.IO) {
        val input = url.trim()
        if (input.isBlank() || input.length > 8192) {
            return@withContext BrowserForensicsResult(error = "Enter one URL, up to 8,192 characters")
        }
        val endpoint = BackendEndpoint.normalize(baseUrl(), BuildConfig.DEBUG)
            ?: return@withContext BrowserForensicsResult(error = "Set a valid backend address in Settings first")
        try {
            val api = Retrofit.Builder().baseUrl(endpoint).client(client)
                .addConverterFactory(GsonConverterFactory.create()).build()
                .create(BrowserForensicsApi::class.java)
            val key = accessKey().trim().takeIf { it.isNotEmpty() }
            BrowserForensicsMapper.map(api.inspect(BrowserForensicsRequest(input), key))
        } catch (exception: Exception) {
            if (exception is CancellationException) throw exception
            BrowserForensicsResult(error = when {
                exception is HttpException && exception.code() == 403 -> "Backend access key rejected; check Settings"
                exception is HttpException && exception.code() == 404 -> "Restart the updated backend to enable Browser Forensics"
                exception is HttpException && exception.code() == 429 -> "Browser inspection rate limit reached; wait and try again"
                exception is HttpException && exception.code() in 400..499 -> "Backend could not inspect this URL (HTTP ${exception.code()})"
                exception is SocketTimeoutException -> "Browser inspection timed out. No completed observation was received."
                exception is IOException -> "Browser backend is unreachable. Check the configured address and laptop service."
                else -> "Browser inspection did not return a valid response. Check the backend and try again."
            })
        }
    }
}

private data class BrowserForensicsRequest(val url: String)

private interface BrowserForensicsApi {
    @POST("forensics")
    suspend fun inspect(
        @Body request: BrowserForensicsRequest,
        @Header("X-API-Key") accessKey: String?
    ): BrowserForensicsResponseDto
}

/** Reject incomplete/malformed JSON instead of presenting an empty inspection as successful. */
object BrowserForensicsMapper {
    fun map(response: BrowserForensicsResponseDto): BrowserForensicsResult {
        if (response.status == "UNAVAILABLE") {
            val reason = response.detail?.takeIf { it.isNotBlank() }
                ?: response.limitations.orEmpty().filterNotNull().firstOrNull { it.isNotBlank() }
            return BrowserForensicsResult(error = reason?.take(600) ?: "The browser worker is unavailable; no page observations were completed")
        }
        if (response.status !in setOf("COMPLETE", "PARTIAL")) return invalid()
        val forms = response.forms ?: return invalid()
        val navigations = response.navigations ?: return invalid()
        val hosts = response.networkHosts ?: return invalid()
        val findings = response.findings ?: return invalid()
        val limitations = response.limitations ?: return invalid()
        val valid = text(response.requestedUrl, 8192) &&
            optionalText(response.finalUrl, 8192) && optionalText(response.pageTitle, 2000) &&
            forms.size <= 100 && forms.all { form ->
                form != null && (text(form.actionUrl, 8192) ||
                    (form.actionUrl == null && form.actionHost == null)) &&
                    optionalText(form.actionHost, 300) &&
                    text(form.method, 20) && form.crossOrigin != null && form.insecureTransport != null &&
                    form.sensitiveFields != null && form.sensitiveFields.size <= 50 &&
                    form.sensitiveFields.all { text(it, 100) }
            } && navigations.size <= 100 && navigations.all { navigation ->
                navigation != null && text(navigation.url, 8192) && text(navigation.kind, 60) &&
                    (navigation.status == null || navigation.status in 100..599)
            } && hosts.size <= 200 && hosts.all { host ->
                host != null && text(host.host, 300) && host.count != null && host.count in 1..100000
            } && findings.size <= 100 && findings.all { finding ->
                finding != null && text(finding.code, 100) &&
                    finding.severity in setOf("INFO", "MEDIUM", "HIGH") &&
                    text(finding.summary, 2000) && text(finding.evidence, 8000)
            } && limitations.size <= 100 && limitations.all { text(it, 4000) }
        if (!valid) return invalid()
        if (response.status == "PARTIAL" && limitations.isEmpty()) return invalid()
        if (response.status == "COMPLETE" && response.finalUrl.isNullOrBlank() &&
            forms.isEmpty() && navigations.isEmpty() && hosts.isEmpty() && findings.isEmpty()) return invalid()
        return BrowserForensicsResult(response = response)
    }

    private fun text(value: String?, max: Int) = !value.isNullOrBlank() && value.length <= max
    private fun optionalText(value: String?, max: Int) = value == null || value.length <= max
    private fun invalid() = BrowserForensicsResult(error = "Backend returned an incomplete or invalid browser observation; no completed result is shown")
}
