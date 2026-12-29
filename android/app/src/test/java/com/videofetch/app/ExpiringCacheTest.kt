package com.videofetch.app

import java.util.concurrent.Callable
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class ExpiringCacheTest {
    private var time = 0L
    private fun cache(size: Int = 3) = ExpiringCache<String>(size, 100L) { time }

    @Test
    fun entriesAreForgottenWhenTheyExpire() {
        val cache = cache()
        cache["a"] = "1"
        time = 100L
        assertEquals("1", cache["a"])
        time = 101L
        assertNull(cache["a"])
    }

    @Test
    fun theOldestEntryLeavesWhenItIsFull() {
        val cache = cache()
        for (key in listOf("a", "b", "c")) cache[key] = key
        cache["a"] = "new"
        cache["d"] = "d"
        assertNull(cache["b"])
        assertEquals(listOf("new", "c", "d"), listOf("a", "c", "d").map { cache[it] })
    }

    @Test
    fun severalThreadsCanUseItAtOnce() {
        val cache = ExpiringCache<Int>(4, Long.MAX_VALUE)
        val pool = Executors.newFixedThreadPool(8)
        try {
            val go = CountDownLatch(1)
            val work = (0 until 8).map { thread ->
                pool.submit(Callable {
                    go.await()
                    repeat(20_000) { cache["${(it + thread) % 9}"] = it; cache["${it % 9}"] }
                })
            }
            go.countDown()
            work.forEach { it.get(20, TimeUnit.SECONDS) }
            assertEquals(4, (0 until 9).count { cache["$it"] != null })
        } finally {
            pool.shutdownNow()
        }
    }
}
