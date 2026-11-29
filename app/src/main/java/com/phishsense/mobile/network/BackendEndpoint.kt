package com.phishsense.mobile.network

import okhttp3.HttpUrl.Companion.toHttpUrlOrNull

/** Validate the server address without opening it or resolving DNS. */
object BackendEndpoint {
    fun normalize(value: String, allowLocalHttp: Boolean): String? {
        val raw = value.trim()
        if (raw.isEmpty()) return null
        val url = raw.toHttpUrlOrNull() ?: return null
        if (url.username.isNotEmpty() || url.password.isNotEmpty() ||
            url.query != null || url.fragment != null || url.encodedPath != "/") return null
        if (url.scheme != "https" && !(allowLocalHttp && isLocalHost(url.host))) return null
        return url.toString()
    }

    private fun isLocalHost(host: String): Boolean {
        if (host == "localhost" || host == "::1") return true
        val parts = host.split('.').map { it.toIntOrNull() ?: return false }
        if (parts.size != 4 || parts.any { it !in 0..255 }) return false
        return parts[0] == 10 || parts[0] == 127 ||
            (parts[0] == 192 && parts[1] == 168) ||
            (parts[0] == 172 && parts[1] in 16..31)
    }
}
