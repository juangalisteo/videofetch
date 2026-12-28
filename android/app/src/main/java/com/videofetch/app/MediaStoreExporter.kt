package com.videofetch.app

import android.content.ContentValues
import android.content.Context
import android.media.MediaScannerConnection
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import android.webkit.MimeTypeMap
import java.io.File
import java.io.IOException

object MediaStoreExporter {
    fun export(context: Context, source: File, audio: Boolean): String {
        val relativeFolder = if (audio) "Music/VideoFetch" else "Movies/VideoFetch"
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            exportScoped(context, source, audio, relativeFolder)
        } else {
            exportLegacy(context, source, audio, relativeFolder)
        }
    }

    fun exportSubtitle(context: Context, source: File): String {
        val relativeFolder = "Download/VideoFetch"
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            exportWithCollection(
                context, source, relativeFolder,
                MediaStore.Downloads.EXTERNAL_CONTENT_URI, "application/x-subrip",
            )
        } else {
            val folder = File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS), "VideoFetch").apply { mkdirs() }
            val target = uniqueFile(folder, safeDisplayName(source.name))
            source.copyTo(target, overwrite = false)
            MediaScannerConnection.scanFile(context, arrayOf(target.absolutePath), arrayOf("application/x-subrip"), null)
            target.absolutePath
        }
    }

    private fun mimeType(file: File): String {
        val extension = file.extension.lowercase()
        if (extension == "srt") return "application/x-subrip"
        return MimeTypeMap.getSingleton().getMimeTypeFromExtension(extension)
            ?: if (extension == "mp3") "audio/mpeg" else "video/mp4"
    }

    private fun exportScoped(context: Context, source: File, audio: Boolean, relativeFolder: String): String {
        val collection = if (audio) {
            MediaStore.Audio.Media.EXTERNAL_CONTENT_URI
        } else {
            MediaStore.Video.Media.EXTERNAL_CONTENT_URI
        }
        return exportWithCollection(context, source, relativeFolder, collection, mimeType(source))
    }

    private fun exportWithCollection(
        context: Context,
        source: File,
        relativeFolder: String,
        collection: Uri,
        mime: String,
    ): String {
        val resolver = context.contentResolver
        val relativePath = "$relativeFolder/"
        val displayName = uniqueMediaStoreName(resolver, collection, relativePath, safeDisplayName(source.name))
        val values = ContentValues().apply {
            put(MediaStore.MediaColumns.DISPLAY_NAME, displayName)
            put(MediaStore.MediaColumns.MIME_TYPE, mime)
            put(MediaStore.MediaColumns.RELATIVE_PATH, relativeFolder)
            put(MediaStore.MediaColumns.IS_PENDING, 1)
        }
        val uri = resolver.insert(collection, values)
            ?: throw IOException("MediaStore rejected ${source.name}")
        try {
            resolver.openOutputStream(uri)?.use { output ->
                source.inputStream().use { input -> input.copyTo(output) }
            } ?: throw IOException("Cannot open output for ${source.name}")
            values.clear()
            values.put(MediaStore.MediaColumns.IS_PENDING, 0)
            resolver.update(uri, values, null, null)
            return "$relativeFolder/$displayName"
        } catch (e: Exception) {
            resolver.delete(uri, null, null)
            throw e
        }
    }

    private fun uniqueMediaStoreName(
        resolver: android.content.ContentResolver,
        collection: Uri,
        relativePath: String,
        baseName: String,
    ): String {
        var candidate = baseName
        var number = 2
        val stem = baseName.substringBeforeLast('.', baseName)
        val extension = baseName.substringAfterLast('.', "")
        while (existsInMediaStore(resolver, collection, relativePath, candidate)) {
            candidate = if (extension.isEmpty()) "${stem}_%02d".format(number) else "${stem}_%02d.%s".format(number, extension)
            number++
        }
        return candidate
    }

    private fun existsInMediaStore(
        resolver: android.content.ContentResolver,
        collection: Uri,
        relativePath: String,
        displayName: String,
    ): Boolean {
        val selection = "${MediaStore.MediaColumns.DISPLAY_NAME} = ? AND " +
            "(${MediaStore.MediaColumns.RELATIVE_PATH} = ? OR ${MediaStore.MediaColumns.RELATIVE_PATH} = ?)"
        val relativeWithSlash = if (relativePath.endsWith("/")) relativePath else "$relativePath/"
        resolver.query(collection, arrayOf(MediaStore.MediaColumns._ID), selection,
            arrayOf(displayName, relativePath, relativeWithSlash), null)?.use { cursor ->
            return cursor.moveToFirst()
        }
        return false
    }

    private fun exportLegacy(context: Context, source: File, audio: Boolean, relativeFolder: String): String {
        val base = Environment.getExternalStoragePublicDirectory(
            if (audio) Environment.DIRECTORY_MUSIC else Environment.DIRECTORY_MOVIES
        )
        val folder = File(base, "VideoFetch").apply { mkdirs() }
        val target = uniqueFile(folder, safeDisplayName(source.name))
        source.copyTo(target, overwrite = false)
        MediaScannerConnection.scanFile(context, arrayOf(target.absolutePath), arrayOf(mimeType(source)), null)
        return target.absolutePath
    }

    private fun safeDisplayName(name: String): String {
        val cleaned = name
            .replace('/', '_')
            .replace('\\', '_')
            .replace('\u0000', '_')
            .trim()
            .trimEnd('.', ' ')
        return if (cleaned.isEmpty() || cleaned == "." || cleaned == "..") "video" else cleaned
    }

    private fun uniqueFile(folder: File, baseName: String): File {
        var target = File(folder, baseName)
        val stem = baseName.substringBeforeLast('.', baseName)
        val extension = baseName.substringAfterLast('.', "")
        var number = 2
        while (target.exists()) {
            val name = if (extension.isEmpty()) "${stem}_%02d".format(number) else "${stem}_%02d.%s".format(number, extension)
            target = File(folder, name)
            number++
        }
        return target
    }
}
