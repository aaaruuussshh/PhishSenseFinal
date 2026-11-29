package com.phishsense.mobile.qr

import android.content.Context
import android.net.Uri
import androidx.core.content.FileProvider
import java.io.File

class QrPhotoProvider : FileProvider()

internal object QrPhotoCapture {
    private fun authority(context: Context) = "${context.packageName}.qr-photos"

    fun create(context: Context): Uri {
        val directory = File(context.cacheDir, "qr-photos").apply { mkdirs() }
        val photo = File.createTempFile("capture-", ".jpg", directory)
        return try {
            FileProvider.getUriForFile(context, authority(context), photo)
        } catch (error: IllegalArgumentException) {
            photo.delete()
            throw error
        }
    }

    fun discard(context: Context, uri: Uri) {
        if (uri.authority == authority(context)) {
            context.contentResolver.delete(uri, null, null)
        }
    }
}
