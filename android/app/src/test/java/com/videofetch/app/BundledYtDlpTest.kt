package com.videofetch.app

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder

class BundledYtDlpTest {
    @get:Rule
    val temp = TemporaryFolder()
    private val folder get() = File(temp.root, "yt-dlp")
    private val file get() = File(folder, "yt-dlp")
    private var savedVersion: String? = null

    /** Like the library: it only copies its yt-dlp if there is none. */
    private fun libraryInit() {
        if (!file.exists()) {
            folder.mkdirs()
            file.writeText("ours")
        }
    }

    private fun install(installed: String?, init: () -> Unit = ::libraryInit) =
        BundledYtDlp.install(folder, installed, "2026.12.12", init) { savedVersion = it }

    private fun putOnPhone(text: String) {
        folder.mkdirs()
        file.writeText(text)
    }

    @Test
    fun aNewInstallGetsOursAndRemembersTheVersion() {
        install(null)
        assertEquals("ours", file.readText())
        assertEquals("2026.12.12", savedVersion)
    }

    @Test
    fun anOldOneIsReplacedAfterUpdatingTheApp() {
        for (installed in listOf(null, "2025.11.12", "2026.12.06")) {
            savedVersion = null
            putOnPhone("old")
            install(installed)
            assertEquals("ours", file.readText())
            assertEquals("2026.12.12", savedVersion)
        }
    }

    @Test
    fun theSameOrANewerOneIsNotTouched() {
        for (installed in listOf("2026.12.12", "2027.01.03")) {
            putOnPhone("downloaded")
            install(installed)
            assertEquals("downloaded", file.readText())
            assertNull(savedVersion)
        }
    }

    @Test
    fun aMissingFileIsRestoredWhateverTheSavedVersionSays() {
        install("2027.01.03")
        assertEquals("ours", file.readText())
        assertEquals("2026.12.12", savedVersion)
    }

    @Test
    fun ifTheLibraryFailsTheNextStartTriesAgain() {
        putOnPhone("old")
        try {
            install("2025.11.12") { throw RuntimeException("no space") }
            fail("The error has to reach the app")
        } catch (e: RuntimeException) {
            assertEquals("no space", e.message)
        }
        assertNull(savedVersion)
        install("2025.11.12")
        assertEquals("ours", file.readText())
        assertEquals("2026.12.12", savedVersion)
    }

    @Test
    fun versionsAreComparedAsNumbers() {
        assertTrue(BundledYtDlp.isOlder(null, "2026.12.12"))
        assertTrue(BundledYtDlp.isOlder("2026.9.30", "2026.12.12"))
        assertTrue(BundledYtDlp.isOlder("2026.12.12", "2026.12.12.1"))
        assertFalse(BundledYtDlp.isOlder("2026.12.12", "2026.12.12"))
        assertFalse(BundledYtDlp.isOlder("2026.12.12.232955", "2026.12.12"))
    }
}
