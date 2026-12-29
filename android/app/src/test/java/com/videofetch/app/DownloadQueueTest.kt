package com.videofetch.app

import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.awaitCancellation
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withTimeout
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.Test

class DownloadQueueTest {
    private fun queueOf(vararg links: String) = ActiveDownload(
        links.toList(), VideoFormat.MP4, Quality.BEST, false, SubtitleLanguage.ES, false,
    )

    /** Keeps the queue in memory and lets each test decide what a download does. */
    private class FakeBackend(var stored: ActiveDownload?) : DownloadBackend {
        val events = mutableListOf<String>()
        var onPrepare: suspend () -> String? = { null }
        var onDownload: (String) -> Unit = {}
        val storedLinks get() = stored?.links

        override suspend fun prepare() = onPrepare()
        override fun load() = stored
        override fun save(queue: ActiveDownload) {
            stored = queue
            events += "save ${queue.links}"
        }
        override fun clear() {
            stored = null
            events += "clear"
        }
        override fun download(url: String, queue: ActiveDownload): List<String> {
            events += "download $url"
            onDownload(url)
            return listOf("$url.mp4")
        }
        override fun onStart(position: Int, total: Int) {
            events += "start $position/$total"
        }
        override fun onSaved(url: String, files: List<String>) {
            events += "saved $files"
        }
        override fun onFailed(url: String, error: Exception) {
            events += "failed $url: ${error.message}"
        }
        val downloads get() = events.filter { it.startsWith("download ") }.map { it.substringAfter(' ') }
    }

    /** Runs the queue to its end and returns the result, checking it is reported only once. */
    private fun run(backend: FakeBackend, queue: DownloadQueue = DownloadQueue(backend)): QueueResult {
        val results = mutableListOf<QueueResult>()
        runBlocking { withTimeout(5_000) { queue.run { results += it } } }
        return results.single()
    }

    /** Runs the queue in another thread, like the service, and calls [during] in the first download. */
    private fun runAndInterrupt(
        backend: FakeBackend,
        queue: DownloadQueue,
        during: (stop: () -> Unit) -> Unit,
    ): QueueResult = runBlocking {
        val started = CountDownLatch(1)
        val stopped = CountDownLatch(1)
        backend.onDownload = {
            started.countDown()
            assertTrue(stopped.await(5, TimeUnit.SECONDS))
            throw DownloadStoppedException()
        }
        val result = CompletableDeferred<QueueResult>()
        val job = launch(Dispatchers.IO) { queue.run { result.complete(it) } }
        assertTrue(started.await(5, TimeUnit.SECONDS))
        during { job.cancel() }
        stopped.countDown()
        withTimeout(5_000) { result.await() }
    }

    @Test
    fun downloadsEveryLinkInOrderAndForgetsTheQueue() {
        val backend = FakeBackend(queueOf("a", "b"))
        assertEquals(QueueResult(2, emptyList(), false, null), run(backend))
        assertEquals(
            listOf(
                "start 1/2", "download a", "save [b]", "saved [a.mp4]",
                "start 2/2", "download b", "save []", "saved [b.mp4]",
                "clear",
            ),
            backend.events,
        )
    }

    @Test
    fun aFailedLinkDoesNotStopTheRest() {
        val backend = FakeBackend(queueOf("a", "b", "c"))
        backend.onDownload = { if (it == "b") throw RuntimeException("404") }
        assertEquals(QueueResult(2, listOf("b"), false, null), run(backend))
        assertEquals(listOf("a", "b", "c"), backend.downloads)
        assertTrue("failed b: 404" in backend.events)
        assertNull(backend.stored)
    }

    @Test
    fun cancellingStopsAndForgetsTheRest() {
        val backend = FakeBackend(queueOf("a", "b"))
        val queue = DownloadQueue(backend)
        val result = runAndInterrupt(backend, queue) { stop ->
            queue.cancel()
            stop()
        }
        assertEquals(QueueResult(0, emptyList(), true, null), result)
        assertEquals(listOf("a"), backend.downloads)
        assertNull(backend.stored)
    }

    @Test
    fun cancellingBetweenLinksDoesNotStartTheNextOne() {
        val backend = FakeBackend(queueOf("a", "b"))
        val queue = DownloadQueue(backend)
        backend.onDownload = { queue.cancel() }
        assertEquals(QueueResult(1, emptyList(), true, null), run(backend, queue))
        assertEquals(listOf("a"), backend.downloads)
        assertNull(backend.stored)
    }

    @Test
    fun ifAndroidStopsTheAppOnlyThePendingLinksAreResumed() {
        val backend = FakeBackend(queueOf("a", "b", "c"))
        val queue = DownloadQueue(backend)
        backend.onDownload = { if (it == "b") throw DownloadStoppedException() }
        assertEquals(QueueResult(1, emptyList(), true, null), run(backend, queue))
        assertEquals(listOf("b", "c"), backend.storedLinks)

        backend.events.clear()
        backend.onDownload = {}
        assertEquals(QueueResult(2, emptyList(), false, null), run(backend))
        assertEquals(listOf("b", "c"), backend.downloads)
        assertNull(backend.stored)
    }

    @Test
    fun stoppingTheServiceKeepsTheQueue() {
        val backend = FakeBackend(queueOf("a", "b"))
        val result = runAndInterrupt(backend, DownloadQueue(backend)) { stop -> stop() }
        assertTrue(result.interrupted)
        assertEquals(listOf("a", "b"), backend.storedLinks)
        assertFalse("clear" in backend.events)
    }

    @Test
    fun pausingKeepsTheQueueAndSaysSo() {
        val backend = FakeBackend(queueOf("a", "b"))
        val queue = DownloadQueue(backend)
        val result = runAndInterrupt(backend, queue) { stop ->
            queue.pause()
            stop()
        }
        assertEquals(QueueResult(0, emptyList(), true, null, paused = true), result)
        assertEquals(listOf("a", "b"), backend.storedLinks)
    }

    @Test
    fun pausingBetweenLinksKeepsOnlyTheRest() {
        val backend = FakeBackend(queueOf("a", "b"))
        val queue = DownloadQueue(backend)
        backend.onDownload = { queue.pause() }
        assertEquals(QueueResult(1, emptyList(), true, null, paused = true), run(backend, queue))
        assertEquals(listOf("b"), backend.storedLinks)
    }

    @Test
    fun pausingWhenTheLastLinkEndsIsANormalEnd() {
        val backend = FakeBackend(queueOf("a"))
        val queue = DownloadQueue(backend)
        backend.onDownload = { queue.pause() }
        assertEquals(QueueResult(1, emptyList(), false, null), run(backend, queue))
        assertNull(backend.stored)
    }

    @Test
    fun cancellingWinsOverPausing() {
        val backend = FakeBackend(queueOf("a", "b"))
        val queue = DownloadQueue(backend)
        val result = runAndInterrupt(backend, queue) { stop ->
            queue.pause()
            queue.cancel()
            stop()
        }
        assertEquals(QueueResult(0, emptyList(), true, null), result)
        assertNull(backend.stored)
    }

    @Test
    fun aDownloadThatEndsAfterTheServiceStopsIsNotRepeated() = runBlocking {
        val backend = FakeBackend(queueOf("a", "b"))
        val result = CompletableDeferred<QueueResult>()
        val started = CountDownLatch(1)
        val stopped = CountDownLatch(1)
        backend.onDownload = {
            started.countDown()
            stopped.await(5, TimeUnit.SECONDS)
        }
        val job = launch(Dispatchers.IO) { DownloadQueue(backend).run { result.complete(it) } }
        assertTrue(started.await(5, TimeUnit.SECONDS))
        job.cancel()
        stopped.countDown()
        assertEquals(QueueResult(1, emptyList(), true, null), withTimeout(5_000) { result.await() })
        assertEquals(listOf("a"), backend.downloads)
        assertEquals(listOf("b"), backend.storedLinks)
    }

    @Test
    fun ifTheEngineCannotStartTheQueueIsKept() {
        val backend = FakeBackend(queueOf("a"))
        backend.onPrepare = { "no space" }
        assertEquals(QueueResult(0, emptyList(), false, "no space"), run(backend))
        assertEquals(listOf("a"), backend.storedLinks)
        assertTrue(backend.events.isEmpty())
    }

    @Test
    fun cancellingWhileTheEngineStartsForgetsTheQueue() = runBlocking {
        val backend = FakeBackend(queueOf("a"))
        val queue = DownloadQueue(backend)
        val preparing = CompletableDeferred<Unit>()
        backend.onPrepare = {
            preparing.complete(Unit)
            awaitCancellation()
        }
        val result = CompletableDeferred<QueueResult>()
        val job = launch(Dispatchers.IO) { queue.run { result.complete(it) } }
        withTimeout(5_000) { preparing.await() }
        queue.cancel()
        job.cancel()
        assertEquals(QueueResult(0, emptyList(), true, null), withTimeout(5_000) { result.await() })
        assertTrue(backend.downloads.isEmpty())
        assertNull(backend.stored)
    }

    @Test
    fun withoutASavedQueueItJustEnds() {
        assertEquals(QueueResult(0, emptyList(), false, null), run(FakeBackend(null)))
    }

    @Test
    fun theQueueIsForgottenBeforeReportingTheEnd() {
        // Otherwise a new download started right away could lose its saved queue.
        val backend = FakeBackend(queueOf("a"))
        runBlocking { DownloadQueue(backend).run { assertNull(backend.stored) } }
    }

    // ── yt-dlp clients ──

    private fun clientsTried(vararg errors: String?): Pair<List<String?>, String?> {
        val tried = mutableListOf<String?>()
        var retries = 0
        val message = try {
            tryClients(listOf("main", "backup"), true, { retries++ }) { client ->
                tried += client
                errors[tried.size - 1]
            }
            null
        } catch (e: RuntimeException) {
            e.message
        }
        assertEquals(tried.size - 1, retries)
        return tried to message
    }

    @Test
    fun theBackupClientIsOnlyUsedForErrorsItCanAvoid() {
        assertEquals(listOf("main") to null, clientsTried(null))
        assertEquals(listOf("main") to "Video unavailable", clientsTried("Video unavailable"))
        assertEquals(listOf("main", "backup") to null, clientsTried("HTTP Error 429", null))
    }

    @Test
    fun ifEveryClientFailsTheFirstErrorIsReported() {
        assertEquals(listOf("main", "backup") to "HTTP Error 429", clientsTried("HTTP Error 429", "other"))
    }

    @Test
    fun longErrorsAreCutButStillRecognised() {
        val error = "HTTP Error 429" + "x".repeat(1_000)
        val (tried, message) = clientsTried(error, "other")
        assertEquals(listOf("main", "backup"), tried)
        assertEquals(400, message?.length)
    }

    @Test
    fun aStoppedDownloadDoesNotTryTheBackupClient() {
        var calls = 0
        try {
            tryClients(listOf("main", "backup"), true, {}) {
                calls++
                throw DownloadStoppedException()
            }
            fail("It should have stopped")
        } catch (_: DownloadStoppedException) {
        }
        assertEquals(1, calls)
    }
}
