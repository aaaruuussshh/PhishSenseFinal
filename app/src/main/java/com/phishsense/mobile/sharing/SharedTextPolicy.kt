package com.phishsense.mobile.sharing

import java.util.Locale

/** Shared text is untrusted input and never starts analysis by itself. */
object SharedTextPolicy {
    const val MAX_LENGTH = 16_384

    fun receive(action: String?, mimeType: String?, text: CharSequence?): String? {
        if (action !in setOf("android.intent.action.SEND", "android.intent.action.PROCESS_TEXT") ||
            mimeType?.substringBefore(';')?.trim()?.lowercase(Locale.ROOT) != "text/plain") return null
        val value = text?.toString()?.trim() ?: return null
        if (value.isEmpty()) return null
        // Keep an oversized share visible for correction, without retaining its body.
        if (value.length > MAX_LENGTH) return "Shared text is too long. Paste a single URL instead."
        return value
    }
}
