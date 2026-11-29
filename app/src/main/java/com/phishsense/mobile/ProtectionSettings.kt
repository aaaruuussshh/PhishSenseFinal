package com.phishsense.mobile

import android.content.Context

class ProtectionSettings(context: Context) {
    private val preferences = context.getSharedPreferences("protection_settings", Context.MODE_PRIVATE)

    var lightModeEnabled: Boolean
        get() = preferences.getBoolean(LIGHT_MODE, BuildConfig.DEFAULT_LIGHT_MODE)
        set(value) = preferences.edit().putBoolean(LIGHT_MODE, value).apply()

    var liveProtectionEnabled: Boolean
        get() = preferences.getBoolean(LIVE_PROTECTION, true)
        set(value) = preferences.edit().putBoolean(LIVE_PROTECTION, value).apply()

    var notificationPermissionRequested: Boolean
        get() = preferences.getBoolean(NOTIFICATION_PERMISSION_REQUESTED, false)
        set(value) = preferences.edit().putBoolean(NOTIFICATION_PERMISSION_REQUESTED, value).apply()

    var backendBaseUrl: String
        get() = preferences.getString(BACKEND_BASE_URL, BuildConfig.PHISHSENSE_BACKEND_BASE_URL).orEmpty()
        set(value) = preferences.edit().putString(BACKEND_BASE_URL, value).apply()

    var backendAccessKey: String
        get() = preferences.getString(BACKEND_ACCESS_KEY, "").orEmpty()
        set(value) = preferences.edit().putString(BACKEND_ACCESS_KEY, value).apply()

    private companion object {
        const val LIGHT_MODE = "light_mode"
        const val LIVE_PROTECTION = "live_protection"
        const val NOTIFICATION_PERMISSION_REQUESTED = "notification_permission_requested"
        const val BACKEND_BASE_URL = "backend_base_url"
        const val BACKEND_ACCESS_KEY = "backend_access_key"
    }
}
