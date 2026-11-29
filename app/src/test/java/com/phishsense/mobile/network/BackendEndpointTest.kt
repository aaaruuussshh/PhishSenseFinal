package com.phishsense.mobile.network

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class BackendEndpointTest {
    @Test fun acceptsWirelessPrivateAddressAndAddsTrailingSlash() {
        assertEquals("http://192.168.1.20:8766/", BackendEndpoint.normalize(" http://192.168.1.20:8766 ", true))
        assertEquals("http://10.0.2.2:8766/", BackendEndpoint.normalize("http://10.0.2.2:8766", true))
    }

    @Test fun releaseRequiresHttpsAndSupportsHostedServer() {
        assertNull(BackendEndpoint.normalize("http://192.168.1.20:8766", false))
        assertEquals("https://api.example.com/", BackendEndpoint.normalize("https://api.example.com", false))
    }

    @Test fun rejectsCredentialsPathQueryFragmentAndPublicCleartext() {
        listOf("", "192.168.1.20", "ftp://example.com", "http://example.com",
            "https://name:secret@example.com", "https://example.com/api/",
            "https://example.com/?token=x", "https://example.com/#x").forEach {
            assertNull(it, BackendEndpoint.normalize(it, true))
        }
    }
}
