package com.phishsense.mobile.network

import com.phishsense.mobile.evidence.ScreenshotPayload
import java.nio.ByteBuffer
import java.util.Base64
import org.junit.Assert.*
import org.junit.Test

class ScreenshotPayloadTest {
    private val png="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+j5f8AAAAASUVORK5CYII="
    @Test fun acceptsSmallPngAndRejectsMissingMalformedOrOversizedPayloads() {
        assertNotNull(ScreenshotPayload.decode(png))
        listOf<String?>(null,"","not an image","A".repeat(7_000_001),Base64.getEncoder().encodeToString("not a png".toByteArray())).forEach { assertNull(ScreenshotPayload.decode(it)) }
    }
    @Test fun rejectsDecompressionSizedDimensions() {
        val bytes=Base64.getDecoder().decode(png)
        ByteBuffer.wrap(bytes,16,4).putInt(12000)
        ByteBuffer.wrap(bytes,20,4).putInt(12000)
        assertNull(ScreenshotPayload.decode(Base64.getEncoder().encodeToString(bytes)))
    }
}
