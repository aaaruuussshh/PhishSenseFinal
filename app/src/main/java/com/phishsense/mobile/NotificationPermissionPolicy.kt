package com.phishsense.mobile

object NotificationPermissionPolicy {
    fun shouldRequest(apiLevel: Int, permissionGranted: Boolean, alreadyRequested: Boolean): Boolean =
        apiLevel >= 33 && !permissionGranted && !alreadyRequested
}
