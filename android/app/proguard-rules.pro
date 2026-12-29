# VideoFetch is open source: keep real names so error messages and crash reports stay readable.
-dontobfuscate
-keepattributes SourceFile,LineNumberTable

# commons-compress creates its ZIP extra field handlers by reflection. They are needed to
# unpack yt-dlp and FFmpeg on the first start.
-keepclassmembers class * implements org.apache.commons.compress.archivers.zip.ZipExtraField {
    public <init>();
}
