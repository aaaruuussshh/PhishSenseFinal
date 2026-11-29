package com.phishsense.mobile.qr

import com.google.zxing.BarcodeFormat
import com.google.zxing.EncodeHintType
import com.google.zxing.qrcode.QRCodeWriter
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.ByteArrayInputStream

class QrDecoderTest {
    private fun pixels(payload: String, size: Int = 300): IntArray {
        val matrix = QRCodeWriter().encode(payload, BarcodeFormat.QR_CODE, size, size,
            mapOf(EncodeHintType.CHARACTER_SET to "UTF-8"))
        return IntArray(size * size) { index -> if (matrix[index % size, index / size]) 0xFF000000.toInt() else -1 }
    }

    @Test fun actuallyDecodesGeneratedQrRgbPixelsAndPreservesUrl() {
        val url = "https://example.com/docs/a%2Fb?lang=en&next=%2Faccount#part"
        val result = QrDecoder.decodePixels(300, 300, pixels(url))
        assertNull(result.error, result.error)
        assertEquals(url, result.payload)
    }

    @Test fun invertedQrAlsoDecodesWithoutOpeningAnything() {
        val inverted = pixels("https://example.com/inspect").map { it xor 0x00FFFFFF }.toIntArray()
        assertEquals("https://example.com/inspect", QrDecoder.decodePixels(300, 300, inverted).payload)
    }

    @Test fun transparentPngBackgroundIsCompositedOntoWhiteForDecoding() {
        val transparent = pixels("https://example.com/transparent").map { if (it == -1) 0 else it }.toIntArray()
        assertEquals("https://example.com/transparent", QrDecoder.decodePixels(300, 300, transparent).payload)
    }

    @Test fun wifiCredentialsNeverLeaveDecoder() {
        val result = QrDecoder.decodePixels(300, 300, pixels("WIFI:T:WPA;S:Office;P:TOP_SECRET_429;;"))
        assertNull(result.payload)
        assertNotNull(result.error)
        assertFalse(result.toString().contains("TOP_SECRET_429"))
    }

    @Test fun rejectsTwoQrCodesInOneImage() {
        val left = pixels("https://a.example/", 250)
        val right = pixels("https://b.example/", 250)
        val combined = IntArray(550 * 300) { -1 }
        for (y in 0 until 250) for (x in 0 until 250) {
            combined[(y + 25) * 550 + x] = left[y * 250 + x]
            combined[(y + 25) * 550 + x + 300] = right[y * 250 + x]
        }
        val result = QrDecoder.decodePixels(550, 300, combined)
        assertNull(result.payload)
        assertTrue(result.error.orEmpty().contains("More than one QR"))
    }

    @Test fun blankPixelsAndWrongBufferDimensionsFailClosed() {
        assertNull(QrDecoder.decodePixels(300, 300, IntArray(90_000) { -1 }).payload)
        assertNull(QrDecoder.decodePixels(300, 300, IntArray(10)).payload)
        assertNull(QrDecoder.decodePixels(-1, 300, IntArray(0)).payload)
    }

    @Test fun veryLargeImageBoundsSelectSafeSampleBeforeBitmapAllocation() {
        listOf(8000 to 6000, 48_000 to 3000, 1 to 65_535).forEach { (width, height) ->
            val sample = QrDecoder.sampleSizeFor(width, height)
            val sampledWidth = (width.toLong() + sample - 1) / sample
            val sampledHeight = (height.toLong() + sample - 1) / sample
            assertTrue(sampledWidth * sampledHeight <= QrDecoder.MAX_PIXELS)
            assertTrue(sampledWidth <= 4096 && sampledHeight <= 4096)
        }
    }

    @Test fun boundedReadAcceptsExactLimitAndRejectsAnExtraByte() {
        assertEquals(12, QrDecoder.readImageBytes(ByteArrayInputStream(ByteArray(12)), 12).size)
        try {
            QrDecoder.readImageBytes(ByteArrayInputStream(ByteArray(13)), 12)
            throw AssertionError("Oversize image should fail closed")
        } catch (_: QrDecoder.ImageTooLargeException) {
            // The provider size is not trusted: the actual stream is bounded.
        }
    }
}
