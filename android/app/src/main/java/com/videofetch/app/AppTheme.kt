package com.videofetch.app

import android.app.Activity
import android.content.Context
import android.content.ContextWrapper
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat

enum class AppTheme {
    LIGHT, DARK, AMOLED;

    companion object {
        fun fromStorage(value: String?): AppTheme =
            entries.firstOrNull { it.name.equals(value, ignoreCase = true) } ?: DARK

        fun storageKey(theme: AppTheme): String = theme.name.lowercase()
    }
}

data class VideoFetchPalette(
    val background: Color,
    val surface: Color,
    val field: Color,
    val raised: Color,
    val border: Color,
    val text: Color,
    val muted: Color,
    val accent: Color,
    val onAccent: Color,
    val accentText: Color,
    val success: Color,
    val warning: Color,
    val danger: Color,
    val isDark: Boolean,
)

private val LightPalette = VideoFetchPalette(
    background = Color(0xFFF4F4F5),
    surface = Color(0xFFFFFFFF),
    field = Color(0xFFFFFFFF),
    raised = Color(0xFFE9E9EE),
    border = Color(0xFFD4D4D8),
    text = Color(0xFF18181B),
    muted = Color(0xFF52525B),
    accent = Color(0xFFFF5A1F),
    onAccent = Color(0xFF0B0B0C),
    accentText = Color(0xFFB93A0B),
    success = Color(0xFF15803D),
    warning = Color(0xFFB45309),
    danger = Color(0xFFB91C1C),
    isDark = false,
)

private val DarkPalette = VideoFetchPalette(
    background = Color(0xFF0B0B0C),
    surface = Color(0xFF121214),
    field = Color(0xFF18181B),
    raised = Color(0xFF202024),
    border = Color(0xFF26262B),
    text = Color(0xFFF4F4F5),
    muted = Color(0xFFA1A1AA),
    accent = Color(0xFFFF5A1F),
    onAccent = Color(0xFF0B0B0C),
    accentText = Color(0xFFFF5A1F),
    success = Color(0xFF34D399),
    warning = Color(0xFFFBBF24),
    danger = Color(0xFFF87171),
    isDark = true,
)

private val AmoledPalette = VideoFetchPalette(
    background = Color(0xFF000000),
    surface = Color(0xFF070708),
    field = Color(0xFF0C0C0E),
    raised = Color(0xFF151518),
    border = Color(0xFF242429),
    text = Color(0xFFF4F4F5),
    muted = Color(0xFFA1A1AA),
    accent = Color(0xFFFF5A1F),
    onAccent = Color(0xFF000000),
    accentText = Color(0xFFFF5A1F),
    success = Color(0xFF34D399),
    warning = Color(0xFFFBBF24),
    danger = Color(0xFFF87171),
    isDark = true,
)

fun paletteFor(theme: AppTheme): VideoFetchPalette = when (theme) {
    AppTheme.LIGHT -> LightPalette
    AppTheme.DARK -> DarkPalette
    AppTheme.AMOLED -> AmoledPalette
}

val LocalVideoFetchPalette = staticCompositionLocalOf { DarkPalette }

private fun schemeFor(palette: VideoFetchPalette): ColorScheme {
    val base = if (palette.isDark) {
        darkColorScheme(
            primary = palette.accent,
            onPrimary = palette.onAccent,
            secondary = palette.accent,
            onSecondary = palette.onAccent,
            secondaryContainer = palette.accent,
            onSecondaryContainer = palette.onAccent,
            tertiary = palette.accent,
            onTertiary = palette.onAccent,
            background = palette.background,
            onBackground = palette.text,
            surface = palette.surface,
            onSurface = palette.text,
            surfaceVariant = palette.field,
            onSurfaceVariant = palette.muted,
            surfaceTint = palette.accent,
            inverseSurface = palette.text,
            inverseOnSurface = palette.background,
            error = palette.danger,
            onError = Color.Black,
            outline = palette.border,
            outlineVariant = palette.border,
            scrim = Color.Black,
        )
    } else {
        lightColorScheme(
            primary = palette.accent,
            onPrimary = palette.onAccent,
            secondary = palette.accent,
            onSecondary = palette.onAccent,
            secondaryContainer = palette.accent,
            onSecondaryContainer = palette.onAccent,
            tertiary = palette.accent,
            onTertiary = palette.onAccent,
            background = palette.background,
            onBackground = palette.text,
            surface = palette.surface,
            onSurface = palette.text,
            surfaceVariant = palette.field,
            onSurfaceVariant = palette.muted,
            surfaceTint = palette.accent,
            inverseSurface = palette.text,
            inverseOnSurface = palette.background,
            error = palette.danger,
            onError = Color.White,
            outline = palette.border,
            outlineVariant = palette.border,
            scrim = Color.Black,
        )
    }
    return base.copy(
        surfaceContainer = palette.surface,
        surfaceContainerLow = palette.surface,
        surfaceContainerLowest = palette.background,
        surfaceContainerHigh = palette.raised,
        surfaceContainerHighest = palette.raised,
        surfaceBright = palette.surface,
        surfaceDim = palette.background,
    )
}

private tailrec fun Context.findActivity(): Activity? = when (this) {
    is Activity -> this
    is ContextWrapper -> baseContext.findActivity()
    else -> null
}

@Composable
fun VideoFetchTheme(theme: AppTheme, content: @Composable () -> Unit) {
    val palette = paletteFor(theme)
    val colorScheme = schemeFor(palette)
    val view = LocalView.current
    if (!view.isInEditMode) {
        SideEffect {
            val window = view.context.findActivity()?.window ?: return@SideEffect
            WindowCompat.getInsetsController(window, view).apply {
                isAppearanceLightStatusBars = !palette.isDark
                isAppearanceLightNavigationBars = !palette.isDark
            }
        }
    }
    CompositionLocalProvider(LocalVideoFetchPalette provides palette) {
        MaterialTheme(colorScheme = colorScheme, content = content)
    }
}
