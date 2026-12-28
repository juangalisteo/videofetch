package com.videofetch.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class AppThemeTest {
    @Test
    fun parsesStoredTheme() {
        assertEquals(AppTheme.DARK, AppTheme.fromStorage(null))
        assertEquals(AppTheme.LIGHT, AppTheme.fromStorage("light"))
        assertEquals(AppTheme.AMOLED, AppTheme.fromStorage("AMOLED"))
        assertEquals(AppTheme.DARK, AppTheme.fromStorage("unknown"))
        assertEquals("amoled", AppTheme.storageKey(AppTheme.AMOLED))
    }

    @Test
    fun palettesAreDistinct() {
        val light = paletteFor(AppTheme.LIGHT)
        val dark = paletteFor(AppTheme.DARK)
        val amoled = paletteFor(AppTheme.AMOLED)
        assertFalse(light.isDark)
        assertTrue(dark.isDark)
        assertTrue(amoled.isDark)
        assertNotEquals(light.background, dark.background)
        assertNotEquals(dark.background, amoled.background)
    }
}
