package com.videofetch.app

import android.net.Uri
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.Dp
import coil.compose.AsyncImage
import coil.request.ImageRequest
import org.json.JSONArray

@Composable
internal fun SearchTab(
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
