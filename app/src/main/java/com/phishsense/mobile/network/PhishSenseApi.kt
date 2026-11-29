package com.phishsense.mobile.network

import com.phishsense.mobile.network.dto.AnalyzeRequestDto
import com.phishsense.mobile.network.dto.AnalyzeResponseDto
import com.phishsense.mobile.network.dto.HealthResponseDto
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.POST

interface PhishSenseApi {
    @POST("capture")
    suspend fun capture(@Body request: AnalyzeRequestDto, @Header("X-API-Key") apiKey: String?): com.phishsense.mobile.network.dto.BrowserCaptureDto

    @POST("analyze")
    suspend fun analyze(
        @Body request: AnalyzeRequestDto,
        @Header("X-API-Key") apiKey: String?
    ): AnalyzeResponseDto

    @GET("health")
    suspend fun health(): HealthResponseDto
}
