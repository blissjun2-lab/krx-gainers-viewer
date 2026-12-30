package kr.krx.gainers.viewer

import android.annotation.SuppressLint
import android.app.Activity
import android.content.ActivityNotFoundException
import android.content.Intent
import android.graphics.Color
import android.net.Uri
import android.os.Bundle
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import java.io.ByteArrayInputStream
import java.net.HttpURLConnection
import java.net.URL

/**
 * KRX 급등주 뷰어
 *
 * 로컬 asset(index.html + gainers.js/gainers.json)으로 UI를 띄우고,
 * 새로고침 시 GitHub raw의 data/gainers.json을 내려받아 최신 거래일의 급등주·이슈를 표시한다.
 * 외부 https 링크(네이버 증권 종목 페이지 등)는 WebView 안이 아니라 기본 브라우저로 연다.
 *
 * 카드 안 '추정 거래대금' 막대는 네이버 차트 JSON API(api.stock.naver.com)를 쓰고,
 * 장중 실시간 현재가(v1.5.1)는 네이버 증권 모바일 시세 API(m.stock.naver.com/api/stock/{code}/basic)를 쓴다.
 * 이 API들은 Origin 헤더가 null인 요청(WebView의 file:// 페이지)을 403으로 거부하거나 CORS 헤더가 없다.
 * 그래서 해당 API 요청만 shouldInterceptRequest에서 네이티브로 대신 받아와
 * Access-Control-Allow-Origin: * 응답으로 돌려준다.
 */
class MainActivity : Activity() {

    private lateinit var webView: WebView

    @SuppressLint("SetJavaScriptEnabled")
    @Suppress("DEPRECATION")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        webView = WebView(this).apply {
            setBackgroundColor(Color.WHITE)
            settings.apply {
                javaScriptEnabled = true
                domStorageEnabled = true
                allowFileAccess = true
                allowFileAccessFromFileURLs = true
                allowUniversalAccessFromFileURLs = true
                cacheMode = WebSettings.LOAD_DEFAULT
                mediaPlaybackRequiresUserGesture = true
                textZoom = 100
                builtInZoomControls = false
                displayZoomControls = false
            }
            webViewClient = object : WebViewClient() {
                override fun shouldInterceptRequest(view: WebView?, request: WebResourceRequest?): WebResourceResponse? {
                    return interceptNaverApi(request)
                }

                override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest?): Boolean {
                    val url = request?.url?.toString() ?: return false
                    return openExternalIfNeeded(url)
                }

                override fun shouldOverrideUrlLoading(view: WebView?, url: String?): Boolean {
                    return openExternalIfNeeded(url ?: return false)
                }
            }
        }

        setContentView(webView)
        webView.loadUrl("file:///android_asset/index.html")
    }

    /** 로컬 asset이 아니면 기본 브라우저로 연다. */
    private fun openExternalIfNeeded(url: String): Boolean {
        if (url.startsWith("file:///android_asset/") || url == "about:blank") return false
        return try {
            startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
            true
        } catch (e: ActivityNotFoundException) {
            true
        }
    }

    /**
     * 네이버 시세 JSON API만 가로채서(https://api.stock.naver.com/chart/domestic/item/...,
     * https://api.stock.naver.com/stock/..., https://m.stock.naver.com/api/stock/...)
     * 네이티브 HTTP 요청(Origin 헤더 없음)으로 받아온 뒤 CORS 헤더를 붙여 돌려준다.
     * 그 밖의 요청은 null을 돌려 WebView 기본 처리로 넘긴다.
     */
    private fun interceptNaverApi(request: WebResourceRequest?): WebResourceResponse? {
        val req = request ?: return null
        val uri = req.url ?: return null
        if (req.method != "GET") return null
        val host = uri.host ?: return null
        val path = uri.path ?: return null
        val allowed = (host == "api.stock.naver.com" && (path.startsWith("/chart/domestic/item/") || path.startsWith("/stock/"))) ||
            (host == "m.stock.naver.com" && path.startsWith("/api/stock/"))
        if (!allowed) return null
        return fetchNaverApi(uri.toString())
    }

    private fun fetchNaverApi(url: String): WebResourceResponse {
        var conn: HttpURLConnection? = null
        try {
            val c = (URL(url).openConnection() as HttpURLConnection).apply {
                requestMethod = "GET"
                connectTimeout = 8000
                readTimeout = 8000
                setRequestProperty("Accept", "application/json")
                // Origin 헤더는 붙이지 않는다 — api.stock.naver.com은 Origin: null을 403으로 거부한다.
            }
            conn = c
            val status = c.responseCode
            val stream = if (status in 200..299) c.inputStream else c.errorStream
            val body = stream?.use { it.readBytes() } ?: ByteArray(0)
            val headers = mapOf(
                "Access-Control-Allow-Origin" to "*",
                "Cache-Control" to "no-store",
                "Content-Type" to "application/json; charset=utf-8"
            )
            return if (status in 200..299) {
                WebResourceResponse("application/json", "utf-8", 200, "OK", headers, ByteArrayInputStream(body))
            } else {
                WebResourceResponse(
                    "application/json", "utf-8", status.coerceIn(400, 599), "NAVER_ERROR", headers,
                    ByteArrayInputStream(body)
                )
            }
        } catch (e: Exception) {
            val body = "{\"error\":\"naver_chart_unreachable\"}".toByteArray(Charsets.UTF_8)
            return WebResourceResponse(
                "application/json", "utf-8", 502, "Bad Gateway",
                mapOf("Access-Control-Allow-Origin" to "*", "Cache-Control" to "no-store"),
                ByteArrayInputStream(body)
            )
        } finally {
            conn?.disconnect()
        }
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        if (this::webView.isInitialized && webView.canGoBack()) {
            webView.goBack()
        } else {
            super.onBackPressed()
        }
    }

    override fun onDestroy() {
        if (this::webView.isInitialized) {
            webView.destroy()
        }
        super.onDestroy()
    }
}
