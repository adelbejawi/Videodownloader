
[app]
title = Video Downloader
package.name = videodownloader
package.domain = org.example
source.dir = .
source.include_exts = py
version = 0.1
requirements = python3,kivy==2.2.1,openssl,certifi,six,yt-dlp,arabic-reshaper,python-bidi==0.4.2
p4a.branch = v2024.01.21
android.ndk = 25b
android.api = 33
android.minapi = 21
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
