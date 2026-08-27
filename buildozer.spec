[app]
title = SisPat
package.name = sispat
package.domain = br.com.sispat
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt,md,sqlite,db
source.include_patterns = sispat/**,data/**,main.py,ini.sqlite
source.exclude_dirs = tests,bin,.github,.venv
source.exclude_patterns = .buildozer*/**,**/__pycache__/**,*.apk
version = 1.0.2
requirements = hostpython3==3.11.10,python3==3.11.10,kivy==2.3.1,kivymd==1.2.0,pillow,qrcode,android
orientation = portrait
fullscreen = 1
android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE,READ_MEDIA_IMAGES
android.api = 31
android.minapi = 24
android.ndk = 25b
android.accept_sdk_license = True
# Honeywell TC21 = ARM64
android.archs = arm64-v8a
android.allow_backup = True
# Arquivo com atributos extras da tag <application> (storage legado)
android.extra_manifest_application_arguments = android_manifest_app_args.txt
android.logcat_filters = *:S python:D
# Persistencia do SDK/NDK no host (Docker)
android.skip_update = False

[buildozer]
log_level = 2
warn_on_root = 0
