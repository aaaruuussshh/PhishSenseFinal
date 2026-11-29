package com.phishsense.mobile.message.service

import org.junit.Assert.*
import org.junit.Test

class RecentScanEventsTest {
    @Test fun repeatedMessageUpdatesProduceOneClaim() {
        val events = RecentScanEvents()
        assertTrue(events.claim("whatsapp:sender:123", "https://example.com"))
        repeat(4) { assertFalse(events.claim("whatsapp:sender:123", "https://example.com")) }
    }
    @Test fun newMessageAndNewUrlArePreserved() {
        val events = RecentScanEvents()
        assertTrue(events.claim("message1", "https://one.example"))
        assertTrue(events.claim("message2", "https://one.example"))
        assertTrue(events.claim("message1", "https://two.example"))
    }
    @Test fun retentionAndCapacityAreBounded() {
        var now = 0L
        val events = RecentScanEvents(retentionMillis = 100, capacity = 2, clock = { now })
        assertTrue(events.claim("1", "url"))
        assertFalse(events.claim("1", "url"))
        now = 100
        assertTrue(events.claim("1", "url"))
        assertTrue(events.claim("2", "url"))
        assertTrue(events.claim("3", "url"))
        assertTrue(events.claim("1", "url"))
    }
}
