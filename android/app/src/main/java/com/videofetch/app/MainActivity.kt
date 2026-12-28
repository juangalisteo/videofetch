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
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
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

@Composable
private fun VideoFetchScreen(viewModel: DownloadViewModel, sharedText: String?) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val context = LocalContext.current
    LaunchedEffect(sharedText) {
        if (!sharedText.isNullOrBlank()) viewModel.consumeInitialShare(sharedText)
    }
    VideoFetchTheme(state.theme) {
        val palette = LocalVideoFetchPalette.current
        Scaffold(containerColor = palette.background) { padding ->
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(padding),
                contentAlignment = Alignment.TopCenter,
            ) {
                Column(
                    modifier = Modifier
                        .widthIn(max = 720.dp)
                        .fillMaxHeight()
                        .verticalScroll(rememberScrollState())
                        .padding(horizontal = 18.dp, vertical = 16.dp),
                    verticalArrangement = Arrangement.spacedBy(14.dp),
                ) {
                    Header(
                        palette = palette,
                        onUpdateYtDlp = viewModel::updateYtDlp,
                        enabled = !state.downloading && !state.updating,
                    )
                    Card(
                        colors = CardDefaults.cardColors(containerColor = palette.surface),
                        border = BorderStroke(1.dp, palette.border),
                        shape = RoundedCornerShape(20.dp),
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Column(
                            modifier = Modifier.padding(16.dp),
                            verticalArrangement = Arrangement.spacedBy(10.dp),
                        ) {
                            SectionTitle(stringResource(R.string.links_title), palette)
                            Text(
                                text = stringResource(R.string.links_hint),
                                color = palette.muted,
                                fontSize = 12.sp,
                            )
                            OutlinedTextField(
                                value = state.linksInput,
                                onValueChange = viewModel::updateLinks,
                                enabled = !state.downloading && !state.updating,
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .heightIn(min = 150.dp),
                                placeholder = {
                                    Text(
                                        stringResource(R.string.links_hint),
                                        color = palette.muted.copy(alpha = 0.75f),
                                    )
                                },
                                colors = OutlinedTextFieldDefaults.colors(
                                    focusedBorderColor = palette.accentText,
                                    unfocusedBorderColor = palette.border,
                                    focusedTextColor = palette.text,
                                    unfocusedTextColor = palette.text,
                                    cursorColor = palette.accentText,
                                    focusedContainerColor = palette.field,
                                    unfocusedContainerColor = palette.field,
                                    disabledContainerColor = palette.field,
                                    disabledTextColor = palette.muted,
                                ),
                            )
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                OutlinedButton(
                                    onClick = {
                                        val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                                        val text = clipboard.primaryClip?.getItemAt(0)?.coerceToText(context)?.toString().orEmpty().trim()
                                        if (text.isNotEmpty()) {
                                            val links = UrlUtils.extractLinks(text)
                                            viewModel.appendLinks(if (links.isNotEmpty()) links.joinToString("\n") else text)
                                        }
                                    },
                                    enabled = !state.downloading && !state.updating,
                                    modifier = Modifier.heightIn(min = 48.dp),
                                    colors = ButtonDefaults.outlinedButtonColors(contentColor = palette.accentText),
                                    border = BorderStroke(1.dp, palette.border),
                                ) { Text(stringResource(R.string.paste)) }
                                OutlinedButton(
                                    onClick = viewModel::clearLinks,
                                    enabled = !state.downloading && !state.updating && state.linksInput.isNotEmpty(),
                                    modifier = Modifier.heightIn(min = 48.dp),
                                    colors = ButtonDefaults.outlinedButtonColors(contentColor = palette.text),
                                    border = BorderStroke(1.dp, palette.border),
                                ) { Text(stringResource(R.string.clear)) }
                            }
                            HorizontalDivider(color = palette.border)
                            SectionTitle(stringResource(R.string.format_title), palette)
                            SegmentedChoice(
                                options = listOf(
                                    stringResource(R.string.format_mp4) to VideoFormat.MP4,
                                    stringResource(R.string.format_mp3) to VideoFormat.MP3,
                                ),
                                selected = state.format,
                                enabled = !state.downloading && !state.updating,
                                onSelect = viewModel::setFormat,
                            )
                            SectionTitle(stringResource(R.string.quality_title), palette)
                            SegmentedChoice(
                                options = listOf(
                                    stringResource(R.string.quality_720) to Quality.P720,
                                    stringResource(R.string.quality_1080) to Quality.P1080,
                                    stringResource(R.string.quality_best) to Quality.BEST,
                                ),
                                selected = state.quality,
                                enabled = !state.downloading && !state.updating && state.format == VideoFormat.MP4,
                                onSelect = viewModel::setQuality,
                            )
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.spacedBy(10.dp),
                                verticalAlignment = Alignment.CenterVertically,
                            ) {
                                FilterChip(
                                    selected = state.playlist,
                                    onClick = { viewModel.setPlaylist(!state.playlist) },
                                    enabled = !state.downloading && !state.updating,
                                    modifier = Modifier.heightIn(min = 48.dp),
                                    label = {
                                        Text(
                                            stringResource(R.string.playlist_toggle),
                                            fontWeight = FontWeight.SemiBold,
                                        )
                                    },
                                    colors = FilterChipDefaults.filterChipColors(
                                        containerColor = palette.field,
                                        labelColor = palette.text,
                                        selectedContainerColor = palette.accent,
                                        selectedLabelColor = palette.onAccent,
                                        disabledContainerColor = palette.field,
                                        disabledLabelColor = palette.muted.copy(alpha = 0.5f),
                                    ),
                                )
                                Text(
                                    text = stringResource(R.string.playlist_hint),
                                    color = palette.muted,
                                    fontSize = 12.sp,
                                )
                            }
                            HorizontalDivider(color = palette.border)
                            SectionTitle(stringResource(R.string.subtitles_title), palette)
                            Text(
                                text = stringResource(R.string.subtitles_note),
                                color = palette.muted,
                                fontSize = 12.sp,
                            )
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.spacedBy(10.dp),
                                verticalAlignment = Alignment.CenterVertically,
                            ) {
                                FilterChip(
                                    selected = state.subtitles,
                                    onClick = { viewModel.setSubtitles(!state.subtitles) },
                                    enabled = !state.downloading && !state.updating,
                                    modifier = Modifier.heightIn(min = 48.dp),
                                    label = { Text("SRT", fontWeight = FontWeight.Bold) },
                                    colors = FilterChipDefaults.filterChipColors(
                                        containerColor = palette.field,
                                        labelColor = palette.danger,
                                        selectedContainerColor = palette.accent,
                                        selectedLabelColor = palette.onAccent,
                                        disabledContainerColor = palette.field,
                                        disabledLabelColor = palette.muted.copy(alpha = 0.5f),
                                    ),
                                )
                                SegmentedChoice(
                                    options = listOf("ES" to SubtitleLanguage.ES, "EN" to SubtitleLanguage.EN),
                                    selected = state.subtitleLanguage,
                                    enabled = !state.downloading && !state.updating && state.subtitles,
                                    onSelect = viewModel::setSubtitleLanguage,
                                    modifier = Modifier.weight(1f),
                                )
                            }
                            HorizontalDivider(color = palette.border)
                            SectionTitle(stringResource(R.string.theme_title), palette)
                            SegmentedChoice(
                                options = listOf(
                                    stringResource(R.string.theme_light) to AppTheme.LIGHT,
                                    stringResource(R.string.theme_dark) to AppTheme.DARK,
                                    stringResource(R.string.theme_amoled) to AppTheme.AMOLED,
                                ),
                                selected = state.theme,
                                enabled = !state.downloading && !state.updating,
                                onSelect = viewModel::setTheme,
                            )
                        }
                    }
                    if (state.downloading) {
                        LinearProgressIndicator(
                            progress = { state.progress },
                            modifier = Modifier.fillMaxWidth().height(5.dp),
                            color = palette.accentText,
                            trackColor = palette.field,
                        )
                    }
                    Text(
                        text = state.status.ifBlank { stringResource(R.string.ready_status) },
                        color = palette.text,
                        fontSize = 14.sp,
                        modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
                    )
                    if (state.downloading) {
                        OutlinedButton(
                            onClick = viewModel::cancelDownload,
                            modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp),
                            colors = ButtonDefaults.outlinedButtonColors(contentColor = palette.text),
                            border = BorderStroke(1.dp, palette.border),
                        ) { Text(stringResource(R.string.cancel)) }
                    } else {
                        Button(
                            onClick = viewModel::startDownload,
                            enabled = !state.updating,
                            modifier = Modifier.fillMaxWidth().height(52.dp),
                            colors = ButtonDefaults.buttonColors(
                                containerColor = palette.accent,
                                contentColor = palette.onAccent,
                                disabledContainerColor = palette.raised,
                                disabledContentColor = palette.muted,
                            ),
                            shape = RoundedCornerShape(12.dp),
                        ) {
                            Text(stringResource(R.string.download), fontWeight = FontWeight.Bold, fontSize = 16.sp)
                        }
                    }
                    if (state.log.isNotBlank()) {
                        Surface(
                            color = palette.field,
                            shape = RoundedCornerShape(12.dp),
                            border = BorderStroke(1.dp, palette.border),
                            modifier = Modifier.fillMaxWidth(),
                        ) {
                            SelectionContainer {
                                Text(
                                    text = state.log,
                                    color = palette.muted,
                                    fontFamily = FontFamily.Monospace,
                                    fontSize = 12.sp,
                                    lineHeight = 17.sp,
                                    modifier = Modifier.padding(12.dp),
                                )
                            }
                        }
                    }
                    Text(
                        text = stringResource(R.string.editor_ready_note),
                        color = palette.muted,
                        fontSize = 12.sp,
                    )
                    Text(
                        text = stringResource(R.string.privacy_note),
                        color = palette.muted,
                        fontSize = 12.sp,
                    )
                    Text(
                        text = stringResource(R.string.version_label),
                        color = palette.muted.copy(alpha = 0.8f),
                        fontSize = 11.sp,
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
            }
        }
    }
}

@Composable
private fun Header(palette: VideoFetchPalette, onUpdateYtDlp: () -> Unit, enabled: Boolean) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Surface(
            color = palette.accent,
            shape = RoundedCornerShape(10.dp),
            modifier = Modifier
                .size(40.dp)
                .semantics { contentDescription = "VideoFetch" },
        ) {
            Box(contentAlignment = Alignment.Center) {
                Text("↓", color = palette.onAccent, fontWeight = FontWeight.Bold, fontSize = 24.sp)
            }
        }
        Column(modifier = Modifier.weight(1f).padding(start = 12.dp)) {
            Text("VideoFetch", color = palette.text, fontWeight = FontWeight.Bold, fontSize = 20.sp)
            Text(stringResource(R.string.tagline), color = palette.muted, fontSize = 12.sp)
        }
        TextButton(
            onClick = onUpdateYtDlp,
            enabled = enabled,
            modifier = Modifier.heightIn(min = 48.dp),
            colors = ButtonDefaults.textButtonColors(contentColor = palette.accentText),
        ) {
            Text(stringResource(R.string.update_ytdlp), fontSize = 12.sp)
        }
    }
}

@Composable
private fun SectionTitle(text: String, palette: VideoFetchPalette) {
    Text(
        text = text,
        color = palette.muted,
        fontFamily = FontFamily.Monospace,
        fontSize = 12.sp,
        fontWeight = FontWeight.Bold,
        letterSpacing = 0.6.sp,
    )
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
                label = { Text(label, maxLines = 1, fontSize = 13.sp) },
                colors = SegmentedButtonDefaults.colors(
                    activeContainerColor = MaterialTheme.colorScheme.secondaryContainer,
                    activeContentColor = MaterialTheme.colorScheme.onSecondaryContainer,
                    inactiveContainerColor = LocalVideoFetchPalette.current.field,
                    inactiveContentColor = LocalVideoFetchPalette.current.text,
                ),
            )
        }
    }
}
