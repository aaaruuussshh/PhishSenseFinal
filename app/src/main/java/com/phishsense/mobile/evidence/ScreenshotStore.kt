package com.phishsense.mobile.evidence

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.util.AtomicFile
import java.io.File
import java.nio.ByteBuffer
import java.util.Base64

object ScreenshotPayload {
    fun decode(value: String?): ByteArray? = runCatching {
        if (value.isNullOrBlank() || value.length > 7_000_000) return null
        val bytes = Base64.getDecoder().decode(value)
        if (bytes.size !in 24..5_000_000 || !bytes.take(8).toByteArray().contentEquals(byteArrayOf(-119,80,78,71,13,10,26,10))) return null
        val width=ByteBuffer.wrap(bytes,16,4).int
        val height=ByteBuffer.wrap(bytes,20,4).int
        if (width !in 1..12000 || height !in 1..12000 || width.toLong()*height>12_000_000) return null
        bytes
    }.getOrNull()
}

object ScreenshotStore {
    private fun file(context: Context, scanId: String): File {
        require(Regex("[a-zA-Z0-9-]{1,80}").matches(scanId))
        return File(File(context.filesDir,"scan_screenshots"), "$scanId.png")
    }
    fun save(context: Context, scanId: String, encoded: String?): Boolean {
        val bytes=ScreenshotPayload.decode(encoded) ?: return false
        val options=BitmapFactory.Options().apply { inJustDecodeBounds=true }
        BitmapFactory.decodeByteArray(bytes,0,bytes.size,options)
        if(options.outWidth<1 || options.outHeight<1) return false
        val target=file(context,scanId)
        target.parentFile?.mkdirs()
        val atomic=AtomicFile(target)
        val stream=atomic.startWrite()
        try { stream.write(bytes); atomic.finishWrite(stream) }
        catch(error: Exception) { atomic.failWrite(stream); throw error }
        return true
    }
    fun load(context: Context, scanId: String): Bitmap? = runCatching {
        val path=file(context,scanId)
        if(!path.isFile || path.length()>5_000_000) return null
        val options=BitmapFactory.Options().apply { inJustDecodeBounds=true }
        BitmapFactory.decodeFile(path.path,options)
        if(options.outWidth<1 || options.outHeight<1 || options.outWidth.toLong()*options.outHeight>12_000_000) return null
        options.inJustDecodeBounds=false
        options.inSampleSize=1
        while(options.outWidth/options.inSampleSize>1080) options.inSampleSize*=2
        BitmapFactory.decodeFile(path.path,options)
    }.getOrNull()
}
