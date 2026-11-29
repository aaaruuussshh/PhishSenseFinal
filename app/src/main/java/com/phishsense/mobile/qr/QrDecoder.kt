package com.phishsense.mobile.qr

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import com.google.zxing.BinaryBitmap
import com.google.zxing.DecodeHintType
import com.google.zxing.RGBLuminanceSource
import com.google.zxing.ReaderException
import com.google.zxing.common.HybridBinarizer
import com.google.zxing.multi.qrcode.QRCodeMultiReader
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withContext
import java.io.ByteArrayOutputStream
import java.io.IOException
import java.io.InputStream
import java.util.Locale

/** The payload is an approved web URL only; raw Wi-Fi/password/contact payloads are never returned. */
data class QrDecodeResult(val payload: String? = null, val error: String? = null)

/** Local image decoding only. No camera, network, image persistence or payload logging. */
object QrDecoder {
    internal const val MAX_IMAGE_BYTES = 12 * 1024 * 1024
    internal const val MAX_PIXELS = 4_000_000
    private val supportedTypes = setOf("image/png", "image/jpeg", "image/webp")
    private const val NO_CODE = "No readable QR code was found. Choose a clear PNG, JPEG or WebP image with one complete QR code."

    suspend fun decode(context: Context, uri: Uri): QrDecodeResult = withContext(Dispatchers.IO) {
        if (!uri.scheme.equals("content", ignoreCase = true)) {
            return@withContext failure("Choose an image using the Android image picker, or share an image to PhishSense.")
        }
        try {
            val resolver = context.contentResolver
            val declaredType = resolver.getType(uri)?.lowercase(Locale.ROOT)
            if (declaredType != null && declaredType !in supportedTypes && declaredType != "application/octet-stream") {
                return@withContext failure("Unsupported image type. Choose a PNG, JPEG or WebP image.")
            }
            val bytes = resolver.openInputStream(uri)?.use { input ->
                currentCoroutineContext().ensureActive()
                readImageBytes(input)
            } ?: return@withContext failure("The selected image could not be opened. Choose it again.")
            currentCoroutineContext().ensureActive()
            val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
            BitmapFactory.decodeByteArray(bytes, 0, bytes.size, bounds)
            if (bounds.outMimeType !in supportedTypes || bounds.outWidth <= 0 || bounds.outHeight <= 0 ||
                bounds.outWidth > 65_535 || bounds.outHeight > 65_535 ||
                bounds.outWidth.toLong() * bounds.outHeight > 200_000_000L) {
                return@withContext failure("The image is invalid, unsupported or too large to decode safely.")
            }
            val options = BitmapFactory.Options().apply {
                inSampleSize = sampleSizeFor(bounds.outWidth, bounds.outHeight)
                inPreferredConfig = Bitmap.Config.ARGB_8888
                inScaled = false
            }
            val bitmap = BitmapFactory.decodeByteArray(bytes, 0, bytes.size, options)
                ?: return@withContext failure("The selected image could not be decoded.")
            try {
                currentCoroutineContext().ensureActive()
                val pixelCount = bitmap.width.toLong() * bitmap.height
                if (pixelCount <= 0 || pixelCount > MAX_PIXELS || bitmap.width > 4096 || bitmap.height > 4096) {
                    return@withContext failure("The image could not be reduced to a safe decoding size.")
                }
                val pixels = IntArray(pixelCount.toInt())
                bitmap.getPixels(pixels, 0, bitmap.width, 0, 0, bitmap.width, bitmap.height)
                currentCoroutineContext().ensureActive()
                decodePixels(bitmap.width, bitmap.height, pixels)
            } finally {
                bitmap.recycle()
            }
        } catch (_: ImageTooLargeException) {
            failure("The image exceeds the 12 MB limit. Choose a smaller image.")
        } catch (_: SecurityException) {
            failure("Image access expired or was denied. Choose the image again.")
        } catch (_: IOException) {
            failure("The selected image could not be read. Choose it again.")
        } catch (_: IllegalArgumentException) {
            failure("The selected image is invalid or unsupported.")
        }
    }

    /** Bounds are inspected before allocating a bitmap; powers of two suit BitmapFactory sampling. */
    internal fun sampleSizeFor(width: Int, height: Int): Int {
        require(width > 0 && height > 0)
        var sample = 1
        while ((width.toLong() + sample - 1) / sample * ((height.toLong() + sample - 1) / sample) > MAX_PIXELS ||
            (width.toLong() + sample - 1) / sample > 4096 || (height.toLong() + sample - 1) / sample > 4096) {
            sample *= 2
        }
        return sample
    }

    /** Reads one provider stream once, bounding compressed bytes even if its reported size is false. */
    internal fun readImageBytes(input: InputStream, limit: Int = MAX_IMAGE_BYTES): ByteArray {
        require(limit > 0)
        val output = ByteArrayOutputStream(minOf(16_384, limit))
        val buffer = ByteArray(8192)
        var total = 0
        while (true) {
            val count = input.read(buffer)
            if (count < 0) break
            if (count == 0) {
                val singleByte = input.read()
                if (singleByte < 0) break
                if (total == limit) throw ImageTooLargeException()
                output.write(singleByte)
                total++
                continue
            }
            if (count > limit - total) throw ImageTooLargeException()
            output.write(buffer, 0, count)
            total += count
        }
        return output.toByteArray()
    }

    /** Pure RGB path permits real ZXing decoding tests without an Android bitmap or device. */
    internal fun decodePixels(width: Int, height: Int, pixels: IntArray): QrDecodeResult {
        val count = width.toLong() * height
        if (width <= 0 || height <= 0 || width > 4096 || height > 4096 || count > MAX_PIXELS || count != pixels.size.toLong()) {
            return failure("Invalid QR image dimensions.")
        }
        // ZXing ignores alpha. Composite transparent PNG backgrounds onto white in place.
        for (index in pixels.indices) {
            val value = pixels[index]
            val alpha = value ushr 24
            if (alpha != 255) {
                fun composite(channel: Int) = (channel * alpha + 255 * (255 - alpha) + 127) / 255
                pixels[index] = (255 shl 24) or (composite(value shr 16 and 255) shl 16) or
                    (composite(value shr 8 and 255) shl 8) or composite(value and 255)
            }
        }
        val source = RGBLuminanceSource(width, height, pixels)
        val hints = mapOf<DecodeHintType, Any>(DecodeHintType.TRY_HARDER to true)
        val reader = QRCodeMultiReader()
        val results = try {
            reader.decodeMultiple(BinaryBitmap(HybridBinarizer(source)), hints)
        } catch (_: ReaderException) {
            try {
                reader.decodeMultiple(BinaryBitmap(HybridBinarizer(source.invert())), hints)
            } catch (_: ReaderException) {
                return failure(NO_CODE)
            }
        } finally {
            reader.reset()
        }
        if (results.isEmpty()) return failure(NO_CODE)
        if (results.size > 1) return failure("More than one QR code was found. Crop the image to one code and choose it again.")
        val policy = QrPayloadPolicy.inspect(results.singleOrNull()?.text)
        return QrDecodeResult(payload = policy.url, error = policy.error ?: if (policy.url == null) NO_CODE else null)
    }

    internal class ImageTooLargeException : IOException()
    private fun failure(message: String) = QrDecodeResult(error = message)
}
