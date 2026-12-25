#!/usr/bin/env python3
"""
crear_claude_kill.py
====================
Guarda este archivo en la misma carpeta que Claude.html y ejecuta:
    python crear_claude_kill.py

Crea toda la estructura del proyecto Android "Claude Kill" listo para GitHub.
"""
from pathlib import Path

if not Path("Claude.html").exists():
    print("ERROR: Claude.html no está en esta carpeta.")
    print("Coloca este script junto a Claude.html y vuelve a intentarlo.")
    raise SystemExit(1)

# --- Directorios ---
dirs = [
    ".github/workflows",
    "app/src/main/assets",
    "app/src/main/java/com/claude/app",
    "app/src/main/res/drawable",
    "app/src/main/res/mipmap-anydpi-v26",
    "app/src/main/res/values",
]
for d in dirs:
    Path(d).mkdir(parents=True, exist_ok=True)

# --- Copiar Claude.html como index.html ---
Path("app/src/main/assets/index.html").write_bytes(Path("Claude.html").read_bytes())

# --- Todos los archivos del proyecto ---
files = {
    ".gitignore": r"""*.iml
.gradle/
/local.properties
/.idea/
.DS_Store
/build/
app/build/
build/
""",

    "settings.gradle": r"""pluginManagement {
    repositories { google(); mavenCentral(); gradlePluginPortal() }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories { google(); mavenCentral() }
}
rootProject.name = "UnlimitedClaude"
include ':app'
""",

    "build.gradle": r"""plugins {
    id 'com.android.application' version '8.5.2' apply false
    id 'org.jetbrains.kotlin.android' version '1.9.24' apply false
}
""",

    "gradle.properties": r"""org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
kotlin.code.style=official
android.nonTransitiveRClass=true
""",

    "app/build.gradle": r"""plugins {
    id 'com.android.application'
    id 'org.jetbrains.kotlin.android'
}
android {
    namespace 'com.claude.app'
    compileSdk 34
    defaultConfig {
        applicationId "com.claude.app"
        minSdk 24
        targetSdk 34
        versionCode 1
        versionName "1.0"
    }
    buildTypes {
        debug { minifyEnabled false }
        release {
            minifyEnabled false
            proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
        }
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_17
        targetCompatibility JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = '17' }
}
dependencies {
    implementation 'androidx.appcompat:appcompat:1.7.0'
    implementation 'androidx.webkit:webkit:1.12.1'
}
""",

    "app/proguard-rules.pro": r"# vacío",

    "app/src/main/AndroidManifest.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
    <application
        android:allowBackup="true"
        android:icon="@mipmap/ic_launcher"
        android:label="@string/app_name"
        android:supportsRtl="true"
        android:theme="@style/Theme.UnlimitedClaude"
        android:usesCleartextTraffic="true">
        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
""",

    "app/src/main/java/com/claude/app/MainActivity.kt": r"""package com.claude.app

import android.annotation.SuppressLint
import android.os.Bundle
import android.os.Message
import android.view.ViewGroup
import android.webkit.CookieManager
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.appcompat.app.AppCompatActivity
import androidx.webkit.WebViewAssetLoader

class MainActivity : AppCompatActivity() {

    private lateinit var webView: WebView

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        webView = WebView(this)
        setContentView(webView)

        val s = webView.settings
        s.javaScriptEnabled = true
        s.domStorageEnabled = true
        s.databaseEnabled = true
        s.setSupportMultipleWindows(true)
        s.javaScriptCanOpenWindowsAutomatically = true
        s.loadWithOverviewMode = true
        s.useWideViewPort = true
        s.mixedContentMode = WebSettings.MIXED_CONTENT_ALWAYS_ALLOW

        CookieManager.getInstance().setAcceptCookie(true)
        CookieManager.getInstance().setAcceptThirdPartyCookies(webView, true)

        val assetLoader = WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        webView.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(
                view: WebView, request: WebResourceRequest
            ): WebResourceResponse? = assetLoader.shouldInterceptRequest(request.url)
        }

        webView.webChromeClient = object : WebChromeClient() {
            override fun onCreateWindow(
                view: WebView?, isDialog: Boolean,
                isUserGesture: Boolean, resultMsg: Message
            ): Boolean {
                val popup = WebView(this@MainActivity)
                popup.settings.javaScriptEnabled = true
                popup.settings.domStorageEnabled = true
                popup.settings.setSupportMultipleWindows(true)
                popup.settings.javaScriptCanOpenWindowsAutomatically = true
                CookieManager.getInstance().setAcceptThirdPartyCookies(popup, true)
                popup.webViewClient = object : WebViewClient() {
                    override fun shouldOverrideUrlLoading(
                        view: WebView, request: WebResourceRequest
                    ): Boolean = false
                }
                popup.webChromeClient = object : WebChromeClient() {
                    override fun onCloseWindow(window: WebView) {
                        (window.parent as? ViewGroup)?.removeView(window)
                        window.destroy()
                    }
                }
                (webView.parent as ViewGroup).addView(
                    popup,
                    ViewGroup.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT,
                        ViewGroup.LayoutParams.MATCH_PARENT
                    )
                )
                val transport = resultMsg.obj as WebView.WebViewTransport
                transport.webView = popup
                resultMsg.sendToTarget()
                return true
            }
        }

        webView.loadUrl("https://appassets.androidplatform.net/assets/index.html")
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        if (::webView.isInitialized && webView.canGoBack()) webView.goBack()
        else super.onBackPressed()
    }
}
""",

    "app/src/main/res/values/strings.xml": r"""<resources>
    <string name="app_name">Claude Kill</string>
</resources>
""",

    "app/src/main/res/values/colors.xml": r"""<resources>
    <color name="ic_launcher_background">#1A1A1A</color>
    <color name="app_background">#1A1A1A</color>
</resources>
""",

    "app/src/main/res/values/themes.xml": r"""<resources>
    <style name="Theme.UnlimitedClaude" parent="Theme.AppCompat.NoActionBar">
        <item name="android:windowBackground">@color/app_background</item>
        <item name="android:statusBarColor">#1A1A1A</item>
        <item name="android:navigationBarColor">#1A1A1A</item>
    </style>
</resources>
""",

    "app/src/main/res/drawable/ic_launcher_foreground.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#FF6B35"
        android:pathData="M54,44 A10,10 0 1,0 54,64 A10,10 0 1,0 54,44 Z"/>
    <path android:strokeColor="#FF6B35" android:strokeWidth="5"
        android:strokeLineCap="round" android:pathData="M65,54 L76,54"/>
    <path android:strokeColor="#FF6B35" android:strokeWidth="5"
        android:strokeLineCap="round" android:pathData="M62,62 L70,70"/>
    <path android:strokeColor="#FF6B35" android:strokeWidth="5"
        android:strokeLineCap="round" android:pathData="M54,65 L54,76"/>
    <path android:strokeColor="#FF6B35" android:strokeWidth="5"
        android:strokeLineCap="round" android:pathData="M46,62 L38,70"/>
    <path android:strokeColor="#FF6B35" android:strokeWidth="5"
        android:strokeLineCap="round" android:pathData="M43,54 L32,54"/>
    <path android:strokeColor="#FF6B35" android:strokeWidth="5"
        android:strokeLineCap="round" android:pathData="M46,46 L38,38"/>
    <path android:strokeColor="#FF6B35" android:strokeWidth="5"
        android:strokeLineCap="round" android:pathData="M54,43 L54,32"/>
    <path android:strokeColor="#FF6B35" android:strokeWidth="5"
        android:strokeLineCap="round" android:pathData="M62,46 L70,38"/>
    <path android:strokeColor="#E53935" android:strokeWidth="10"
        android:strokeLineCap="round" android:pathData="M30,30 L78,78"/>
</vector>
""",

    "app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml": r"""<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background"/>
    <foreground android:drawable="@drawable/ic_launcher_foreground"/>
</adaptive-icon>
""",

    ".github/workflows/build.yml": r"""name: Build APK
on:
  push:
    branches: [ main, master ]
  workflow_dispatch:
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          distribution: 'temurin'
          java-version: '17'
      - uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.9'
      - name: Build Debug APK
        run: gradle assembleDebug --no-daemon
      - uses: actions/upload-artifact@v4
        with:
          name: claude-kill-debug-apk
          path: app/build/outputs/apk/debug/*.apk
""",
}

for path_str, content in files.items():
    p = Path(path_str)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")

print()
print("OK Proyecto Claude Kill creado correctamente.")
print()
print("Estructura creada:")
for p in sorted(Path(".").rglob("*")):
    if p.is_file() and p.name != "Claude.html" and p.suffix != ".py":
        print("   " + str(p))
print()
print("Ahora sube a GitHub:")
print("   1. Crea un repo vacio en https://github.com/new")
print("   2. git init && git add . && git commit -m \"Initial commit\"")
print("   3. git branch -M main")
print("      git remote add origin https://github.com/TU_USUARIO/TU_REPO.git")
print("   4. git push -u origin main")
print("   5. Actions -> espera ~3 min -> descarga claude-kill-debug-apk")
print()
