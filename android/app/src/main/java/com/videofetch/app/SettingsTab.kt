package com.videofetch.app

import android.content.Intent
import android.net.Uri
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Share
import androidx.compose.material.icons.filled.Star
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.ListItem
import androidx.compose.material3.ListItemDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.Dp
import kotlinx.coroutines.launch

private enum class SettingsSheet { FORMAT, QUALITY, SUBTITLE_LANGUAGE, THEME }

/** Blur needs Android 12, and the AMOLED theme keeps its bars pure black. */
internal fun blurAvailable(theme: AppTheme): Boolean =
    theme != AppTheme.AMOLED && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S

@Immutable
internal data class SettingsUiState(
    val format: VideoFormat,
    val quality: Quality,
    val subtitles: Boolean,
    val subtitleLanguage: SubtitleLanguage,
    val theme: AppTheme,
    val cookiesAvailable: Boolean,
    val cookiesEnabled: Boolean,
    val blurEnabled: Boolean,
    val autoUpdateYtDlp: Boolean,
    val updating: Boolean,
    val tiktokSearchEnabled: Boolean,
)

@Composable
internal fun SettingsTab(
    topPadding: Dp,
    state: SettingsUiState,
    busy: Boolean,
    viewModel: DownloadViewModel,
) {
    val colors = MaterialTheme.colorScheme
    val context = LocalContext.current
    val cookiePicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) viewModel.importCookies(uri)
    }
    val formatLabel = stringResource(
        if (state.format == VideoFormat.MP4) R.string.format_mp4 else R.string.format_mp3
    )
    val qualityLabel = stringResource(
        when (state.quality) {
            Quality.P720 -> R.string.quality_720
            Quality.P1080 -> R.string.quality_1080
            Quality.BEST -> R.string.quality_best
        }
    )
    val languageLabel = stringResource(
        if (state.subtitleLanguage == SubtitleLanguage.ES) R.string.language_es else R.string.language_en
    )
    val themeLabel = stringResource(
        when (state.theme) {
            AppTheme.LIGHT -> R.string.theme_light
            AppTheme.DARK -> R.string.theme_dark
            AppTheme.AMOLED -> R.string.theme_amoled
            AppTheme.DYNAMIC -> R.string.theme_dynamic
        }
    )
    var activeSheet by remember { mutableStateOf<SettingsSheet?>(null) }

    Column(
        modifier = Modifier
            .widthIn(max = 720.dp)
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(start = 16.dp, end = 16.dp, top = topPadding, bottom = 128.dp),
        verticalArrangement = Arrangement.spacedBy(4.dp),
    ) {
            SettingsSectionHeader(stringResource(R.string.settings_download))

            SettingsGroup {
                SettingClickRow(
                    icon = Icons.Filled.PlayArrow,
                    title = stringResource(R.string.format_title),
                    value = formatLabel,
                    enabled = !busy,
                    onClick = { activeSheet = SettingsSheet.FORMAT },
                )
                GroupDivider()
                SettingClickRow(
                    icon = Icons.Filled.Star,
                    title = stringResource(R.string.quality_title),
                    value = if (state.format == VideoFormat.MP4) {
                        qualityLabel
                    } else {
                        stringResource(R.string.quality_mp4_only)
                    },
                    enabled = !busy && state.format == VideoFormat.MP4,
                    onClick = { activeSheet = SettingsSheet.QUALITY },
                )
                GroupDivider()
                SettingSwitchRow(
                    icon = Icons.AutoMirrored.Filled.List,
                    title = stringResource(R.string.subtitles_title),
                    supporting = if (state.subtitles) {
                        languageLabel
                    } else {
                        stringResource(R.string.subtitles_off)
                    },
                    checked = state.subtitles,
                    enabled = !busy,
                    onCheckedChange = viewModel::setSubtitles,
                )
                if (state.subtitles) {
                    GroupDivider()
                    SettingClickRow(
                        icon = null,
                        leadingText = state.subtitleLanguage.name,
                        title = stringResource(R.string.subtitle_language_title),
                        value = languageLabel,
                        enabled = !busy,
                        onClick = { activeSheet = SettingsSheet.SUBTITLE_LANGUAGE },
                    )
                }
            }

            SettingsSectionHeader(stringResource(R.string.cookies_section))

            SettingsGroup {
                ListItem(
                    headlineContent = {
                        Text(
                            text = stringResource(R.string.cookies_import),
                            style = MaterialTheme.typography.bodyLarge,
                            color = colors.onSurface,
                        )
                    },
                    supportingContent = {
                        Text(
                            text = if (state.cookiesAvailable) {
                                stringResource(R.string.cookies_imported_file)
                            } else {
                                stringResource(R.string.cookies_import_summary)
                            },
                            style = MaterialTheme.typography.bodySmall,
                            color = colors.onSurfaceVariant,
                        )
                    },
                    leadingContent = {
                        Icon(
                            imageVector = Icons.Filled.Lock,
                            contentDescription = null,
                            tint = colors.onSurfaceVariant,
                        )
                    },
                    trailingContent = {
                        TextButton(
                            onClick = { cookiePicker.launch(arrayOf("*/*")) },
                            enabled = !busy,
                            modifier = Modifier.heightIn(min = 48.dp),
                        ) {
                            Text(
                                text = stringResource(
                                    if (state.cookiesAvailable) R.string.cookies_change else R.string.cookies_choose
                                ),
                                style = MaterialTheme.typography.labelLarge,
                            )
                        }
                    },
                    colors = ListItemDefaults.colors(containerColor = Color.Transparent),
                    modifier = Modifier.heightIn(min = 64.dp),
                )
                if (state.cookiesAvailable) {
                    GroupDivider()
                    SettingSwitchRow(
                        icon = Icons.Filled.Lock,
                        title = stringResource(R.string.cookies_use),
                        supporting = stringResource(R.string.cookies_use_summary),
                        checked = state.cookiesEnabled,
                        enabled = !busy,
                        onCheckedChange = viewModel::setCookiesEnabled,
                    )
                    GroupDivider()
                    ListItem(
                        headlineContent = {
                            Text(
                                text = stringResource(R.string.cookies_remove),
                                style = MaterialTheme.typography.bodyLarge,
                                color = colors.onSurface,
                            )
                        },
                        leadingContent = {
                            Icon(
                                imageVector = Icons.Filled.Delete,
                                contentDescription = null,
                                tint = colors.onSurfaceVariant,
                            )
                        },
                        trailingContent = {
                            TextButton(
                                onClick = viewModel::removeCookies,
                                enabled = !busy,
                                modifier = Modifier.heightIn(min = 48.dp),
                            ) {
                                Text(
                                    text = stringResource(R.string.cookies_remove_action),
                                    style = MaterialTheme.typography.labelLarge,
                                )
                            }
                        },
                        colors = ListItemDefaults.colors(containerColor = Color.Transparent),
                        modifier = Modifier.heightIn(min = 64.dp),
                    )
                }
            }

            SettingsSectionHeader(stringResource(R.string.appearance_title))

            SettingsGroup {
                SettingClickRow(
                    icon = null,
                    leadingSwatch = true,
                    title = stringResource(R.string.theme_title),
                    value = themeLabel,
                    enabled = !busy,
                    onClick = { activeSheet = SettingsSheet.THEME },
                )
                GroupDivider()
                SettingSwitchRow(
                    icon = Icons.AutoMirrored.Filled.List,
                    title = stringResource(R.string.blur_title),
                    supporting = stringResource(
                        when {
                            Build.VERSION.SDK_INT < Build.VERSION_CODES.S -> R.string.blur_needs_android_12
                            !blurAvailable(state.theme) -> R.string.blur_unavailable_amoled
                            else -> R.string.blur_summary
                        }
                    ),
                    checked = state.blurEnabled && blurAvailable(state.theme),
                    enabled = !busy && blurAvailable(state.theme),
                    onCheckedChange = viewModel::setBlurEnabled,
                )
            }

            SettingsSectionHeader(stringResource(R.string.settings_engine))

            SettingsGroup {
                SettingSwitchRow(
                    icon = Icons.Filled.Refresh,
                    title = stringResource(R.string.auto_update_ytdlp),
                    supporting = stringResource(R.string.auto_update_summary),
                    checked = state.autoUpdateYtDlp,
                    enabled = !busy,
                    onCheckedChange = viewModel::setAutoUpdateYtDlp,
                )
                GroupDivider()
                SettingUpdateRow(
                    title = stringResource(R.string.update_ytdlp),
                    supporting = if (state.updating) {
                        stringResource(R.string.updating_ytdlp)
                    } else {
                        stringResource(R.string.update_now_summary)
                    },
                    loading = state.updating,
                    enabled = !busy,
                    onUpdate = viewModel::updateYtDlp,
                )
            }

            SettingsSectionHeader(stringResource(R.string.settings_experimental))

            SettingsGroup {
                SettingSwitchRow(
                    icon = Icons.Filled.Search,
                    title = stringResource(R.string.tiktok_search_title),
                    supporting = stringResource(R.string.tiktok_search_summary),
                    checked = state.tiktokSearchEnabled,
                    enabled = !busy,
                    onCheckedChange = viewModel::setTikTokSearchEnabled,
                )
            }

            SettingsSectionHeader(stringResource(R.string.about_title))

            SettingsGroup {
                ListItem(
                    headlineContent = {
                        Text(
                            text = stringResource(R.string.app_name),
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.SemiBold,
                            color = colors.onSurface,
                        )
                    },
                    supportingContent = {
                        Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                            Text(
                                text = stringResource(R.string.about_license),
                                style = MaterialTheme.typography.bodySmall,
                                color = colors.onSurfaceVariant,
                            )
                            Text(
                                text = stringResource(R.string.version_label),
                                style = MaterialTheme.typography.labelSmall,
                                color = colors.onSurfaceVariant,
                            )
                        }
                    },
                    leadingContent = {
                        Image(
                            painter = painterResource(R.drawable.ic_videofetch_mark),
                            contentDescription = null,
                            modifier = Modifier.size(44.dp),
                        )
                    },
                    colors = ListItemDefaults.colors(containerColor = Color.Transparent),
                    modifier = Modifier.heightIn(min = 76.dp),
                )
                GroupDivider()
                ListItem(
                    headlineContent = {
                        Text(
                            text = stringResource(R.string.about_source),
                            style = MaterialTheme.typography.bodyLarge,
                            color = colors.onSurface,
                        )
                    },
                    supportingContent = {
                        Text(
                            text = stringResource(R.string.about_source_url),
                            style = MaterialTheme.typography.bodySmall,
                            color = colors.onSurfaceVariant,
                        )
                    },
                    leadingContent = {
                        Icon(
                            imageVector = Icons.Filled.Share,
                            contentDescription = null,
                            tint = colors.onSurfaceVariant,
                        )
                    },
                    trailingContent = {
                        Icon(
                            imageVector = Icons.AutoMirrored.Filled.KeyboardArrowRight,
                            contentDescription = null,
                            tint = colors.onSurfaceVariant,
                        )
                    },
                    colors = ListItemDefaults.colors(containerColor = Color.Transparent),
                    modifier = Modifier
                        .heightIn(min = 64.dp)
                        .clickable {
                            context.startActivity(
                                Intent(
                                    Intent.ACTION_VIEW,
                                    Uri.parse("https://github.com/juangalisteo/videofetch"),
                                )
                            )
                        },
                )
                GroupDivider()
                ListItem(
                    headlineContent = {
                        Text(
                            text = stringResource(R.string.about_authors),
                            style = MaterialTheme.typography.bodyLarge,
                            color = colors.onSurface,
                        )
                    },
                    supportingContent = {
                        Text(
                            text = stringResource(R.string.about_authors_names),
                            style = MaterialTheme.typography.bodySmall,
                            color = colors.onSurfaceVariant,
                        )
                    },
                    leadingContent = {
                        Icon(
                            imageVector = Icons.Filled.Info,
                            contentDescription = null,
                            tint = colors.onSurfaceVariant,
                        )
                    },
                    colors = ListItemDefaults.colors(containerColor = Color.Transparent),
                    modifier = Modifier.heightIn(min = 64.dp),
                )
            }

    }

    activeSheet?.let { sheet ->
        when (sheet) {
            SettingsSheet.FORMAT -> ChoiceSheet(
                title = stringResource(R.string.format_title),
                options = listOf(
                    stringResource(R.string.format_mp4) to VideoFormat.MP4,
                    stringResource(R.string.format_mp3) to VideoFormat.MP3,
                ),
                selected = state.format,
                onSelect = {
                    viewModel.setFormat(it)
                    activeSheet = null
                },
                onDismiss = { activeSheet = null },
            )
            SettingsSheet.QUALITY -> ChoiceSheet(
                title = stringResource(R.string.quality_title),
                options = listOf(
                    stringResource(R.string.quality_720) to Quality.P720,
                    stringResource(R.string.quality_1080) to Quality.P1080,
                    stringResource(R.string.quality_best) to Quality.BEST,
                ),
                selected = state.quality,
                onSelect = {
                    viewModel.setQuality(it)
                    activeSheet = null
                },
                onDismiss = { activeSheet = null },
            )
            SettingsSheet.SUBTITLE_LANGUAGE -> ChoiceSheet(
                title = stringResource(R.string.subtitle_language_title),
                options = listOf(
                    stringResource(R.string.language_es) to SubtitleLanguage.ES,
                    stringResource(R.string.language_en) to SubtitleLanguage.EN,
                ),
                selected = state.subtitleLanguage,
                onSelect = {
                    viewModel.setSubtitleLanguage(it)
                    activeSheet = null
                },
                onDismiss = { activeSheet = null },
            )
            SettingsSheet.THEME -> ChoiceSheet(
                title = stringResource(R.string.theme_title),
                options = listOf(
                    stringResource(R.string.theme_light) to AppTheme.LIGHT,
                    stringResource(R.string.theme_dark) to AppTheme.DARK,
                    stringResource(R.string.theme_amoled) to AppTheme.AMOLED,
                    stringResource(R.string.theme_dynamic) to AppTheme.DYNAMIC,
                ),
                selected = state.theme,
                onSelect = {
                    viewModel.setTheme(it)
                    activeSheet = null
                },
                onDismiss = { activeSheet = null },
            )
        }
    }
}

@Composable
private fun SettingsSectionHeader(text: String) {
    Text(
        text = text,
        style = MaterialTheme.typography.labelLarge,
        color = MaterialTheme.colorScheme.primary,
        modifier = Modifier.padding(start = 8.dp, top = 12.dp, bottom = 6.dp),
    )
}

@Composable
private fun SettingsGroup(content: @Composable ColumnScope.() -> Unit) {
    Surface(
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        shape = RoundedCornerShape(24.dp),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(content = content)
    }
}

@Composable
private fun GroupDivider() {
    HorizontalDivider(
        modifier = Modifier.padding(start = 56.dp),
        color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.6f),
    )
}

@Composable
private fun SettingClickRow(
    icon: ImageVector?,
    title: String,
    value: String,
    enabled: Boolean,
    onClick: () -> Unit,
    leadingText: String? = null,
    leadingSwatch: Boolean = false,
) {
    val colors = MaterialTheme.colorScheme
    val leading: @Composable (() -> Unit)? = when {
        leadingSwatch -> {
            {
                Surface(
                    shape = CircleShape,
                    color = colors.primary,
                    border = BorderStroke(1.dp, colors.outlineVariant),
                    modifier = Modifier.size(24.dp),
                ) {}
            }
        }
        leadingText != null -> {
            {
                Surface(
                    shape = RoundedCornerShape(6.dp),
                    color = colors.surfaceContainerHighest,
                    modifier = Modifier.size(24.dp),
                ) {
                    Box(contentAlignment = Alignment.Center) {
                        Text(
                            text = leadingText,
                            style = MaterialTheme.typography.labelSmall,
                            color = colors.onSurfaceVariant,
                        )
                    }
                }
            }
        }
        icon != null -> {
            {
                Icon(
                    imageVector = icon,
                    contentDescription = null,
                    tint = colors.onSurfaceVariant,
                )
            }
        }
        else -> null
    }
    ListItem(
        headlineContent = {
            Text(
                text = title,
                style = MaterialTheme.typography.bodyLarge,
                color = if (enabled) colors.onSurface else colors.onSurfaceVariant.copy(alpha = 0.5f),
            )
        },
        supportingContent = {
            Text(
                text = value,
                style = MaterialTheme.typography.bodyMedium,
                color = if (enabled) colors.onSurfaceVariant else colors.onSurfaceVariant.copy(alpha = 0.5f),
            )
        },
        leadingContent = leading,
        trailingContent = {
            Icon(
                imageVector = Icons.AutoMirrored.Filled.KeyboardArrowRight,
                contentDescription = null,
                tint = if (enabled) colors.onSurfaceVariant else colors.onSurfaceVariant.copy(alpha = 0.5f),
            )
        },
        colors = ListItemDefaults.colors(containerColor = Color.Transparent),
        modifier = Modifier
            .fillMaxWidth()
            .heightIn(min = 64.dp)
            .clickable(enabled = enabled, onClick = onClick),
    )
}

@Composable
private fun SettingSwitchRow(
    icon: ImageVector,
    title: String,
    supporting: String,
    checked: Boolean,
    enabled: Boolean,
    onCheckedChange: (Boolean) -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    ListItem(
        headlineContent = {
            Text(
                text = title,
                style = MaterialTheme.typography.bodyLarge,
                color = if (enabled) colors.onSurface else colors.onSurfaceVariant.copy(alpha = 0.5f),
            )
        },
        supportingContent = {
            Text(
                text = supporting,
                style = MaterialTheme.typography.bodySmall,
                color = colors.onSurfaceVariant,
            )
        },
        leadingContent = {
            Icon(
                imageVector = icon,
                contentDescription = null,
                tint = colors.onSurfaceVariant,
            )
        },
        trailingContent = {
            Switch(
                checked = checked,
                onCheckedChange = null,
                enabled = enabled,
            )
        },
        colors = ListItemDefaults.colors(containerColor = Color.Transparent),
        modifier = Modifier
            .fillMaxWidth()
            .heightIn(min = 64.dp)
            .toggleable(
                value = checked,
                enabled = enabled,
                role = Role.Switch,
                onValueChange = onCheckedChange,
            ),
    )
}

@Composable
private fun SettingUpdateRow(
    title: String,
    supporting: String,
    loading: Boolean,
    enabled: Boolean,
    onUpdate: () -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    ListItem(
        headlineContent = {
            Text(
                text = title,
                style = MaterialTheme.typography.bodyLarge,
                color = colors.onSurface,
            )
        },
        supportingContent = {
            Text(
                text = supporting,
                style = MaterialTheme.typography.bodySmall,
                color = colors.onSurfaceVariant,
                modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
            )
        },
        leadingContent = {
            Icon(
                imageVector = Icons.Filled.Refresh,
                contentDescription = null,
                tint = colors.onSurfaceVariant,
            )
        },
        trailingContent = {
            if (loading) {
                CircularProgressIndicator(
                    modifier = Modifier.size(24.dp),
                    strokeWidth = 2.dp,
                )
            } else {
                TextButton(
                    onClick = onUpdate,
                    enabled = enabled,
                    modifier = Modifier.heightIn(min = 48.dp),
                ) {
                    Text(
                        text = stringResource(R.string.update_now),
                        style = MaterialTheme.typography.labelLarge,
                    )
                }
            }
        },
        colors = ListItemDefaults.colors(containerColor = Color.Transparent),
        modifier = Modifier.heightIn(min = 64.dp),
    )
}
