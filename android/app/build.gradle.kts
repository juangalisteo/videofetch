import java.net.URI
import java.security.MessageDigest

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}

// The yt-dlp included in the app, newer than the one of the youtubedl-android library.
// To update it, change both lines: the SHA-256 of the "yt-dlp" file is in SHA2-256SUMS, in
// https://github.com/yt-dlp/yt-dlp/releases
val ytDlpVersion = "2026.12.12"
val ytDlpSha256 = "64dc23fcd1838b1c085d20b4e60c63add7d8847f93348f58f28dc91ddf9a07cf"

val releaseKeystorePath = System.getenv("ANDROID_KEYSTORE_PATH")

android {
    namespace = "com.videofetch.app"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.videofetch.app"
        minSdk = 24
        targetSdk = 36
        versionCode = 7
        versionName = "2.1.4"
        buildConfigField("String", "YTDLP_VERSION", "\"$ytDlpVersion\"")
    }

    // One APK per architecture, so each phone only downloads its own yt-dlp and FFmpeg.
    // The universal APK has both and is meant for debug builds.
    splits {
        abi {
            isEnable = true
            reset()
            include("arm64-v8a", "x86_64")
            isUniversalApk = true
        }
    }

    signingConfigs {
        if (!releaseKeystorePath.isNullOrBlank()) {
            create("release") {
                storeFile = file(releaseKeystorePath)
                storePassword = System.getenv("ANDROID_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("ANDROID_KEY_ALIAS")
                keyPassword = System.getenv("ANDROID_KEY_PASSWORD")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            isDebuggable = false
            signingConfigs.findByName("release")?.let { signingConfig = it }
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }

    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
        }
        jniLibs {
            useLegacyPackaging = true
            // The libraries also bring these two, which the app does not support.
            excludes += listOf("lib/armeabi-v7a/**", "lib/x86/**")
        }
    }
}

/** Downloads the official yt-dlp and checks it. As an app resource, it replaces the library's. */
abstract class DownloadYtDlp : DefaultTask() {
    @get:Input abstract val version: Property<String>
    @get:Input abstract val sha256: Property<String>
    @get:OutputDirectory abstract val resources: DirectoryProperty

    @TaskAction
    fun download() {
        val url = "https://github.com/yt-dlp/yt-dlp/releases/download/${version.get()}/yt-dlp"
        val connection = URI(url).toURL().openConnection().apply {
            connectTimeout = 30_000
            readTimeout = 60_000
        }
        val bytes = connection.getInputStream().use { it.readBytes() }
        val actual = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
        if (actual != sha256.get()) {
            throw GradleException("yt-dlp ${version.get()} has SHA-256 $actual, expected ${sha256.get()}")
        }
        resources.get().file("raw/ytdlp").asFile.apply { parentFile.mkdirs() }.writeBytes(bytes)
    }
}

val downloadYtDlp = tasks.register<DownloadYtDlp>("downloadYtDlp") {
    version.set(ytDlpVersion)
    sha256.set(ytDlpSha256)
}

androidComponents.onVariants { variant ->
    variant.sources.res?.addGeneratedSourceDirectory(downloadYtDlp, DownloadYtDlp::resources)
}

composeCompiler {
    // Only useful with Compose group-key stack traces, which this app does not enable.
    includeComposeMappingFile.set(false)
}

kotlin {
    compilerOptions {
        jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17)
    }
}

dependencies {
    implementation(platform("androidx.compose:compose-bom:2024.12.01"))
    implementation("androidx.activity:activity-compose:1.9.3")
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.8.7")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.compose.material3:material3")
    implementation("dev.chrisbanes.haze:haze:1.5.4")
    implementation("io.coil-kt:coil-compose:2.7.0")
    implementation("androidx.media3:media3-exoplayer:1.5.1")
    implementation("androidx.media3:media3-ui:1.5.1")
    implementation("androidx.media3:media3-exoplayer-hls:1.5.1")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.9.0")
    implementation("io.github.junkfood02.youtubedl-android:library:0.18.1")
    implementation("io.github.junkfood02.youtubedl-android:ffmpeg:0.18.1")

    debugImplementation("androidx.compose.ui:ui-tooling")
    testImplementation("junit:junit:4.13.2")
}
