#!/usr/bin/env bash
# Build SisPat APK inside kivy/buildozer container.
# Sources come from /mnt/src (Windows bind mount); build runs on Linux volumes
# so Gradle does not break on NTFS mounts.
set -euo pipefail

export JAVA_HOME="${JAVA_HOME:-/usr/lib/jvm/java-17-openjdk-amd64}"
export PATH="$JAVA_HOME/bin:$PATH"
export ANDROIDAPI="${ANDROIDAPI:-31}"
export ANDROIDMINAPI="${ANDROIDMINAPI:-24}"
# Imagem kivy/buildozer espera HOME=/home/user (volume do SDK/NDK).
# Sem isso o buildozer grava em /root/.buildozer (efemero) e o Gradle falha no NTFS.
export HOME=/home/user
export USER=user
mkdir -p /home/user/.buildozer
if [ ! -e /root/.buildozer ]; then
  ln -sfn /home/user/.buildozer /root/.buildozer
fi
export ANDROIDSDK="${ANDROIDSDK:-/home/user/.buildozer/android/platform/android-sdk}"
export ANDROIDNDK="${ANDROIDNDK:-/home/user/.buildozer/android/platform/android-ndk-r25b}"
export PACKAGES_PATH="${PACKAGES_PATH:-/home/user/.buildozer/android/packages}"

echo "Java:"
java -version
echo "HOME=$HOME ANDROIDSDK=$ANDROIDSDK"

SRC=/mnt/src
WORK=/home/user/hostcwd
mkdir -p "$WORK" "$SRC/bin"

echo "Syncing sources from /mnt/src → $WORK (excluding build caches)..."
# Wipe previous project files but keep Linux .buildozer volume mount content.
find "$WORK" -mindepth 1 -maxdepth 1 ! -name '.buildozer' -exec rm -rf {} +

# tar excludes heavy Windows caches that break/slow the sync
tar -C "$SRC" \
  --exclude='.buildozer' \
  --exclude='.buildozer-home' \
  --exclude='bin' \
  --exclude='.git' \
  --exclude='.venv' \
  --exclude='__pycache__' \
  --exclude='*.pyc' \
  --exclude='build_apk_log.txt' \
  -cf - . | tar -C "$WORK" -xf -

mkdir -p "$WORK/bin"
cd "$WORK"
echo "buildozer.spec version:"
grep -E '^version' buildozer.spec || true

# Ensure Android platform/API + build-tools compativeis com AGP do p4a.
# p4a sempre escolhe a MAIOR build-tools instalada; 37.x quebra builds antigos.
SDK_ROOT="${ANDROIDSDK:-/home/user/.buildozer/android/platform/android-sdk}"
BT_PIN="${ANDROID_BUILD_TOOLS:-34.0.0}"
if [ -d "$SDK_ROOT" ]; then
  echo "Ensuring platforms;android-${ANDROIDAPI} and build-tools;${BT_PIN} ..."
  # Remove build-tools muito novas que o p4a selecionaria automaticamente
  if [ -d "$SDK_ROOT/build-tools" ]; then
    for bt in "$SDK_ROOT"/build-tools/*; do
      [ -d "$bt" ] || continue
      ver="$(basename "$bt")"
      case "$ver" in
        35.*|36.*|37.*|38.*)
          echo "Removing incompatible build-tools $ver"
          rm -rf "$bt"
          ;;
      esac
    done
  fi
  for SM in \
    "$SDK_ROOT/cmdline-tools/latest/bin/sdkmanager" \
    "$SDK_ROOT/cmdline-tools/bin/sdkmanager" \
    "$SDK_ROOT/tools/bin/sdkmanager"
  do
    if [ -x "$SM" ]; then
      yes | "$SM" --sdk_root="$SDK_ROOT" \
        "platforms;android-${ANDROIDAPI}" \
        "build-tools;${BT_PIN}" \
        "platform-tools" || true
      break
    fi
  done
  echo "Installed build-tools:"
  ls -1 "$SDK_ROOT/build-tools" 2>/dev/null || true
fi

# Dist vazio/corrompido no volume (falha tipica apos abort) — regenera
DIST_DIR="$WORK/.buildozer/android/platform/build-arm64-v8a/dists/sispat"
if [ -d "$DIST_DIR" ] && [ ! -f "$DIST_DIR/gradlew" ]; then
  echo "Removing corrupt empty dist: $DIST_DIR"
  rm -rf "$DIST_DIR"
fi

echo "Running: buildozer -v android debug"
set +e
buildozer -v android debug 2>&1 | tee /tmp/sispat_buildozer.log
RC=${PIPESTATUS[0]}
set -e

echo "Collecting APKs..."
mkdir -p "$SRC/bin"
find "$WORK" -type f -name '*.apk' -print -exec cp -f {} "$SRC/bin/" \; || true
cp -f /tmp/sispat_buildozer.log "$SRC/build_apk_log.txt" || true

if [ "$RC" -ne 0 ]; then
  echo "==== Build FAILED (exit $RC) — last errors ===="
  grep -E -i 'FAILURE:|What went wrong|error:|Execution failed|Could not|AAPT|Manifest|ERROR:' \
    /tmp/sispat_buildozer.log | tail -80 || true
  exit "$RC"
fi

echo "==== Build OK ===="
ls -la "$SRC/bin" || true
