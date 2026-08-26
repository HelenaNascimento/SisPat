[app]
title = SisPat
package.name = sispat
package.domain = br.com.sispat
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt,md,sqlite,db
source.include_patterns = sispat/*,data/*,main.py
version = 1.0.0
requirements = python3,kivy,kivymd,sqlite3,pillow
orientation = portrait
fullscreen = 1
android.permissions = INTERNET,CAMERA,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.api = 33
android.minapi = 24
android.archs = arm64-v8a,armeabi-v7a
android.allow_backup = True
# TC21 (Honeywell) costuma usar scanner em modo keyboard wedge —
# nenhum SDK nativo é obrigatório para leitura básica de QR/barcode.

[buildozer]
log_level = 2
warn_on_root = 1
