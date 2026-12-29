package com.videofetch.app

import android.annotation.SuppressLint
import android.net.Uri
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.webkit.CookieManager
import android.webkit.GeolocationPermissions
import android.webkit.JavascriptInterface
import android.webkit.PermissionRequest
import android.webkit.WebChromeClient
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebResourceRequest
import android.webkit.WebViewClient
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView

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

private fun isAllowedTikTokUrl(uri: Uri): Boolean {
    val host = uri.host?.lowercase().orEmpty()
    return uri.scheme == "https" && (host == "tiktok.com" || host.endsWith(".tiktok.com"))
}

@SuppressLint("SetJavaScriptEnabled")
@Composable
internal fun TikTokWebView(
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
