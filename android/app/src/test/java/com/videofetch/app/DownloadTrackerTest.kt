package com.videofetch.app

import java.util.concurrent.Callable
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

class DownloadTrackerTest {
    // The tracker is shared by the whole process: leave it idle for the other tests.
    @Before
    @After
    fun reset() = DownloadTracker.finish("", 0, emptyList(), true)

    @Test
    fun aSecondDownloadCannotStartWhileOneIsRunning() {
        assertTrue(DownloadTracker.tryBegin("first"))
        DownloadTracker.report(progress = 0.5f)
        assertFalse(DownloadTracker.tryBegin("second"))
        assertEquals(DownloadStatus(running = true, progress = 0.5f, status = "first"), DownloadTracker.state.value)
        DownloadTracker.finish("done", 1, emptyList(), false)
        assertTrue(DownloadTracker.tryBegin("second"))
    }

    @Test
    fun onlyOneOfManySimultaneousStartsWins() {
        val pool = Executors.newFixedThreadPool(8)
        try {
            repeat(200) {
                val go = CountDownLatch(1)
                val starts = (1..8).map { pool.submit(Callable { go.await(); DownloadTracker.tryBegin("$it") }) }
                go.countDown()
                assertEquals(1, starts.count { it.get() })
                DownloadTracker.finish("", 0, emptyList(), false)
            }
        } finally {
            pool.shutdownNow()
        }
    }

    @Test
    fun aNewDownloadForgetsTheResultOfTheLastOne() {
        DownloadTracker.tryBegin("first")
        DownloadTracker.report(progress = 1f)
        DownloadTracker.finish("failed", 1, listOf("a"), false)
        assertEquals(DownloadStatus(false, 1f, "failed", 1, listOf("a"), false), DownloadTracker.state.value)
        DownloadTracker.tryBegin("second")
        assertEquals(DownloadStatus(running = true, status = "second"), DownloadTracker.state.value)
    }

    @Test
    fun cancellingResetsTheProgressBar() {
        DownloadTracker.tryBegin("first")
        DownloadTracker.report(progress = 0.7f)
        DownloadTracker.finish("cancelled", 0, emptyList(), true)
        assertEquals(0f, DownloadTracker.state.value.progress)
    }
}
