[app]

# (str) Title of your application
title = Avito HDD Finder

# (str) Package name
package.name = avitohdd

# (str) Package domain (needed for android/ios packaging)
package.domain = com

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (leave empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json,html

# (list) List of directory to exclude (leave empty to not exclude anything)
source.exclude_dirs = tests, bin, venv, .buildozer, __pycache__, .git

# (str) Application versioning (method 1)
version = 0.1

# (list) Application requirements
requirements = python3,kivy,beautifulsoup4,requests,openpyxl,pysocks

# (list) Supported orientations
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Permissions
android.permissions = INTERNET

# (int) Target Android API
android.api = 34

# (int) Minimum API
android.minapi = 24

# (int) Android SDK version
android.sdk = 34

# (str) Android NDK version
android.ndk = 25b

# (int) Android NDK API
android.ndk_api = 24

# (list) The Android archs to build for
android.archs = arm64-v8a, armeabi-v7a

# (bool) enables Android auto backup
android.allow_backup = True

# (str) Bootstrap to use for android builds
p4a.bootstrap = sdl2

[buildozer]

# (int) Log level
log_level = 2

# (int) Display warning if buildozer is run as root
warn_on_root = 1

# Auto-accept SDK licenses (for CI/automation)
android.accept_sdk_license = True
