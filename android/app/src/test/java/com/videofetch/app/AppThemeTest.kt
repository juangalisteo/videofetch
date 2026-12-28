package com.videofetch.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class AppThemeTest {
    @Test
    fun parsesAllFourStoredThemes() {
        assertEquals(4, AppTheme.entries.size)
        assertEquals(AppTheme.DARK, AppTheme.fromStorage(null))
        assertEquals(AppTheme.LIGHT, AppTheme.fromStorage("light"))
        assertEquals(AppTheme.AMOLED, AppTheme.fromStorage("AMOLED"))
        assertEquals(AppTheme.DYNAMIC, AppTheme.fromStorage("dynamic"))
        assertEquals(AppTheme.DARK, AppTheme.fromStorage("unknown"))
        assertEquals("dynamic", AppTheme.storageKey(AppTheme.DYNAMIC))
    }
}
