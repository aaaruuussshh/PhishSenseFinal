package com.phishsense.mobile

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class NotificationPermissionPolicyTest {
    @Test fun preAndroid13DoesNotRequestRuntimePostingPermission() {
        assertFalse(NotificationPermissionPolicy.shouldRequest(32, false, false))
        assertFalse(NotificationPermissionPolicy.shouldRequest(30, false, false))
    }

    @Test fun firstLaunchOnAndroid13OrLaterRequestsMissingPermission() {
        assertTrue(NotificationPermissionPolicy.shouldRequest(33, false, false))
        assertTrue(NotificationPermissionPolicy.shouldRequest(35, false, false))
    }

    @Test fun grantedPermissionDoesNotPromptAgain() {
        assertFalse(NotificationPermissionPolicy.shouldRequest(33, true, false))
    }

    @Test fun priorDenialDoesNotPromptOnRelaunchOrRecreation() {
        assertFalse(NotificationPermissionPolicy.shouldRequest(33, false, true))
        assertFalse(NotificationPermissionPolicy.shouldRequest(35, false, true))
    }
}
