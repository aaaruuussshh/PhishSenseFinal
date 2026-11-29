package com.phishsense.mobile.message.service

/** Suppresses notification re-delivery, while allowing a new message with the same URL. */
class RecentScanEvents(
    private val retentionMillis: Long = 10 * 60 * 1000L,
    private val capacity: Int = 1024,
    private val clock: () -> Long = { System.nanoTime() / 1_000_000 }
) {
    private val seen = LinkedHashMap<Pair<String, String>, Long>()

    @Synchronized
    fun claim(eventId: String, url: String): Boolean {
        val now = clock()
        val iterator = seen.entries.iterator()
        while (iterator.hasNext()) {
            if (now - iterator.next().value >= retentionMillis) iterator.remove()
        }
        val key = eventId to url
        if (seen.containsKey(key)) return false
        seen[key] = now
        while (seen.size > capacity) seen.remove(seen.keys.first())
        return true
    }
}
