package com.videofetch.app

import android.Manifest
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.LargeTopAppBar
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle

class MainActivity : ComponentActivity() {
    private lateinit var viewModel: DownloadViewModel

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q &&
            checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) != PackageManager.PERMISSION_GRANTED
        ) {
            requestPermissions(arrayOf(Manifest.permission.WRITE_EXTERNAL_STORAGE), 1)
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
            checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED
        ) {
            requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 2)
        }
        viewModel = ViewModelProvider(this)[DownloadViewModel::class.java]
        val sharedText = sharedText(intent)
        setContent {
            VideoFetchScreen(viewModel, sharedText)
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        sharedText(intent)?.let { viewModel.addSharedText(it) }
    }

    private fun sharedText(intent: Intent?): String? =
        if (intent?.action == Intent.ACTION_SEND) intent.getStringExtra(Intent.EXTRA_TEXT) else null
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun VideoFetchScreen(viewModel: DownloadViewModel, sharedText: String?) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val context = LocalContext.current
    LaunchedEffect(sharedText) {
        if (!sharedText.isNullOrBlank()) viewModel.consumeInitialShare(sharedText)
    }
    VideoFetchTheme(state.theme) {
        val colors = MaterialTheme.colorScheme
        val typography = MaterialTheme.typography
        val busy = state.downloading || state.updating
        Scaffold(
            containerColor = colors.background,
            topBar = {
                LargeTopAppBar(
                    title = {
                        Column {
                            Text(
                                text = "VideoFetch",
                                style = typography.headlineMedium,
                                fontWeight = FontWeight.SemiBold,
                            )
                            Text(
                                text = stringResource(R.string.tagline),
                                style = typography.bodyMedium,
                                color = colors.onSurfaceVariant,
                            )
                        }
                    },
                    actions = {
                        TextButton(
                            onClick = viewModel::updateYtDlp,
                            enabled = !busy,
                            modifier = Modifier.heightIn(min = 48.dp).padding(end = 6.dp),
                        ) {
                            Text(
                                text = stringResource(R.string.update_ytdlp),
                                style = typography.labelLarge,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                    },
                    colors = TopAppBarDefaults.largeTopAppBarColors(
                        containerColor = colors.background,
                        scrolledContainerColor = colors.surfaceContainer,
                        titleContentColor = colors.onBackground,
                    ),
                )
            },
        ) { padding ->
            Box(
                modifier = Modifier.fillMaxSize().padding(padding),
                contentAlignment = Alignment.TopCenter,
            ) {
                LazyColumn(
                    modifier = Modifier.widthIn(max = 720.dp).fillMaxSize(),
                    contentPadding = PaddingValues(horizontal = 16.dp, vertical = 8.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp),
                ) {
                    item {
                        LinksCard(
                            state = state,
                            onLinksChange = viewModel::updateLinks,
                            onAppend = viewModel::appendLinks,
                            onClear = viewModel::clearLinks,
                        )
                    }
                    item {
                        FormatCard(
                            state = state,
                            onFormat = viewModel::setFormat,
                            onQuality = viewModel::setQuality,
                            onPlaylist = viewModel::setPlaylist,
                        )
                    }
                    item {
                        SubtitlesCard(
                            state = state,
                            onSubtitles = viewModel::setSubtitles,
                            onLanguage = viewModel::setSubtitleLanguage,
                        )
                    }
                    item {
                        AppearanceCard(
                            state = state,
                            onTheme = viewModel::setTheme,
                        )
                    }
                    item {
                        ActionCard(
                            state = state,
                            onStart = viewModel::startDownload,
                            onCancel = viewModel::cancelDownload,
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun SectionTitle(text: String) {
    Text(
        text = text,
        style = MaterialTheme.typography.titleMedium,
        color = MaterialTheme.colorScheme.onSurface,
    )
}

@Composable
private fun SectionCard(content: @Composable ColumnScope.() -> Unit) {
    Card(
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceContainerLow,
        ),
        shape = RoundedCornerShape(24.dp),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(
            modifier = Modifier.padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
            content = content,
        )
    }
}

@Composable
private fun LinksCard(
    state: DownloadUiState,
    onLinksChange: (String) -> Unit,
    onAppend: (String) -> Unit,
    onClear: () -> Unit,
) {
    val context = LocalContext.current
    val colors = MaterialTheme.colorScheme
    val typography = MaterialTheme.typography
    val busy = state.downloading || state.updating
    SectionCard {
        SectionTitle(stringResource(R.string.links_title))
        Text(
            text = stringResource(R.string.links_hint),
            style = typography.bodyMedium,
            color = colors.onSurfaceVariant,
        )
        OutlinedTextField(
            value = state.linksInput,
            onValueChange = onLinksChange,
            enabled = !busy,
            modifier = Modifier.fillMaxWidth().heightIn(min = 150.dp),
            minLines = 4,
            shape = RoundedCornerShape(16.dp),
            textStyle = typography.bodyLarge,
            placeholder = {
                Text(
                    text = stringResource(R.string.links_hint),
                    style = typography.bodyMedium,
                    color = colors.onSurfaceVariant.copy(alpha = 0.75f),
                )
            },
        )
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            FilledTonalButton(
                onClick = {
                    val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                    val text = clipboard.primaryClip?.getItemAt(0)?.coerceToText(context)?.toString().orEmpty().trim()
                    if (text.isNotEmpty()) {
                        val links = UrlUtils.extractLinks(text)
                        onAppend(if (links.isNotEmpty()) links.joinToString("\n") else text)
                    }
                },
                enabled = !busy,
                modifier = Modifier.heightIn(min = 48.dp),
            ) { Text(stringResource(R.string.paste)) }
            OutlinedButton(
                onClick = onClear,
                enabled = !busy && state.linksInput.isNotEmpty(),
                modifier = Modifier.heightIn(min = 48.dp),
            ) { Text(stringResource(R.string.clear)) }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun FormatCard(
    state: DownloadUiState,
    onFormat: (VideoFormat) -> Unit,
    onQuality: (Quality) -> Unit,
    onPlaylist: (Boolean) -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    val typography = MaterialTheme.typography
    val busy = state.downloading || state.updating
    SectionCard {
        SectionTitle(stringResource(R.string.format_title))
        SegmentedChoice(
            options = listOf(
                stringResource(R.string.format_mp4) to VideoFormat.MP4,
                stringResource(R.string.format_mp3) to VideoFormat.MP3,
            ),
            selected = state.format,
            enabled = !busy,
            onSelect = onFormat,
        )
        Text(
            text = stringResource(R.string.editor_ready_note),
            style = typography.bodySmall,
            color = colors.onSurfaceVariant,
        )
        HorizontalDivider(color = colors.outlineVariant)
        SectionTitle(stringResource(R.string.quality_title))
        SegmentedChoice(
            options = listOf(
                stringResource(R.string.quality_720) to Quality.P720,
                stringResource(R.string.quality_1080) to Quality.P1080,
                stringResource(R.string.quality_best) to Quality.BEST,
            ),
            selected = state.quality,
            enabled = !busy && state.format == VideoFormat.MP4,
            onSelect = onQuality,
        )
        FlowRow(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalArrangement = Arrangement.spacedBy(4.dp),
        ) {
            FilterChip(
                selected = state.playlist,
                onClick = { onPlaylist(!state.playlist) },
                enabled = !busy,
                modifier = Modifier.heightIn(min = 48.dp),
                label = {
                    Text(
                        text = stringResource(R.string.playlist_toggle),
                        style = typography.labelLarge,
                    )
                },
            )
            Text(
                text = stringResource(R.string.playlist_hint),
                style = typography.bodySmall,
                color = colors.onSurfaceVariant,
                modifier = Modifier.padding(start = 4.dp),
            )
        }
    }
}

@Composable
private fun SubtitlesCard(
    state: DownloadUiState,
    onSubtitles: (Boolean) -> Unit,
    onLanguage: (SubtitleLanguage) -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    val typography = MaterialTheme.typography
    val busy = state.downloading || state.updating
    SectionCard {
        SectionTitle(stringResource(R.string.subtitles_title))
        Text(
            text = stringResource(R.string.subtitles_note),
            style = typography.bodySmall,
            color = colors.onSurfaceVariant,
        )
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(10.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            FilterChip(
                selected = state.subtitles,
                onClick = { onSubtitles(!state.subtitles) },
                enabled = !busy,
                modifier = Modifier.heightIn(min = 48.dp),
                label = { Text("SRT", style = typography.labelLarge, fontWeight = FontWeight.Bold) },
                colors = FilterChipDefaults.filterChipColors(labelColor = colors.error),
            )
            SegmentedChoice(
                options = listOf("ES" to SubtitleLanguage.ES, "EN" to SubtitleLanguage.EN),
                selected = state.subtitleLanguage,
                enabled = !busy && state.subtitles,
                onSelect = onLanguage,
                modifier = Modifier.weight(1f),
            )
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun AppearanceCard(state: DownloadUiState, onTheme: (AppTheme) -> Unit) {
    val typography = MaterialTheme.typography
    val busy = state.downloading || state.updating
    SectionCard {
        SectionTitle(stringResource(R.string.theme_title))
        FlowRow(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalArrangement = Arrangement.spacedBy(4.dp),
        ) {
            AppTheme.entries.forEach { theme ->
                val label = when (theme) {
                    AppTheme.LIGHT -> stringResource(R.string.theme_light)
                    AppTheme.DARK -> stringResource(R.string.theme_dark)
                    AppTheme.AMOLED -> stringResource(R.string.theme_amoled)
                    AppTheme.DYNAMIC -> stringResource(R.string.theme_dynamic)
                }
                FilterChip(
                    selected = state.theme == theme,
                    onClick = { onTheme(theme) },
                    enabled = !busy,
                    modifier = Modifier.heightIn(min = 48.dp),
                    label = { Text(label, style = typography.labelLarge) },
                )
            }
        }
    }
}

@Composable
private fun ActionCard(
    state: DownloadUiState,
    onStart: () -> Unit,
    onCancel: () -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    val typography = MaterialTheme.typography
    val busy = state.downloading || state.updating
    SectionCard {
        if (state.downloading) {
            LinearProgressIndicator(
                progress = { state.progress },
                modifier = Modifier.fillMaxWidth().height(6.dp),
                color = colors.primary,
                trackColor = colors.surfaceVariant,
            )
        }
        Text(
            text = state.status.ifBlank { stringResource(R.string.ready_status) },
            style = typography.bodyLarge,
            color = colors.onSurface,
            modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
        )
        if (state.downloading) {
            OutlinedButton(
                onClick = onCancel,
                modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp),
                shape = RoundedCornerShape(18.dp),
            ) { Text(stringResource(R.string.cancel), style = typography.labelLarge) }
        } else {
            Button(
                onClick = onStart,
                enabled = !busy,
                modifier = Modifier.fillMaxWidth().height(56.dp),
                shape = RoundedCornerShape(20.dp),
                colors = ButtonDefaults.buttonColors(
                    containerColor = colors.primary,
                    contentColor = colors.onPrimary,
                    disabledContainerColor = colors.surfaceVariant,
                    disabledContentColor = colors.onSurfaceVariant,
                ),
            ) {
                Text(
                    text = stringResource(R.string.download),
                    style = typography.titleMedium,
                    fontWeight = FontWeight.SemiBold,
                )
            }
        }
        if (state.log.isNotBlank()) {
            Surface(
                color = colors.surfaceContainerHighest,
                shape = RoundedCornerShape(16.dp),
                modifier = Modifier.fillMaxWidth(),
            ) {
                SelectionContainer {
                    Text(
                        text = state.log,
                        color = colors.onSurfaceVariant,
                        style = typography.bodySmall,
                        fontFamily = FontFamily.Monospace,
                        modifier = Modifier.padding(14.dp),
                    )
                }
            }
        }
        Text(
            text = stringResource(R.string.privacy_note),
            style = typography.bodySmall,
            color = colors.onSurfaceVariant,
        )
        Text(
            text = stringResource(R.string.version_label),
            style = typography.labelSmall,
            color = colors.onSurfaceVariant.copy(alpha = 0.8f),
        )
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun <T> SegmentedChoice(
    options: List<Pair<String, T>>,
    selected: T,
    enabled: Boolean,
    onSelect: (T) -> Unit,
    modifier: Modifier = Modifier,
) {
    SingleChoiceSegmentedButtonRow(
        modifier = modifier.fillMaxWidth().heightIn(min = 48.dp),
    ) {
        options.forEachIndexed { index, (label, value) ->
            SegmentedButton(
                selected = value == selected,
                onClick = { onSelect(value) },
                enabled = enabled,
                shape = SegmentedButtonDefaults.itemShape(index = index, count = options.size),
                modifier = Modifier.heightIn(min = 48.dp),
                label = {
                    Text(
                        text = label,
                        style = MaterialTheme.typography.labelLarge,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                },
            )
        }
    }
}
