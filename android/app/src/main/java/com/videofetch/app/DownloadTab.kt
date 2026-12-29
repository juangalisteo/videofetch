package com.videofetch.app

import android.content.ClipboardManager
import android.content.Context
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ElevatedCard
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.Dp
import kotlin.math.roundToInt

@Composable
internal fun DownloadTab(
    topPadding: Dp,
    state: DownloadUiState,
    onLinksChange: (String) -> Unit,
    onAppend: (String) -> Unit,
    onClear: () -> Unit,
    onStart: () -> Unit,
    onCancel: () -> Unit,
) {
    LazyColumn(
        modifier = Modifier
            .widthIn(max = 720.dp)
            .fillMaxSize(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = topPadding, bottom = 128.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        item {
            SectionCard(stringResource(R.string.links_title)) {
                LinksFields(
                    state = state,
                    onLinksChange = onLinksChange,
                    onAppend = onAppend,
                    onClear = onClear,
                )
            }
        }
        item {
            ActionCard(
                state = state,
                onStart = onStart,
                onCancel = onCancel,
            )
        }
    }
}

@Composable
private fun LinksFields(
    state: DownloadUiState,
    onLinksChange: (String) -> Unit,
    onAppend: (String) -> Unit,
    onClear: () -> Unit,
) {
    val context = LocalContext.current
    val colors = MaterialTheme.colorScheme
    val typography = MaterialTheme.typography
    val busy = state.downloading || state.updating
    Text(
        text = stringResource(R.string.links_hint),
        style = typography.bodySmall,
        color = colors.onSurfaceVariant,
    )
    OutlinedTextField(
        value = state.linksInput,
        onValueChange = onLinksChange,
        enabled = !busy,
        modifier = Modifier
            .fillMaxWidth()
            .heightIn(min = 150.dp),
        minLines = 4,
        shape = RoundedCornerShape(16.dp),
        textStyle = typography.bodyLarge,
        placeholder = {
            Text(
                text = stringResource(R.string.links_placeholder),
                style = typography.bodyMedium,
                color = colors.onSurfaceVariant.copy(alpha = 0.85f),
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
        ) { Text(stringResource(R.string.paste), style = typography.labelLarge) }
        OutlinedButton(
            onClick = onClear,
            enabled = !busy && state.linksInput.isNotEmpty(),
            modifier = Modifier.heightIn(min = 48.dp),
        ) { Text(stringResource(R.string.clear), style = typography.labelLarge) }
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
    val formatText = stringResource(
        if (state.format == VideoFormat.MP4) R.string.format_mp4 else R.string.format_mp3
    )
    val qualityText = stringResource(
        when (state.quality) {
            Quality.P720 -> R.string.quality_720
            Quality.P1080 -> R.string.quality_1080
            Quality.BEST -> R.string.quality_best
        }
    )
    val playlistText = if (state.playlist) stringResource(R.string.playlist_toggle) else null
    val summary = buildList {
        add(formatText)
        if (state.format == VideoFormat.MP4) add(qualityText)
        if (state.subtitles) add("SRT ${state.subtitleLanguage.name}")
        if (playlistText != null) add(playlistText)
    }.joinToString(" · ")
    ElevatedCard(
        colors = CardDefaults.elevatedCardColors(containerColor = colors.surfaceContainerLow),
        elevation = CardDefaults.elevatedCardElevation(defaultElevation = 1.dp),
        shape = RoundedCornerShape(24.dp),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(
            modifier = Modifier.padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            if (state.downloading) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    LinearProgressIndicator(
                        progress = { state.progress },
                        modifier = Modifier
                            .weight(1f)
                            .height(8.dp),
                        color = colors.primary,
                        trackColor = colors.surfaceVariant,
                    )
                    Spacer(modifier = Modifier.width(12.dp))
                    Text(
                        text = stringResource(
                            R.string.progress_percent,
                            (state.progress * 100f).roundToInt().coerceIn(0, 100),
                        ),
                        style = typography.labelLarge,
                        fontWeight = FontWeight.SemiBold,
                        color = colors.primary,
                    )
                }
            }
            Text(
                text = state.status.ifBlank { stringResource(R.string.ready_status) },
                style = typography.bodyLarge,
                color = colors.onSurface,
                modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
            )
            Text(
                text = summary,
                style = typography.labelLarge,
                color = colors.primary,
            )
            if (state.downloading) {
                OutlinedButton(
                    onClick = onCancel,
                    modifier = Modifier
                        .fillMaxWidth()
                        .heightIn(min = 52.dp),
                    shape = RoundedCornerShape(18.dp),
                ) { Text(stringResource(R.string.cancel), style = typography.labelLarge) }
            } else {
                Button(
                    onClick = onStart,
                    enabled = !busy,
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(56.dp),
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
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
            }
        }
    }
}
