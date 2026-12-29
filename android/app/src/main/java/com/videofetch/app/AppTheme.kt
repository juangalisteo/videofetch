package com.videofetch.app

import android.app.Activity
import android.content.Context
import android.content.ContextWrapper
import android.os.Build
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.dynamicDarkColorScheme
import androidx.compose.material3.dynamicLightColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.material3.Typography
import androidx.compose.runtime.Composable
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.core.view.WindowCompat

enum class AppTheme {
    LIGHT, DARK, AMOLED, DYNAMIC;

    companion object {
        fun fromStorage(value: String?): AppTheme =
            entries.firstOrNull { it.name.equals(value, ignoreCase = true) } ?: DARK

        fun storageKey(theme: AppTheme): String = theme.name.lowercase()
    }
}

private fun brandColorScheme(theme: AppTheme): ColorScheme {
    return when (theme) {
        AppTheme.LIGHT -> lightColorScheme(
            primary = Color(0xFFB93A0B),
            onPrimary = Color(0xFFFFFFFF),
            primaryContainer = Color(0xFFFFDBCB),
            onPrimaryContainer = Color(0xFF3A1200),
            secondary = Color(0xFF8B4F3F),
            onSecondary = Color(0xFFFFFFFF),
            secondaryContainer = Color(0xFFFF5A1F),
            onSecondaryContainer = Color(0xFF0B0B0C),
            tertiary = Color(0xFF4A6B3F),
            onTertiary = Color(0xFFFFFFFF),
            tertiaryContainer = Color(0xFFD8E8C8),
            onTertiaryContainer = Color(0xFF16260F),
            background = Color(0xFFF9F6F4),
            onBackground = Color(0xFF1D1B1A),
            surface = Color(0xFFF9F6F4),
            onSurface = Color(0xFF1D1B1A),
            surfaceVariant = Color(0xFFEDE5E0),
            onSurfaceVariant = Color(0xFF4F453F),
            surfaceTint = Color(0xFFB93A0B),
            inverseSurface = Color(0xFF322F2D),
            inverseOnSurface = Color(0xFFF5EFED),
            inversePrimary = Color(0xFFFFB59B),
            error = Color(0xFFB3261E),
            onError = Color(0xFFFFFFFF),
            errorContainer = Color(0xFFF9DEDC),
            onErrorContainer = Color(0xFF410E0B),
            outline = Color(0xFF81756F),
            outlineVariant = Color(0xFFD3C4BD),
            scrim = Color.Black,
            surfaceBright = Color(0xFFFCF8F6),
            surfaceDim = Color(0xFFDCD6D2),
            surfaceContainerLowest = Color(0xFFFFFFFF),
            surfaceContainerLow = Color(0xFFFFFFFF),
            surfaceContainer = Color(0xFFF3EEEB),
            surfaceContainerHigh = Color(0xFFEDE7E3),
            surfaceContainerHighest = Color(0xFFE7E0DC),
        )
        AppTheme.AMOLED -> darkColorScheme(
            primary = Color(0xFFFF5A1F),
            onPrimary = Color(0xFF000000),
            primaryContainer = Color(0xFF3A1405),
            onPrimaryContainer = Color(0xFFFFDBCB),
            secondary = Color(0xFFFFB59B),
            onSecondary = Color(0xFF561F0A),
            secondaryContainer = Color(0xFFFF5A1F),
            onSecondaryContainer = Color(0xFF000000),
            tertiary = Color(0xFF34D399),
            onTertiary = Color(0xFF003824),
            tertiaryContainer = Color(0xFF0C3B2C),
            onTertiaryContainer = Color(0xFFB9F5D8),
            background = Color(0xFF000000),
            onBackground = Color(0xFFF4F4F5),
            surface = Color(0xFF000000),
            onSurface = Color(0xFFF4F4F5),
            surfaceVariant = Color(0xFF1A1A1D),
            onSurfaceVariant = Color(0xFFC4C4CE),
            surfaceTint = Color(0xFFFF5A1F),
            inverseSurface = Color(0xFFF4F4F5),
            inverseOnSurface = Color(0xFF0B0B0C),
            inversePrimary = Color(0xFFFFB59B),
            error = Color(0xFFF2B8B5),
            onError = Color(0xFF601410),
            errorContainer = Color(0xFF8C1D18),
            onErrorContainer = Color(0xFFF9DEDC),
            outline = Color(0xFF8A8A95),
            outlineVariant = Color(0xFF2A2A30),
            scrim = Color.Black,
            surfaceBright = Color(0xFF242428),
            surfaceDim = Color(0xFF000000),
            surfaceContainerLowest = Color(0xFF000000),
            surfaceContainerLow = Color(0xFF070708),
            surfaceContainer = Color(0xFF0B0B0D),
            surfaceContainerHigh = Color(0xFF121214),
            surfaceContainerHighest = Color(0xFF1A1A1D),
        )
        else -> darkColorScheme(
            primary = Color(0xFFFF5A1F),
            onPrimary = Color(0xFF0B0B0C),
            primaryContainer = Color(0xFF4A1C0A),
            onPrimaryContainer = Color(0xFFFFDBCB),
            secondary = Color(0xFFFFB59B),
            onSecondary = Color(0xFF561F0A),
            secondaryContainer = Color(0xFFFF5A1F),
            onSecondaryContainer = Color(0xFF0B0B0C),
            tertiary = Color(0xFF34D399),
            onTertiary = Color(0xFF003824),
            tertiaryContainer = Color(0xFF0C3B2C),
            onTertiaryContainer = Color(0xFFB9F5D8),
            background = Color(0xFF0B0B0C),
            onBackground = Color(0xFFF4F4F5),
            surface = Color(0xFF0B0B0C),
            onSurface = Color(0xFFF4F4F5),
            surfaceVariant = Color(0xFF1C1C20),
            onSurfaceVariant = Color(0xFFC4C4CE),
            surfaceTint = Color(0xFFFF5A1F),
            inverseSurface = Color(0xFFF4F4F5),
            inverseOnSurface = Color(0xFF0B0B0C),
            inversePrimary = Color(0xFFFFB59B),
            error = Color(0xFFF2B8B5),
            onError = Color(0xFF601410),
            errorContainer = Color(0xFF8C1D18),
            onErrorContainer = Color(0xFFF9DEDC),
            outline = Color(0xFF8A8A95),
            outlineVariant = Color(0xFF2E2E33),
            scrim = Color.Black,
            surfaceBright = Color(0xFF2B2B30),
            surfaceDim = Color(0xFF0B0B0C),
            surfaceContainerLowest = Color(0xFF070708),
            surfaceContainerLow = Color(0xFF121214),
            surfaceContainer = Color(0xFF161619),
            surfaceContainerHigh = Color(0xFF202024),
            surfaceContainerHighest = Color(0xFF2A2A2F),
        )
    }
}

val OutfitFamily = FontFamily(
    Font(R.font.outfit_regular, FontWeight.Normal),
    Font(R.font.outfit_medium, FontWeight.Medium),
    Font(R.font.outfit_semibold, FontWeight.SemiBold),
    Font(R.font.outfit_bold, FontWeight.Bold),
)

val RobotoMonoFamily = FontFamily(
    Font(R.font.roboto_mono_regular, FontWeight.Normal),
    Font(R.font.roboto_mono_semibold, FontWeight.SemiBold),
)

private val baseTypography = Typography()

private val VideoFetchTypography = Typography(
    displayLarge = baseTypography.displayLarge.copy(fontFamily = OutfitFamily),
    displayMedium = baseTypography.displayMedium.copy(fontFamily = OutfitFamily),
    displaySmall = baseTypography.displaySmall.copy(fontFamily = OutfitFamily),
    headlineLarge = baseTypography.headlineLarge.copy(fontFamily = OutfitFamily),
    headlineMedium = baseTypography.headlineMedium.copy(fontFamily = OutfitFamily),
    headlineSmall = baseTypography.headlineSmall.copy(fontFamily = OutfitFamily),
    titleLarge = baseTypography.titleLarge.copy(fontFamily = OutfitFamily),
    titleMedium = baseTypography.titleMedium.copy(fontFamily = OutfitFamily),
    titleSmall = baseTypography.titleSmall.copy(fontFamily = OutfitFamily),
    bodyLarge = baseTypography.bodyLarge.copy(fontFamily = OutfitFamily),
    bodyMedium = baseTypography.bodyMedium.copy(fontFamily = OutfitFamily),
    bodySmall = baseTypography.bodySmall.copy(fontFamily = OutfitFamily),
    labelLarge = baseTypography.labelLarge.copy(fontFamily = OutfitFamily),
    labelMedium = baseTypography.labelMedium.copy(fontFamily = OutfitFamily),
    labelSmall = baseTypography.labelSmall.copy(fontFamily = OutfitFamily),
)

@Composable
fun VideoFetchTheme(theme: AppTheme, content: @Composable () -> Unit) {
    val context = LocalContext.current
    val systemDark = isSystemInDarkTheme()
    val colorScheme = remember(theme, systemDark, context) {
        when (theme) {
            AppTheme.DYNAMIC -> {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                    if (systemDark) dynamicDarkColorScheme(context) else dynamicLightColorScheme(context)
                } else {
                    brandColorScheme(if (systemDark) AppTheme.DARK else AppTheme.LIGHT)
                }
            }
            else -> brandColorScheme(theme)
        }
    }
    val darkTheme = remember(colorScheme) { colorScheme.background.luminance() < 0.5f }
    val view = LocalView.current
    if (!view.isInEditMode) {
        SideEffect {
            val window = view.context.findActivity()?.window ?: return@SideEffect
            WindowCompat.getInsetsController(window, view).apply {
                isAppearanceLightStatusBars = !darkTheme
                isAppearanceLightNavigationBars = !darkTheme
            }
        }
    }
    MaterialTheme(colorScheme = colorScheme, typography = VideoFetchTypography, content = content)
}

internal tailrec fun Context.findActivity(): Activity? = when (this) {
    is Activity -> this
    is ContextWrapper -> baseContext.findActivity()
    else -> null
}
