package com.videofetch.app

/** A small cache that forgets old entries. It can be used from several threads at once. */
internal class ExpiringCache<V : Any>(
    private val maxSize: Int,
    private val maxAgeMillis: Long,
    private val now: () -> Long = System::currentTimeMillis,
) {
    private class Entry<V>(val value: V, val savedAt: Long)

    // Oldest first: put() always moves the key to the end.
    private val entries = LinkedHashMap<String, Entry<V>>()

    @Synchronized
    operator fun get(key: String): V? {
        val entry = entries[key] ?: return null
        if (now() - entry.savedAt > maxAgeMillis) {
            entries.remove(key)
            return null
        }
        return entry.value
    }

    @Synchronized
    operator fun set(key: String, value: V) {
        entries.remove(key)
        entries[key] = Entry(value, now())
        while (entries.size > maxSize) entries.remove(entries.keys.first())
    }
}
