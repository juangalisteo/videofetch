package com.videofetch.app

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.PredictiveBackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import dev.chrisbanes.haze.HazeState
import dev.chrisbanes.haze.HazeStyle
import dev.chrisbanes.haze.HazeTint
import dev.chrisbanes.haze.hazeEffect
import dev.chrisbanes.haze.hazeSource
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import kotlinx.coroutines.flow.collect

private enum class HomeTab { DOWNLOAD, SEARCH, PLAYLISTS, HISTORY, SETTINGS }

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

    override fun onStart() {
        super.onStart()
        viewModel.resumeIfPaused()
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
