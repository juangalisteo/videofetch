package com.videofetch.app

import android.Manifest
import android.annotation.SuppressLint
import android.app.Activity
import android.content.ClipboardManager
import android.content.Context
import android.content.ContextWrapper
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.view.WindowManager
import android.webkit.CookieManager
import android.webkit.GeolocationPermissions
import android.webkit.JavascriptInterface
import android.webkit.PermissionRequest
import android.webkit.WebChromeClient
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebResourceRequest
import android.webkit.WebViewClient
import android.view.GestureDetector
import android.view.MotionEvent
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.BackHandler
import androidx.activity.compose.PredictiveBackHandler
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Share
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material.icons.filled.Star
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ElevatedCard
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.FilterChip
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.ListItem
import androidx.compose.material3.ListItemDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Slider
import androidx.compose.material3.SliderDefaults
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.vector.path
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.media3.common.MediaItem
import androidx.media3.common.PlaybackException
import androidx.media3.common.Player
import androidx.media3.exoplayer.ExoPlayer
import androidx.media3.exoplayer.source.DefaultMediaSourceFactory
import androidx.media3.exoplayer.source.MergingMediaSource
import androidx.media3.ui.AspectRatioFrameLayout
import androidx.media3.ui.PlayerView
import coil.compose.AsyncImage
import coil.request.ImageRequest
import dev.chrisbanes.haze.HazeState
import dev.chrisbanes.haze.HazeStyle
import dev.chrisbanes.haze.HazeTint
import dev.chrisbanes.haze.hazeEffect
import dev.chrisbanes.haze.hazeSource
import kotlin.math.roundToInt
import kotlinx.coroutines.delay
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject
import kotlinx.coroutines.flow.collect

private enum class HomeTab { DOWNLOAD, SEARCH, PLAYLISTS, HISTORY, SETTINGS }

private val DownloadIcon: ImageVector by lazy {
    ImageVector.Builder(
        name = "Download",
        defaultWidth = 24.dp,
        defaultHeight = 24.dp,
        viewportWidth = 24f,
        viewportHeight = 24f,
    ).apply {
        path(fill = SolidColor(Color.Black)) {
            moveTo(5f, 20f)
            horizontalLineTo(19f)
            verticalLineTo(18f)
            horizontalLineTo(5f)
            close()
            moveTo(19f, 9f)
            horizontalLineTo(15f)
            verticalLineTo(3f)
            horizontalLineTo(9f)
            verticalLineTo(9f)
            horizontalLineTo(5f)
            lineTo(12f, 16f)
            close()
        }
    }.build()
}

private val PauseIcon: ImageVector by lazy {
    ImageVector.Builder(
        name = "Pause",
        defaultWidth = 24.dp,
        defaultHeight = 24.dp,
        viewportWidth = 24f,
        viewportHeight = 24f,
    ).apply {
        path(fill = SolidColor(Color.Black)) {
            moveTo(6f, 5f)
            horizontalLineTo(10f)
            verticalLineTo(19f)
            horizontalLineTo(6f)
            close()
            moveTo(14f, 5f)
            horizontalLineTo(18f)
            verticalLineTo(19f)
            horizontalLineTo(14f)
            close()
        }
    }.build()
}

class TikTokBridge {
    var onResults: (String) -> Unit = {}
    var onStatus: (String) -> Unit = {}
    private var lastResults = 0L
    private var lastStatus = 0L

    @JavascriptInterface
    fun postResults(json: String) {
        if (json.length > 200_000) return
        val now = SystemClock.elapsedRealtime()
        synchronized(this) {
            if (now - lastResults < 500L) return
            lastResults = now
        }
        Handler(Looper.getMainLooper()).post { onResults(json) }
    }

    @JavascriptInterface
    fun postStatus(status: String) {
        if (status != "captcha" && status != "login") return
        val now = SystemClock.elapsedRealtime()
        synchronized(this) {
            if (now - lastStatus < 500L) return
            lastStatus = now
        }
        Handler(Looper.getMainLooper()).post { onStatus(status) }
    }
}

private const val TIKTOK_EXTRACT_JS = """
(function() {
  function send() {
    try {
      var seen = {};
      var out = [];
      document.querySelectorAll('a[href*="/video/"]').forEach(function(a) {
        var href = (a.href || '').split('?')[0];
        if (!href || seen[href]) return;
        seen[href] = true;
        var img = a.querySelector('img');
        var title = (a.getAttribute('aria-label') || (img && img.alt) || a.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 140);
        var thumb = img ? (img.currentSrc || img.src || '') : '';
        out.push({url: href, title: title, thumbnail: thumb});
      });
      if (out.length && window.vfBridge) {
        window.vfBridge.postResults(JSON.stringify(out.slice(0, 20)));
      }
      var body = ((document.body && document.body.innerText) || '').toLowerCase();
      var hasCaptcha = !!document.querySelector('iframe[src*="captcha"], [class*="captcha"], [id*="captcha"], [class*="verify"]') ||
        body.indexOf('captcha') >= 0 || body.indexOf('verify') >= 0;
      if (hasCaptcha) {
        window.vfBridge && window.vfBridge.postStatus && window.vfBridge.postStatus('captcha');
      } else if (location.pathname.indexOf('/login') === 0 || body.indexOf('log in to tiktok') >= 0) {
        window.vfBridge && window.vfBridge.postStatus && window.vfBridge.postStatus('login');
      }
    } catch (e) {}
  }
  send();
  if (!window.__vfTikTokTimer) window.__vfTikTokTimer = setInterval(send, 1500);
})();
"""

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

private val HistoryIcon: ImageVector by lazy {
    ImageVector.Builder(
        name = "History",
        defaultWidth = 24.dp,
        defaultHeight = 24.dp,
        viewportWidth = 24f,
        viewportHeight = 24f,
    ).apply {
        path(fill = SolidColor(Color.Black)) {
            moveTo(13f, 3f)
            curveTo(8.03f, 3f, 4f, 7.03f, 4f, 12f)
            horizontalLineTo(1f)
            lineTo(4.89f, 15.89f)
            lineTo(4.96f, 16.03f)
            lineTo(9f, 12f)
            horizontalLineTo(6f)
            curveTo(6f, 8.13f, 9.13f, 5f, 13f, 5f)
            reflectiveCurveTo(20f, 8.13f, 20f, 12f)
            reflectiveCurveTo(16.87f, 19f, 13f, 19f)
            curveTo(11.07f, 19f, 9.32f, 18.21f, 8.06f, 16.94f)
            lineTo(6.64f, 18.36f)
            curveTo(8.27f, 19.99f, 10.51f, 21f, 13f, 21f)
            curveTo(17.97f, 21f, 22f, 16.97f, 22f, 12f)
            reflectiveCurveTo(17.97f, 3f, 13f, 3f)
            close()
            moveTo(12f, 8f)
            verticalLineTo(13f)
            lineTo(16.28f, 15.54f)
            lineTo(17f, 14.33f)
            lineTo(13.5f, 12.25f)
            verticalLineTo(8f)
            horizontalLineTo(12f)
            close()
        }
    }.build()
}

private tailrec fun Context.findActivity(): Activity? = when (this) {
    is Activity -> this
    is ContextWrapper -> baseContext.findActivity()
    else -> null
}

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
        viewLink(intent)?.let { viewModel.requestPreview(it) }
        val sharedText = sharedText(intent)
        setContent {
            VideoFetchScreen(viewModel, sharedText)
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        viewLink(intent)?.let { viewModel.requestPreview(it) }
            ?: sharedText(intent)?.let { viewModel.addSharedText(it) }
    }

    private fun sharedText(intent: Intent?): String? =
        if (intent?.action == Intent.ACTION_SEND) intent.getStringExtra(Intent.EXTRA_TEXT) else null

    private fun viewLink(intent: Intent?): String? =
        if (intent?.action == Intent.ACTION_VIEW) intent.dataString else null
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun VideoFetchScreen(viewModel: DownloadViewModel, sharedText: String?) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val previewLink by viewModel.previewLink.collectAsStateWithLifecycle()
    val tabs = HomeTab.entries
    var tab by rememberSaveable { mutableStateOf(HomeTab.DOWNLOAD) }
    val pagerState = rememberPagerState(
        initialPage = tabs.indexOf(tab).coerceAtLeast(0),
        pageCount = { tabs.size },
    )
    val scope = rememberCoroutineScope()
    LaunchedEffect(pagerState) {
        snapshotFlow { pagerState.settledPage }.collect { page ->
            val next = tabs.getOrElse(page) { HomeTab.DOWNLOAD }
            if (next != tab) tab = next
        }
    }
    LaunchedEffect(sharedText) {
        if (!sharedText.isNullOrBlank()) viewModel.consumeInitialShare(sharedText)
    }
    VideoFetchTheme(state.theme) {
        val colors = MaterialTheme.colorScheme
        val typography = MaterialTheme.typography
        val busy = state.downloading || state.updating
        val hazeState = remember { HazeState() }
        val activity = LocalContext.current.findActivity()
        var tabBackProgress by remember { mutableStateOf(0f) }
        var playerBackProgress by remember { mutableStateOf(0f) }
        fun selectTab(target: HomeTab) {
            val index = tabs.indexOf(target)
            if (tab == target && pagerState.currentPage == index) return
            tab = target
            scope.launch { pagerState.animateScrollToPage(index) }
        }
        LaunchedEffect(previewLink) {
            val link = previewLink ?: return@LaunchedEffect
            viewModel.clearPreviewRequest()
            selectTab(HomeTab.SEARCH)
            viewModel.searchYouTube(link)
        }
        PredictiveBackHandler(enabled = state.playingResult != null) { backEvents ->
            try {
                backEvents.collect { event -> playerBackProgress = event.progress }
                viewModel.closePlayer()
                playerBackProgress = 0f
            } catch (e: CancellationException) {
                playerBackProgress = 0f
                throw e
            }
        }
        PredictiveBackHandler(enabled = state.playingResult == null && tab != HomeTab.DOWNLOAD) { backEvents ->
            try {
                backEvents.collect { event -> tabBackProgress = event.progress }
                selectTab(HomeTab.DOWNLOAD)
                tabBackProgress = 0f
            } catch (e: CancellationException) {
                tabBackProgress = 0f
                throw e
            }
        }
        BackHandler(enabled = state.playingResult == null && tab == HomeTab.DOWNLOAD && state.downloading) {
            activity?.moveTaskToBack(true)
        }
        val contentTopPadding = WindowInsets.statusBars.asPaddingValues().calculateTopPadding() + 72.dp
        val settingsState = remember(
            state.format, state.quality, state.subtitles, state.subtitleLanguage,
            state.theme, state.cookiesAvailable, state.cookiesEnabled, state.blurEnabled,
            state.autoUpdateYtDlp, state.updating, state.tiktokSearchEnabled,
        ) {
            SettingsUiState(
                format = state.format,
                quality = state.quality,
                subtitles = state.subtitles,
                subtitleLanguage = state.subtitleLanguage,
                theme = state.theme,
                cookiesAvailable = state.cookiesAvailable,
                cookiesEnabled = state.cookiesEnabled,
                blurEnabled = state.blurEnabled,
                autoUpdateYtDlp = state.autoUpdateYtDlp,
                updating = state.updating,
                tiktokSearchEnabled = state.tiktokSearchEnabled,
            )
        }
        val blurActive = state.blurEnabled && blurAvailable(state.theme)
        val dark = colors.background.luminance() < 0.5f
        val topGlass = if (blurActive) {
            Modifier.hazeEffect(
                state = hazeState,
                style = HazeStyle(
                    backgroundColor = colors.background.copy(alpha = if (dark) 0.78f else 0.86f),
                    tints = listOf(HazeTint(colors.surface.copy(alpha = if (dark) 0.16f else 0.28f))),
                    blurRadius = 14.dp,
                    noiseFactor = 0f,
                ),
            )
        } else {
            Modifier.background(colors.background)
        }
        val contentSourceModifier = Modifier.fillMaxSize().let { base ->
            if (blurActive) base.hazeSource(hazeState) else base
        }.let { base ->
            if (tabBackProgress > 0f) {
                base.graphicsLayer {
                    val progress = tabBackProgress.coerceIn(0f, 1f)
                    scaleX = 1f - 0.07f * progress
                    scaleY = 1f - 0.07f * progress
                    alpha = 1f - 0.2f * progress
                }
            } else {
                base
            }
        }
        Box(modifier = Modifier.fillMaxSize().background(colors.background)) {
            Box(
                modifier = contentSourceModifier,
            ) {
                HorizontalPager(
                    state = pagerState,
                    modifier = Modifier.fillMaxSize(),
                    userScrollEnabled = state.playingResult == null,
                ) { page ->
                    val pageTab = tabs.getOrElse(page) { HomeTab.DOWNLOAD }
                    Box(
                        modifier = Modifier.fillMaxSize(),
                        contentAlignment = Alignment.TopCenter,
                    ) {
                        when (pageTab) {
                            HomeTab.DOWNLOAD -> DownloadTab(
                                state = state,
                                onLinksChange = viewModel::updateLinks,
                                onAppend = viewModel::appendLinks,
                                onClear = viewModel::clearLinks,
                                onStart = viewModel::startDownload,
                                onCancel = viewModel::cancelDownload,
                                topPadding = contentTopPadding,
                            )
                            HomeTab.SEARCH -> SearchTab(
                                state = state,
                                tiktokEnabled = state.tiktokSearchEnabled,
                                onSearch = { query -> viewModel.searchYouTube(query) },
                                onPlay = viewModel::playSearchResult,
                                onAdd = viewModel::addSearchResultToLinks,
                                topPadding = contentTopPadding,
                            )
                            HomeTab.PLAYLISTS -> PlaylistsTab(
                                state = state,
                                busy = busy,
                                onLinksChange = viewModel::updateLinks,
                                onAppend = viewModel::appendLinks,
                                onClear = viewModel::clearLinks,
                                onPlaylist = viewModel::setPlaylist,
                                onStart = viewModel::startDownload,
                                onCancel = viewModel::cancelDownload,
                                topPadding = contentTopPadding,
                            )
                            HomeTab.HISTORY -> HistoryTab(
                                state = state,
                                onClearLog = viewModel::clearLog,
                                topPadding = contentTopPadding,
                            )
                            HomeTab.SETTINGS -> SettingsTab(
                                state = settingsState,
                                busy = busy,
                                viewModel = viewModel,
                                topPadding = contentTopPadding,
                            )
                        }
                    }
                }
            }
            TopAppBar(
                modifier = Modifier
                    .align(Alignment.TopCenter)
                    .fillMaxWidth()
                    .then(topGlass),
                title = {
                    if (tab == HomeTab.DOWNLOAD) {
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(12.dp),
                        ) {
                            Image(
                                painter = painterResource(R.drawable.ic_videofetch_mark),
                                contentDescription = null,
                                modifier = Modifier.size(40.dp),
                            )
                            Column {
                                Text(
                                    text = "VideoFetch",
                                    style = typography.titleLarge,
                                    fontWeight = FontWeight.SemiBold,
                                )
                                Text(
                                    text = stringResource(R.string.tagline),
                                    style = typography.bodySmall,
                                    color = colors.onSurfaceVariant,
                                )
                            }
                        }
                    } else {
                        Text(
                            text = stringResource(
                                when (tab) {
                                    HomeTab.SEARCH -> R.string.nav_search
                                    HomeTab.PLAYLISTS -> R.string.nav_playlists
                                    HomeTab.HISTORY -> R.string.nav_history
                                    else -> R.string.nav_settings
                                }
                            ),
                            style = typography.titleLarge,
                            fontWeight = FontWeight.SemiBold,
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = Color.Transparent,
                    scrolledContainerColor = Color.Transparent,
                    titleContentColor = colors.onBackground,
                ),
            )
            FloatingNavBar(
                selected = tab,
                onSelect = { selectTab(it) },
                hazeState = hazeState,
                blurEnabled = blurActive,
                modifier = Modifier.align(Alignment.BottomCenter),
            )
            state.playingResult?.let { result ->
                VideoPlayerOverlay(
                    result = result,
                    loading = state.playbackLoading,
                    urls = state.playbackUrls,
                    error = state.playbackError,
                    quality = state.playbackQuality,
                    onQuality = viewModel::setPlaybackQuality,
                    onDismiss = viewModel::closePlayer,
                    onAdd = { viewModel.addSearchResultToLinks(result) },
                    backProgress = playerBackProgress,
                )
            }
        }
    }
}

@Composable
private fun FloatingNavBar(
    selected: HomeTab,
    onSelect: (HomeTab) -> Unit,
    hazeState: HazeState,
    blurEnabled: Boolean,
    modifier: Modifier = Modifier,
) {
    val colors = MaterialTheme.colorScheme
    val itemColors = NavigationBarItemDefaults.colors(
        selectedIconColor = colors.onSecondaryContainer,
        selectedTextColor = colors.onSurface,
        indicatorColor = colors.secondaryContainer,
        unselectedIconColor = colors.onSurfaceVariant,
        unselectedTextColor = colors.onSurfaceVariant,
    )
    val blurEnabled = blurEnabled && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S
    val dark = colors.background.luminance() < 0.5f
    val glassAlpha = if (dark) 0.72f else 0.84f
    val tintAlpha = if (dark) 0.36f else 0.2f
    val glassModifier = if (blurEnabled) {
        Modifier.hazeEffect(
            state = hazeState,
            style = HazeStyle(
                backgroundColor = colors.surfaceContainerHigh.copy(alpha = glassAlpha),
                tints = listOf(HazeTint(colors.surfaceContainerHigh.copy(alpha = tintAlpha))),
                blurRadius = 16.dp,
                noiseFactor = 0f,
            ),
        )
    } else {
        Modifier
    }
    Surface(
        modifier = modifier
            .navigationBarsPadding()
            .padding(horizontal = 20.dp, vertical = 12.dp)
            .fillMaxWidth()
            .clip(RoundedCornerShape(32.dp))
            .then(glassModifier),
        shape = RoundedCornerShape(32.dp),
        color = if (blurEnabled) Color.Transparent else colors.surfaceContainerHigh,
        tonalElevation = if (blurEnabled) 0.dp else 3.dp,
        shadowElevation = 0.dp,
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 6.dp, vertical = 4.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            NavItem(
                selected = selected == HomeTab.DOWNLOAD,
                onClick = { onSelect(HomeTab.DOWNLOAD) },
                icon = DownloadIcon,
                label = stringResource(R.string.nav_download),
                colors = itemColors,
                modifier = Modifier.weight(1f),
            )
            NavItem(
                selected = selected == HomeTab.SEARCH,
                onClick = { onSelect(HomeTab.SEARCH) },
                icon = Icons.Filled.Search,
                label = stringResource(R.string.nav_search),
                colors = itemColors,
                modifier = Modifier.weight(1f),
            )
            NavItem(
                selected = selected == HomeTab.PLAYLISTS,
                onClick = { onSelect(HomeTab.PLAYLISTS) },
                icon = Icons.AutoMirrored.Filled.List,
                label = stringResource(R.string.nav_playlists),
                colors = itemColors,
                modifier = Modifier.weight(1f),
            )
            NavItem(
                selected = selected == HomeTab.HISTORY,
                onClick = { onSelect(HomeTab.HISTORY) },
                icon = HistoryIcon,
                label = stringResource(R.string.nav_history),
                colors = itemColors,
                modifier = Modifier.weight(1f),
            )
            NavItem(
                selected = selected == HomeTab.SETTINGS,
                onClick = { onSelect(HomeTab.SETTINGS) },
                icon = Icons.Filled.Settings,
                label = stringResource(R.string.nav_settings),
                colors = itemColors,
                modifier = Modifier.weight(1f),
            )
        }
    }
}

@Composable
private fun RowScope.NavItem(
    selected: Boolean,
    onClick: () -> Unit,
    icon: ImageVector,
    label: String,
    colors: androidx.compose.material3.NavigationBarItemColors,
    modifier: Modifier = Modifier,
) {
    NavigationBarItem(
        selected = selected,
        onClick = onClick,
        icon = {
            Icon(
                imageVector = icon,
                contentDescription = null,
                modifier = Modifier.size(22.dp),
            )
        },
        label = {
            Text(
                text = label,
                style = MaterialTheme.typography.labelMedium,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        },
        modifier = modifier.height(64.dp),
        colors = colors,
    )
}

@Composable
private fun DownloadTab(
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
private fun SearchTab(
    topPadding: Dp,
    state: DownloadUiState,
    tiktokEnabled: Boolean,
    onSearch: (String) -> Unit,
    onPlay: (SearchResult) -> Unit,
    onAdd: (SearchResult) -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    val typography = MaterialTheme.typography
    val context = LocalContext.current
    var query by rememberSaveable { mutableStateOf(state.searchQuery) }
    var source by rememberSaveable { mutableStateOf(0) }
    val tikTokMode = tiktokEnabled && source == 1
    var tiktokUrl by rememberSaveable { mutableStateOf<String?>(null) }
    var tiktokResults by remember { mutableStateOf(emptyList<SearchResult>()) }
    var tiktokLoading by remember { mutableStateOf(false) }
    var tiktokStatus by remember { mutableStateOf<String?>(null) }
    val tiktokFallbackTitle = stringResource(R.string.tiktok_link_title)
    val tiktokWaitingText = when (tiktokStatus) {
        "captcha" -> stringResource(R.string.tiktok_captcha_hint)
        "login" -> stringResource(R.string.tiktok_login_hint)
        else -> stringResource(R.string.tiktok_web_waiting)
    }
    val busy = state.searching
    val triggerSearch = {
        val text = query.trim().take(200)
        if (text.isNotEmpty() && !busy) {
            if (tikTokMode) {
                tiktokResults = emptyList()
                tiktokStatus = null
                tiktokLoading = true
                tiktokUrl = "https://www.tiktok.com/search?q=" + Uri.encode(text)
            } else {
                onSearch(text)
            }
        }
    }
    LazyColumn(
        modifier = Modifier
            .widthIn(max = 720.dp)
            .fillMaxSize(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = topPadding, bottom = 128.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item {
            SectionCard {
                OutlinedTextField(
                    value = query,
                    onValueChange = { query = it.take(200) },
                    enabled = !busy,
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(14.dp),
                    textStyle = typography.bodyLarge,
                    placeholder = {
                        Text(
                            text = stringResource(R.string.search_placeholder),
                            style = typography.bodyMedium,
                            color = colors.onSurfaceVariant.copy(alpha = 0.85f),
                        )
                    },
                    keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                    keyboardActions = KeyboardActions(onSearch = { triggerSearch() }),
                    trailingIcon = {
                        IconButton(
                            onClick = { triggerSearch() },
                            enabled = !busy && query.isNotBlank(),
                            modifier = Modifier.size(48.dp),
                        ) {
                            Icon(
                                imageVector = Icons.Filled.Search,
                                contentDescription = stringResource(R.string.search_action),
                                tint = if (query.isNotBlank()) colors.primary else colors.onSurfaceVariant,
                            )
                        }
                    },
                )
                if (tiktokEnabled) {
                    Spacer(modifier = Modifier.height(8.dp))
                    SegmentedChoice(
                        options = listOf(
                            stringResource(R.string.search_source_youtube) to 0,
                            stringResource(R.string.search_source_tiktok) to 1,
                        ),
                        selected = source,
                        enabled = !busy,
                        onSelect = { source = it },
                    )
                }
            }
        }
        if (tikTokMode) {
            if (tiktokUrl != null) {
                item {
                    SectionCard {
                        Text(
                            text = stringResource(R.string.tiktok_web_hint),
                            style = typography.bodySmall,
                            color = colors.onSurfaceVariant,
                        )
                        Spacer(modifier = Modifier.height(8.dp))
                        TikTokWebView(
                            url = tiktokUrl ?: "",
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(340.dp)
                                .clip(RoundedCornerShape(12.dp)),
                            onStatus = { status -> tiktokStatus = status },
                            onResults = { raw ->
                                try {
                                    val array = JSONArray(raw)
                                    val parsed = buildList {
                                        val count = minOf(array.length(), 20)
                                        for (i in 0 until count) {
                                            val item = array.optJSONObject(i) ?: continue
                                            val link = item.optString("url").trim()
                                            if (link.length > 2048 || !link.contains("/video/") || !UrlUtils.isTikTokUrl(link)) continue
                                            val title = item.optString("title").trim().take(300).ifBlank { tiktokFallbackTitle }
                                            val thumb = item.optString("thumbnail").trim()
                                                .takeIf { it.startsWith("https://") && it.length <= 2048 }.orEmpty()
                                            add(
                                                SearchResult(
                                                    id = link,
                                                    title = title,
                                                    channel = "",
                                                    duration = "",
                                                    url = link,
                                                    thumbnailUrl = thumb,
                                                )
                                            )
                                        }
                                    }
                                    if (parsed.isNotEmpty()) {
                                        tiktokResults = parsed
                                        tiktokLoading = false
                                        tiktokStatus = null
                                    }
                                } catch (_: Throwable) {
                                }
                            },
                        )
                        if (tiktokLoading) {
                            Spacer(modifier = Modifier.height(10.dp))
                            LinearProgressIndicator(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .height(4.dp),
                                color = colors.primary,
                                trackColor = colors.surfaceVariant,
                            )
                            Spacer(modifier = Modifier.height(6.dp))
                            Text(
                                text = tiktokWaitingText,
                                style = typography.bodySmall,
                                color = colors.onSurfaceVariant,
                            )
                        }
                    }
                }
                if (tiktokResults.isNotEmpty()) {
                    item {
                        Text(
                            text = stringResource(R.string.search_results, tiktokResults.size),
                            style = typography.labelLarge,
                            color = colors.onSurfaceVariant,
                            modifier = Modifier.padding(start = 4.dp),
                        )
                    }
                    items(tiktokResults, key = { it.id }, contentType = { "tiktok_result" }) { result ->
                        SearchResultCard(
                            result = result,
                            onPlay = { onPlay(result) },
                            onAdd = { onAdd(result) },
                        )
                    }
                } else if (!tiktokLoading) {
                    item {
                        SectionCard {
                            Text(
                                text = tiktokWaitingText,
                                style = typography.bodyMedium,
                                color = colors.onSurfaceVariant,
                            )
                        }
                    }
                }
            } else {
                item {
                    SectionCard {
                        Text(
                            text = stringResource(R.string.search_idle),
                            style = typography.bodyMedium,
                            color = colors.onSurfaceVariant,
                        )
                    }
                }
            }
        } else {
            if (state.searching) {
                item {
                    LinearProgressIndicator(
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(4.dp),
                        color = colors.primary,
                        trackColor = colors.surfaceVariant,
                    )
                }
            }
            state.searchError?.let { error ->
                item {
                    SectionCard {
                        Text(
                            text = error,
                            style = typography.bodyMedium,
                            color = colors.error,
                        )
                    }
                }
            }
            if (!state.searching && state.searchResults.isNotEmpty()) {
                item {
                    Text(
                        text = stringResource(R.string.search_results, state.searchResults.size),
                        style = typography.labelLarge,
                        color = colors.onSurfaceVariant,
                        modifier = Modifier.padding(start = 4.dp),
                    )
                }
                items(state.searchResults, key = { it.id }, contentType = { "search_result" }) { result ->
                    SearchResultCard(
                        result = result,
                        onPlay = { onPlay(result) },
                        onAdd = { onAdd(result) },
                    )
                }
            } else if (!state.searching && state.searchError == null) {
                item {
                    SectionCard {
                        Text(
                            text = stringResource(R.string.search_idle),
                            style = typography.bodyMedium,
                            color = colors.onSurfaceVariant,
                        )
                    }
                }
            }
        }
    }
}

private fun isAllowedTikTokUrl(uri: Uri): Boolean {
    val host = uri.host?.lowercase().orEmpty()
    return uri.scheme == "https" && (host == "tiktok.com" || host.endsWith(".tiktok.com"))
}

@SuppressLint("SetJavaScriptEnabled")
@Composable
private fun TikTokWebView(
    url: String,
    onResults: (String) -> Unit,
    onStatus: (String) -> Unit,
    modifier: Modifier = Modifier,
) {
    val bridge = remember { TikTokBridge() }
    bridge.onResults = onResults
    bridge.onStatus = onStatus
    AndroidView(
        factory = { ctx ->
            if (!BuildConfig.DEBUG) WebView.setWebContentsDebuggingEnabled(false)
            WebView(ctx).apply webView@ {
                settings.javaScriptEnabled = true
                settings.javaScriptCanOpenWindowsAutomatically = false
                settings.setSupportMultipleWindows(false)
                settings.domStorageEnabled = true
                settings.cacheMode = WebSettings.LOAD_DEFAULT
                settings.allowFileAccess = false
                settings.allowContentAccess = false
                settings.allowFileAccessFromFileURLs = false
                settings.allowUniversalAccessFromFileURLs = false
                settings.setGeolocationEnabled(false)
                settings.mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    settings.safeBrowsingEnabled = true
                }
                CookieManager.getInstance().apply {
                    setAcceptCookie(true)
                    setAcceptThirdPartyCookies(this@webView, true)
                }
                addJavascriptInterface(bridge, "vfBridge")
                webChromeClient = object : WebChromeClient() {
                    override fun onPermissionRequest(request: PermissionRequest) {
                        request.deny()
                    }

                    override fun onGeolocationPermissionsShowPrompt(
                        origin: String,
                        callback: GeolocationPermissions.Callback,
                    ) {
                        callback.invoke(origin, false, false)
                    }
                }
                webViewClient = object : WebViewClient() {
                    override fun shouldOverrideUrlLoading(
                        view: WebView,
                        request: WebResourceRequest,
                    ): Boolean = !isAllowedTikTokUrl(request.url)

                    override fun onPageFinished(view: WebView, pageUrl: String) {
                        CookieManager.getInstance().flush()
                        if (isAllowedTikTokUrl(Uri.parse(pageUrl))) {
                            view.evaluateJavascript(TIKTOK_EXTRACT_JS, null)
                        }
                    }
                }
            }
        },
        update = { view ->
            if (view.tag != url) {
                view.tag = url
                if (isAllowedTikTokUrl(Uri.parse(url))) view.loadUrl(url)
            }
        },
        modifier = modifier,
    )
}

@Composable
private fun SearchResultCard(
    result: SearchResult,
    onPlay: () -> Unit,
    onAdd: () -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    val typography = MaterialTheme.typography
    val context = LocalContext.current
    val imageRequest = remember(result.thumbnailUrl) {
        ImageRequest.Builder(context)
            .data(result.thumbnailUrl)
            .size(256, 144)
            .crossfade(false)
            .build()
    }
    Card(
        colors = CardDefaults.cardColors(containerColor = colors.surfaceContainerLow),
        shape = RoundedCornerShape(20.dp),
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onPlay),
    ) {
        Row(
            modifier = Modifier.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Box(
                modifier = Modifier
                    .width(128.dp)
                    .height(72.dp)
                    .clip(RoundedCornerShape(12.dp))
                    .background(colors.surfaceContainerHighest),
                contentAlignment = Alignment.Center,
            ) {
                AsyncImage(
                    model = imageRequest,
                    contentDescription = null,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier.fillMaxSize(),
                )
                Box(
                    modifier = Modifier
                        .size(28.dp)
                        .clip(CircleShape)
                        .background(Color.Black.copy(alpha = 0.55f)),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(
                        imageVector = Icons.Filled.PlayArrow,
                        contentDescription = stringResource(R.string.search_play),
                        tint = Color.White,
                        modifier = Modifier.size(18.dp),
                    )
                }
                if (result.duration.isNotBlank()) {
                    Surface(
                        color = Color.Black.copy(alpha = 0.75f),
                        shape = RoundedCornerShape(5.dp),
                        modifier = Modifier
                            .align(Alignment.BottomEnd)
                            .padding(4.dp),
                    ) {
                        Text(
                            text = result.duration,
                            color = Color.White,
                            style = typography.labelSmall,
                            modifier = Modifier.padding(horizontal = 5.dp, vertical = 1.dp),
                        )
                    }
                }
            }
            Spacer(modifier = Modifier.width(12.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = result.title,
                    style = typography.bodyMedium,
                    fontWeight = FontWeight.Medium,
                    color = colors.onSurface,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                Spacer(modifier = Modifier.height(3.dp))
                Text(
                    text = result.channel,
                    style = typography.bodySmall,
                    color = colors.onSurfaceVariant,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Spacer(modifier = Modifier.height(2.dp))
                TextButton(
                    onClick = onAdd,
                    contentPadding = PaddingValues(horizontal = 8.dp, vertical = 0.dp),
                    modifier = Modifier.heightIn(min = 36.dp),
                ) {
                    Text(
                        text = stringResource(R.string.search_add),
                        style = typography.labelMedium,
                    )
                }
            }
        }
    }
}

@Composable
private fun VideoPlayerOverlay(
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

@Composable
private fun PlaylistsTab(
    topPadding: Dp,
    state: DownloadUiState,
    busy: Boolean,
    onLinksChange: (String) -> Unit,
    onAppend: (String) -> Unit,
    onClear: () -> Unit,
    onPlaylist: (Boolean) -> Unit,
    onStart: () -> Unit,
    onCancel: () -> Unit,
) {
    val context = LocalContext.current
    val colors = MaterialTheme.colorScheme
    val typography = MaterialTheme.typography
    LazyColumn(
        modifier = Modifier
            .widthIn(max = 720.dp)
            .fillMaxSize(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = topPadding, bottom = 128.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        item {
            SectionCard {
                Text(
                    text = stringResource(R.string.playlists_description),
                    style = typography.bodyMedium,
                    color = colors.onSurfaceVariant,
                )
                OutlinedTextField(
                    value = state.linksInput,
                    onValueChange = onLinksChange,
                    enabled = !busy,
                    modifier = Modifier
                        .fillMaxWidth()
                        .heightIn(min = 120.dp),
                    minLines = 3,
                    shape = RoundedCornerShape(16.dp),
                    textStyle = typography.bodyLarge,
                    placeholder = {
                        Text(
                            text = stringResource(R.string.playlists_hint),
                            style = typography.bodyMedium,
                            color = colors.onSurfaceVariant.copy(alpha = 0.75f),
                        )
                    },
                )
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    verticalAlignment = Alignment.CenterVertically,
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
                    OutlinedButton(
                        onClick = {
                            val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                            val text = clipboard.primaryClip?.getItemAt(0)?.coerceToText(context)?.toString().orEmpty().trim()
                            if (text.isNotEmpty()) onAppend(text)
                        },
                        enabled = !busy,
                        modifier = Modifier.heightIn(min = 48.dp),
                    ) { Text(stringResource(R.string.paste), style = typography.labelLarge) }
                    TextButton(
                        onClick = onClear,
                        enabled = !busy && state.linksInput.isNotEmpty(),
                        modifier = Modifier.heightIn(min = 48.dp),
                    ) { Text(stringResource(R.string.clear), style = typography.labelLarge) }
                }
                Text(
                    text = stringResource(R.string.playlists_note),
                    style = typography.bodySmall,
                    color = colors.onSurfaceVariant,
                )
            }
        }
        item {
            if (state.downloading) {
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
                        LinearProgressIndicator(
                            progress = { state.progress },
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(6.dp),
                            color = colors.primary,
                            trackColor = colors.surfaceVariant,
                        )
                        Text(
                            text = state.status,
                            style = typography.bodyLarge,
                            color = colors.onSurface,
                            modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
                        )
                        OutlinedButton(
                            onClick = onCancel,
                            modifier = Modifier
                                .fillMaxWidth()
                                .heightIn(min = 52.dp),
                            shape = RoundedCornerShape(18.dp),
                        ) { Text(stringResource(R.string.cancel), style = typography.labelLarge) }
                    }
                }
            } else {
                Button(
                    onClick = {
                        onPlaylist(true)
                        onStart()
                    },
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
                    Icon(
                        imageVector = DownloadIcon,
                        contentDescription = null,
                        modifier = Modifier.size(20.dp),
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(
                        text = stringResource(R.string.playlists_action),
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

@Composable
private fun HistoryTab(
    topPadding: Dp,
    state: DownloadUiState,
    onClearLog: () -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    val typography = MaterialTheme.typography
    LazyColumn(
        modifier = Modifier
            .widthIn(max = 720.dp)
            .fillMaxSize(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = topPadding, bottom = 128.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        item {
            SectionCard {
                if (state.log.isBlank()) {
                    Text(
                        text = stringResource(R.string.history_empty),
                        style = typography.bodyMedium,
                        color = colors.onSurfaceVariant,
                    )
                } else {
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
                                fontFamily = RobotoMonoFamily,
                                modifier = Modifier.padding(14.dp),
                            )
                        }
                    }
                    TextButton(
                        onClick = onClearLog,
                        modifier = Modifier
                            .align(Alignment.End)
                            .heightIn(min = 48.dp),
                    ) {
                        Text(
                            text = stringResource(R.string.clear_log),
                            style = typography.labelLarge,
                        )
                    }
                }
            }
        }
    }
}

private enum class SettingsSheet { FORMAT, QUALITY, SUBTITLE_LANGUAGE, THEME }

/** Blur needs Android 12, and the AMOLED theme keeps its bars pure black. */
private fun blurAvailable(theme: AppTheme): Boolean =
    theme != AppTheme.AMOLED && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S

@Immutable
private data class SettingsUiState(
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
private fun SettingsTab(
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

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun <T> ChoiceSheet(
    title: String,
    options: List<Pair<String, T>>,
    selected: T,
    onSelect: (T) -> Unit,
    onDismiss: () -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    ModalBottomSheet(
        onDismissRequest = onDismiss,
        containerColor = colors.surfaceContainerLow,
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .navigationBarsPadding()
                .padding(bottom = 12.dp),
        ) {
            Text(
                text = title,
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.SemiBold,
                color = colors.onSurface,
                modifier = Modifier.padding(start = 24.dp, end = 24.dp, top = 4.dp, bottom = 8.dp),
            )
            options.forEach { (label, value) ->
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .heightIn(min = 56.dp)
                        .clickable { onSelect(value) }
                        .padding(horizontal = 24.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text(
                        text = label,
                        style = MaterialTheme.typography.bodyLarge,
                        color = colors.onSurface,
                        modifier = Modifier.weight(1f),
                    )
                    RadioButton(
                        selected = value == selected,
                        onClick = null,
                    )
                }
            }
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

@Composable
private fun SectionCard(title: String? = null, content: @Composable ColumnScope.() -> Unit) {
    ElevatedCard(
        colors = CardDefaults.elevatedCardColors(
            containerColor = MaterialTheme.colorScheme.surfaceContainerLow,
        ),
        elevation = CardDefaults.elevatedCardElevation(defaultElevation = 1.dp),
        shape = RoundedCornerShape(24.dp),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(
            modifier = Modifier.padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            if (title != null) {
                Text(
                    text = title,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.SemiBold,
                    color = MaterialTheme.colorScheme.onSurface,
                )
            }
            content()
        }
    }
}

@Composable
private fun SettingLabel(text: String) {
    Text(
        text = text,
        style = MaterialTheme.typography.labelLarge,
        color = MaterialTheme.colorScheme.onSurfaceVariant,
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
        modifier = modifier
            .fillMaxWidth()
            .heightIn(min = 48.dp),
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
