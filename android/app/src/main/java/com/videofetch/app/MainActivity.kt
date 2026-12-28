package com.videofetch.app

import android.Manifest
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle

private val Graphite = Color(0xFF0B0B0C)
private val SurfaceColor = Color(0xFF121214)
private val FieldColor = Color(0xFF18181B)
private val RaisedColor = Color(0xFF202024)
private val BorderColor = Color(0xFF26262B)
private val TextColor = Color(0xFFF4F4F5)
private val MutedColor = Color(0xFFA1A1AA)
private val Accent = Color(0xFFFF5A1F)
private val SuccessColor = Color(0xFF34D399)
private val DangerColor = Color(0xFFF87171)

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
            VideoFetchTheme {
                VideoFetchScreen(viewModel, sharedText)
            }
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
private fun VideoFetchTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = darkColorScheme(
            primary = Accent,
            onPrimary = Graphite,
            background = Graphite,
            onBackground = TextColor,
            surface = SurfaceColor,
            onSurface = TextColor,
            surfaceVariant = FieldColor,
            onSurfaceVariant = MutedColor,
            outline = BorderColor,
            error = DangerColor,
        ),
        content = content,
    )
}

@Composable
private fun VideoFetchScreen(viewModel: DownloadViewModel, sharedText: String?) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val context = androidx.compose.ui.platform.LocalContext.current
    LaunchedEffect(sharedText) {
        if (!sharedText.isNullOrBlank()) viewModel.consumeInitialShare(sharedText)
    }
    Scaffold(containerColor = Graphite) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 18.dp, vertical = 16.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            Header(
                onUpdateYtDlp = viewModel::updateYtDlp,
                enabled = !state.downloading && !state.updating,
            )
            Card(
                colors = CardDefaults.cardColors(containerColor = SurfaceColor),
                border = BorderStroke(1.dp, BorderColor),
                shape = RoundedCornerShape(16.dp),
                modifier = Modifier.fillMaxWidth(),
            ) {
                Column(
                    modifier = Modifier.padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    SectionTitle(stringResource(R.string.links_title))
                    Text(
                        text = stringResource(R.string.links_hint),
                        color = MutedColor,
                        fontSize = 12.sp,
                    )
                    OutlinedTextField(
                        value = state.linksInput,
                        onValueChange = viewModel::updateLinks,
                        enabled = !state.downloading && !state.updating,
                        modifier = Modifier
                            .fillMaxWidth()
                            .heightIn(min = 150.dp),
                        placeholder = { Text(stringResource(R.string.links_hint), color = MutedColor.copy(alpha = 0.7f)) },
                        colors = OutlinedTextFieldDefaults.colors(
                            focusedBorderColor = Accent,
                            unfocusedBorderColor = BorderColor,
                            focusedTextColor = TextColor,
                            unfocusedTextColor = TextColor,
                            cursorColor = Accent,
                            focusedContainerColor = FieldColor,
                            unfocusedContainerColor = FieldColor,
                            disabledContainerColor = FieldColor,
                            disabledTextColor = MutedColor,
                        ),
                    )
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedButton(
                            onClick = {
                                val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as android.content.ClipboardManager
                                val text = clipboard.primaryClip?.getItemAt(0)?.coerceToText(context)?.toString().orEmpty().trim()
                                if (text.isNotEmpty()) {
                                    val links = UrlUtils.extractLinks(text)
                                    viewModel.appendLinks(if (links.isNotEmpty()) links.joinToString("\n") else text)
                                }
                            },
                            enabled = !state.downloading && !state.updating,
                        ) { Text(stringResource(R.string.paste)) }
                        OutlinedButton(
                            onClick = viewModel::clearLinks,
                            enabled = !state.downloading && !state.updating && state.linksInput.isNotEmpty(),
                        ) { Text(stringResource(R.string.clear)) }
                    }
                    HorizontalDivider(color = BorderColor)
                    SectionTitle(stringResource(R.string.format_title))
                    ChoiceRow(
                        options = listOf(
                            stringResource(R.string.format_mp4) to VideoFormat.MP4,
                            stringResource(R.string.format_mp3) to VideoFormat.MP3,
                        ),
                        selected = state.format,
                        enabled = !state.downloading && !state.updating,
                        onSelect = viewModel::setFormat,
                    )
                    SectionTitle(stringResource(R.string.quality_title))
                    ChoiceRow(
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
                        TogglePill(
                            label = stringResource(R.string.playlist_toggle),
                            active = state.playlist,
                            enabled = !state.downloading && !state.updating,
                            onClick = { viewModel.setPlaylist(!state.playlist) },
                        )
                        Text(
                            text = stringResource(R.string.playlist_hint),
                            color = MutedColor,
                            fontSize = 12.sp,
                        )
                    }
                    HorizontalDivider(color = BorderColor)
                    SectionTitle(stringResource(R.string.subtitles_title))
                    Text(
                        text = stringResource(R.string.subtitles_note),
                        color = MutedColor,
                        fontSize = 12.sp,
                    )
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        TogglePill(
                            label = "SRT",
                            active = state.subtitles,
                            enabled = !state.downloading && !state.updating,
                            onClick = { viewModel.setSubtitles(!state.subtitles) },
                        )
                        Row(
                            modifier = Modifier.weight(1f),
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            listOf("ES" to SubtitleLanguage.ES, "EN" to SubtitleLanguage.EN).forEach { (label, lang) ->
                                val active = state.subtitleLanguage == lang && state.subtitles
                                val enabled = !state.downloading && !state.updating && state.subtitles
                                Surface(
                                    modifier = Modifier
                                        .weight(1f)
                                        .height(38.dp)
                                        .clickable(enabled = enabled) { viewModel.setSubtitleLanguage(lang) },
                                    color = if (active) Accent else FieldColor,
                                    border = BorderStroke(1.dp, if (active) Accent else BorderColor),
                                    shape = RoundedCornerShape(8.dp),
                                ) {
                                    Box(contentAlignment = Alignment.Center) {
                                        Text(
                                            text = label,
                                            color = when {
                                                !enabled -> MutedColor.copy(alpha = 0.45f)
                                                active -> Graphite
                                                else -> TextColor
                                            },
                                            fontSize = 12.sp,
                                            fontWeight = FontWeight.Bold,
                                        )
                                    }
                                }
                            }
                        }
                    }
                }
            }
            if (state.downloading) {
                LinearProgressIndicator(
                    progress = { state.progress },
                    modifier = Modifier.fillMaxWidth().height(5.dp),
                    color = Accent,
                    trackColor = FieldColor,
                )
            }
            Text(
                text = state.status.ifBlank { stringResource(R.string.ready_status) },
                color = TextColor,
                fontSize = 14.sp,
            )
            if (state.downloading) {
                OutlinedButton(
                    onClick = viewModel::cancelDownload,
                    modifier = Modifier.fillMaxWidth(),
                ) { Text(stringResource(R.string.cancel)) }
            } else {
                Button(
                    onClick = viewModel::startDownload,
                    enabled = !state.updating,
                    modifier = Modifier.fillMaxWidth().height(50.dp),
                    colors = ButtonDefaults.buttonColors(
                        containerColor = Accent,
                        contentColor = Graphite,
                        disabledContainerColor = FieldColor,
                        disabledContentColor = MutedColor,
                    ),
                    shape = RoundedCornerShape(12.dp),
                ) {
                    Text(stringResource(R.string.download), fontWeight = FontWeight.Bold, fontSize = 16.sp)
                }
            }
            if (state.log.isNotBlank()) {
                Surface(
                    color = FieldColor,
                    shape = RoundedCornerShape(12.dp),
                    border = BorderStroke(1.dp, BorderColor),
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    SelectionContainer {
                        Text(
                            text = state.log,
                            color = MutedColor,
                            fontFamily = FontFamily.Monospace,
                            fontSize = 11.sp,
                            lineHeight = 16.sp,
                            modifier = Modifier.padding(12.dp),
                        )
                    }
                }
            }
            Text(
                text = stringResource(R.string.editor_ready_note),
                color = MutedColor,
                fontSize = 11.sp,
            )
            Text(
                text = stringResource(R.string.privacy_note),
                color = MutedColor,
                fontSize = 11.sp,
            )
            Text(
                text = stringResource(R.string.version_label),
                color = MutedColor.copy(alpha = 0.7f),
                fontSize = 11.sp,
                modifier = Modifier.fillMaxWidth(),
            )
        }
    }
}

@Composable
private fun Header(onUpdateYtDlp: () -> Unit, enabled: Boolean) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Surface(
            color = Accent,
            shape = RoundedCornerShape(10.dp),
            modifier = Modifier.size(40.dp),
        ) {
            Box(contentAlignment = Alignment.Center) {
                Text("↓", color = Graphite, fontWeight = FontWeight.Bold, fontSize = 24.sp)
            }
        }
        Column(modifier = Modifier.weight(1f).padding(start = 12.dp)) {
            Text("VideoFetch", color = TextColor, fontWeight = FontWeight.Bold, fontSize = 20.sp)
            Text(stringResource(R.string.tagline), color = MutedColor, fontSize = 12.sp)
        }
        TextButton(onClick = onUpdateYtDlp, enabled = enabled) {
            Text(stringResource(R.string.update_ytdlp), color = Accent, fontSize = 12.sp)
        }
    }
}

@Composable
private fun TogglePill(label: String, active: Boolean, enabled: Boolean, onClick: () -> Unit) {
    Surface(
        modifier = Modifier
            .height(38.dp)
            .clickable(enabled = enabled, onClick = onClick),
        color = if (active) Color(0xFF0E2A20) else Color(0xFF2A1315),
        border = BorderStroke(1.dp, if (enabled) (if (active) SuccessColor else Color(0xFF5C1F24)) else BorderColor),
        shape = RoundedCornerShape(8.dp),
    ) {
        Box(
            modifier = Modifier.fillMaxSize().padding(horizontal = 14.dp),
            contentAlignment = Alignment.Center,
        ) {
            Text(
                text = label,
                color = if (enabled) (if (active) SuccessColor else DangerColor) else MutedColor.copy(alpha = 0.45f),
                fontSize = 12.sp,
                fontWeight = FontWeight.Bold,
            )
        }
    }
}

@Composable
private fun SectionTitle(text: String) {
    Text(
        text = text,
        color = MutedColor,
        fontFamily = FontFamily.Monospace,
        fontSize = 11.sp,
        fontWeight = FontWeight.Bold,
        letterSpacing = 0.6.sp,
    )
}

@Composable
private fun <T> ChoiceRow(
    options: List<Pair<String, T>>,
    selected: T,
    enabled: Boolean,
    onSelect: (T) -> Unit,
) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        options.forEach { (label, value) ->
            val active = value == selected
            Surface(
                modifier = Modifier
                    .weight(1f)
                    .height(42.dp)
                    .clickable(enabled = enabled) { onSelect(value) },
                color = if (active) Accent else FieldColor,
                border = BorderStroke(1.dp, if (active) Accent else BorderColor),
                shape = RoundedCornerShape(10.dp),
            ) {
                Box(contentAlignment = Alignment.Center) {
                    Text(
                        text = label,
                        color = when {
                            !enabled -> MutedColor.copy(alpha = 0.45f)
                            active -> Graphite
                            else -> TextColor
                        },
                        fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold,
                    )
                }
            }
        }
    }
}
