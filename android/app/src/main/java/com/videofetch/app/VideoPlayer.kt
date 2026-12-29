package com.videofetch.app

import android.view.WindowManager
import android.view.GestureDetector
import android.view.MotionEvent
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Slider
import androidx.compose.material3.SliderDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.media3.common.MediaItem
import androidx.media3.common.PlaybackException
import androidx.media3.common.Player
import androidx.media3.exoplayer.ExoPlayer
import androidx.media3.exoplayer.source.DefaultMediaSourceFactory
import androidx.media3.exoplayer.source.MergingMediaSource
import androidx.media3.ui.AspectRatioFrameLayout
import androidx.media3.ui.PlayerView
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive

private fun formatVideoTime(millis: Long): String {
    val total = (millis.coerceAtLeast(0L) / 1000L)
    val hours = total / 3600
    val minutes = (total % 3600) / 60
    val seconds = total % 60
    return if (hours > 0) {
        String.format("%d:%02d:%02d", hours, minutes, seconds)
    } else {
        String.format("%d:%02d", minutes, seconds)
    }
}

@Composable
internal fun VideoPlayerOverlay(
    result: SearchResult,
    loading: Boolean,
    urls: List<String>,
    error: String?,
    quality: String,
    onQuality: (String) -> Unit,
    onDismiss: () -> Unit,
    onAdd: () -> Unit,
    backProgress: Float = 0f,
) {
    val window = LocalContext.current.findActivity()?.window
    DisposableEffect(window) {
        window?.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        onDispose { window?.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) }
    }
    val blockerInteraction = remember { MutableInteractionSource() }
    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color.Black)
            .graphicsLayer {
                val progress = backProgress.coerceIn(0f, 1f)
                scaleX = 1f - 0.12f * progress
                scaleY = 1f - 0.12f * progress
                alpha = 1f - 0.15f * progress
            },
    ) {
        // Swallow touches that no player control handles, so the screen below never receives them.
        Box(
            modifier = Modifier
                .matchParentSize()
                .clickable(
                    interactionSource = blockerInteraction,
                    indication = null,
                    onClick = {},
                ),
        )
        when {
            loading -> Box(
                modifier = Modifier.fillMaxSize(),
                contentAlignment = Alignment.Center,
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    CircularProgressIndicator(color = Color(0xFFFF7A3D))
                    Spacer(modifier = Modifier.height(12.dp))
                    Text(
                        text = stringResource(R.string.playback_loading),
                        color = Color.White,
                        style = MaterialTheme.typography.bodyMedium,
                    )
                }
            }
            error != null -> Box(
                modifier = Modifier.fillMaxSize().padding(24.dp),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = error,
                    color = Color(0xFFFFB4AB),
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
            urls.isNotEmpty() -> PlayerSurface(urls, quality, onQuality)
        }
        Row(
            modifier = Modifier
                .align(Alignment.TopStart)
                .fillMaxWidth()
                .background(
                    Brush.verticalGradient(
                        listOf(Color.Black.copy(alpha = 0.78f), Color.Transparent),
                    )
                )
                .statusBarsPadding()
                .padding(horizontal = 4.dp, vertical = 4.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            IconButton(onClick = onDismiss) {
                Icon(
                    imageVector = Icons.Filled.Close,
                    contentDescription = stringResource(R.string.close),
                    tint = Color.White,
                )
            }
            Text(
                text = result.title,
                color = Color.White,
                style = MaterialTheme.typography.titleSmall,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier
                    .weight(1f)
                    .padding(end = 4.dp),
            )
            TextButton(
                onClick = onAdd,
                colors = ButtonDefaults.textButtonColors(contentColor = Color(0xFFFF8A55)),
            ) {
                Icon(
                    imageVector = DownloadIcon,
                    contentDescription = null,
                    modifier = Modifier.size(18.dp),
                )
                Spacer(modifier = Modifier.width(4.dp))
                Text(
                    text = stringResource(R.string.player_add_download),
                    style = MaterialTheme.typography.labelMedium,
                    maxLines = 1,
                )
            }
        }
    }
}

@Composable
private fun PlayerSurface(
    urls: List<String>,
    quality: String,
    onQuality: (String) -> Unit,
) {
    val context = LocalContext.current
    val exoPlayer = remember { ExoPlayer.Builder(context).build() }
    var playbackError by remember { mutableStateOf<String?>(null) }
    var seekHint by remember { mutableStateOf<String?>(null) }
    var controlsVisible by remember { mutableStateOf(true) }
    var showQuality by remember { mutableStateOf(false) }
    var isPlaying by remember { mutableStateOf(false) }
    var position by remember { mutableStateOf(0L) }
    var duration by remember { mutableStateOf(0L) }
    DisposableEffect(exoPlayer) {
        val listener = object : Player.Listener {
            override fun onPlayerError(error: PlaybackException) {
                playbackError = error.message ?: error.errorCodeName
            }
        }
        exoPlayer.addListener(listener)
        onDispose {
            exoPlayer.removeListener(listener)
            exoPlayer.release()
        }
    }
    LaunchedEffect(urls) {
        playbackError = null
        val factory = DefaultMediaSourceFactory(context)
        val source = if (urls.size >= 2) {
            MergingMediaSource(
                factory.createMediaSource(MediaItem.fromUri(urls[0])),
                factory.createMediaSource(MediaItem.fromUri(urls[1])),
            )
        } else {
            factory.createMediaSource(MediaItem.fromUri(urls[0]))
        }
        exoPlayer.setMediaSource(source)
        exoPlayer.prepare()
        exoPlayer.playWhenReady = true
    }
    LaunchedEffect(exoPlayer) {
        while (isActive) {
            isPlaying = exoPlayer.isPlaying
            position = exoPlayer.currentPosition.coerceAtLeast(0L)
            duration = exoPlayer.duration.let { if (it > 0) it else 0L }
            delay(250)
        }
    }
    LaunchedEffect(controlsVisible, isPlaying) {
        if (controlsVisible && isPlaying && !showQuality) {
            delay(4000)
            controlsVisible = false
        }
    }
    LaunchedEffect(seekHint) {
        if (seekHint != null) {
            delay(700)
            seekHint = null
        }
    }
    Box(
        modifier = Modifier.fillMaxSize(),
        contentAlignment = Alignment.Center,
    ) {
        if (playbackError != null) {
            Text(
                text = playbackError ?: "",
                color = Color(0xFFFFB4AB),
                style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier.padding(24.dp),
            )
        } else {
            AndroidView(
                factory = { ctx ->
                    val view = PlayerView(ctx).apply {
                        player = exoPlayer
                        useController = false
                        resizeMode = AspectRatioFrameLayout.RESIZE_MODE_FIT
                        setShutterBackgroundColor(android.graphics.Color.BLACK)
                    }
                    val gestures = GestureDetector(
                        ctx,
                        object : GestureDetector.SimpleOnGestureListener() {
                            override fun onSingleTapConfirmed(event: MotionEvent): Boolean {
                                controlsVisible = !controlsVisible
                                return true
                            }

                            override fun onDoubleTap(event: MotionEvent): Boolean {
                                val width = view.width.coerceAtLeast(1)
                                when {
                                    event.x < width / 3f -> {
                                        exoPlayer.seekTo((exoPlayer.currentPosition - 10_000L).coerceAtLeast(0L))
                                        seekHint = "−10 s"
                                        controlsVisible = false
                                    }
                                    event.x > width * 2f / 3f -> {
                                        val target = exoPlayer.currentPosition + 10_000L
                                        val total = exoPlayer.duration
                                        exoPlayer.seekTo(if (total > 0) target.coerceAtMost(total) else target)
                                        seekHint = "+10 s"
                                        controlsVisible = false
                                    }
                                    else -> exoPlayer.playWhenReady = !exoPlayer.playWhenReady
                                }
                                return true
                            }
                        },
                    )
                    view.setOnTouchListener { _, event ->
                        gestures.onTouchEvent(event)
                        true
                    }
                    view
                },
                update = { view -> view.player = exoPlayer },
                modifier = Modifier.fillMaxSize(),
            )
            if (controlsVisible) {
                Surface(
                    color = Color.Black.copy(alpha = 0.55f),
                    shape = CircleShape,
                    modifier = Modifier
                        .align(Alignment.Center)
                        .size(64.dp)
                        .clickable {
                            exoPlayer.playWhenReady = !exoPlayer.playWhenReady
                            controlsVisible = true
                        },
                ) {
                    Box(contentAlignment = Alignment.Center) {
                        Icon(
                            imageVector = if (isPlaying) PauseIcon else Icons.Filled.PlayArrow,
                            contentDescription = if (isPlaying) {
                                stringResource(R.string.pause)
                            } else {
                                stringResource(R.string.search_play)
                            },
                            tint = Color.White,
                            modifier = Modifier.size(36.dp),
                        )
                    }
                }
                Column(
                    modifier = Modifier
                        .align(Alignment.BottomCenter)
                        .fillMaxWidth()
                        .background(
                            Brush.verticalGradient(
                                listOf(Color.Transparent, Color.Black.copy(alpha = 0.78f)),
                            )
                        )
                        .navigationBarsPadding()
                        .padding(horizontal = 12.dp, vertical = 8.dp),
                ) {
                    Slider(
                        value = position.coerceIn(0L, maxOf(duration, 1L)).toFloat(),
                        onValueChange = { exoPlayer.seekTo(it.toLong()) },
                        valueRange = 0f..maxOf(duration, 1L).toFloat(),
                        colors = SliderDefaults.colors(
                            thumbColor = Color(0xFFFF7A3D),
                            activeTrackColor = Color(0xFFFF7A3D),
                            inactiveTrackColor = Color.White.copy(alpha = 0.35f),
                        ),
                    )
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        val timeColor = Color.White.copy(alpha = 0.85f)
                        Text(
                            text = formatVideoTime(position),
                            color = timeColor,
                            style = MaterialTheme.typography.labelSmall,
                            fontFamily = RobotoMonoFamily,
                        )
                        Text(
                            text = " / " + formatVideoTime(duration),
                            color = timeColor,
                            style = MaterialTheme.typography.labelSmall,
                            fontFamily = RobotoMonoFamily,
                        )
                        Spacer(modifier = Modifier.weight(1f))
                        val qualityLabel = when (quality) {
                            "480" -> stringResource(R.string.quality_480)
                            "720" -> stringResource(R.string.quality_720)
                            "1080" -> stringResource(R.string.quality_1080)
                            else -> stringResource(R.string.quality_auto)
                        }
                        TextButton(
                            onClick = { showQuality = true },
                            colors = ButtonDefaults.textButtonColors(contentColor = Color.White),
                        ) {
                            Icon(
                                imageVector = Icons.Filled.Settings,
                                contentDescription = null,
                                modifier = Modifier.size(18.dp),
                            )
                            Spacer(modifier = Modifier.width(4.dp))
                            Text(
                                text = qualityLabel,
                                style = MaterialTheme.typography.labelMedium,
                            )
                        }
                    }
                }
            }
            seekHint?.let { hint ->
                Surface(
                    color = Color.Black.copy(alpha = 0.72f),
                    shape = RoundedCornerShape(12.dp),
                ) {
                    Text(
                        text = hint,
                        color = Color.White,
                        style = MaterialTheme.typography.titleMedium,
                        modifier = Modifier.padding(horizontal = 18.dp, vertical = 10.dp),
                    )
                }
            }
        }
    }
    if (showQuality) {
        ChoiceSheet(
            title = stringResource(R.string.quality_title),
            options = listOf(
                stringResource(R.string.quality_auto) to "auto",
                stringResource(R.string.quality_480) to "480",
                stringResource(R.string.quality_720) to "720",
                stringResource(R.string.quality_1080) to "1080",
            ),
            selected = quality,
            onSelect = {
                showQuality = false
                controlsVisible = true
                onQuality(it)
            },
            onDismiss = {
                showQuality = false
                controlsVisible = true
            },
        )
    }
}
