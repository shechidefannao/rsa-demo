[app]

# (str) Title of your application
title = RSA Demo

# (str) Package name
package.name = rsademo

# (str) Package domain (needed for android/ios packaging uniqueness)
package.domain = org.demo

# (str) Source code where the main.py live
source.dir = .

# (str) Source code extensions to filter out in the build process
source.include_exts = py,png,jpg,kv,atlas

# (str) Version of the application
version = 1.0

# (list) Application requirements
requirements = python3,kivy

# (str) Presplash of the application
presplash.filename = %(source.dir)s/presplash.png

# (str) Icon of the application
icon.filename = %(source.dir)s/icon.png

# (str) Supported orientation (landscape, portrait or all)
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug with verbosity)
log_level = 2

# (int) Display warning (--warning mode) in log, 0 default, 1 display
warn_on_root = 1

[android]

# (int) Android API to use
android.api = 33

# (int) Minimum Android API version
android.minapi = 21

# (int) Android NDK version to use
android.ndk = 25b

# (bool) Use --private data storage (True) or --dir public storage (False)
android.private_storage = True

# (str) Android NDK directory
android.ndk_path = 

# (str) Android SDK directory
android.sdk_path = 

# (str) ANT directory
android.ant_path = 

# (bool) If True, then skip trying to update the Android SDK
android.skip_update = False

# (bool) If True, then automatically accept SDK license
android.accept_sdk_license = True

# (str) The Android arch to build for
android.arch = arm64-v8a

# (bool) enables Android auto backup feature (Android API >=23)
android.allow_backup = True