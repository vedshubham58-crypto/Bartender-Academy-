#!/usr/bin/env bash
# Usage: crash_check.sh <dir> [apk names...]  (default: test.apk store-universal.apk)
# Opens each build on the running emulator and prints crashes from logcat.
set -u
PKG=com.vedshubham.bartenderacademy
DIR=$1; shift
BUILDS=("$@"); [ ${#BUILDS[@]} -eq 0 ] && BUILDS=(test.apk store-universal.apk)
for build in "${BUILDS[@]}"; do
  echo "================ $build ================"
  adb uninstall "$PKG" >/dev/null 2>&1
  adb install -r "$DIR/$build" || { echo "INSTALL FAILED"; continue; }
  adb logcat -c
  adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null
  sleep 40
  if adb shell pidof "$PKG" >/dev/null; then echo "RESULT: $build still running after 40 s"; else echo "RESULT: $build NOT running (crashed or closed)"; fi
  if [ "${PLAY_EVENTS:-0}" -gt 0 ]; then
    # play: random taps and swipes all over the screen (no back/home keys, no app switching),
    # in rounds, checking after each round that the game is still alive
    for round in $(seq 1 "${PLAY_ROUNDS:-6}"); do
      adb shell monkey -p "$PKG" --pct-touch 65 --pct-motion 30 --pct-pinchzoom 0 --pct-trackball 0 \
        --pct-nav 0 --pct-majornav 0 --pct-syskeys 0 --pct-appswitch 0 --pct-flip 0 --pct-anyevent 5 \
        --throttle 120 -s $round "$PLAY_EVENTS" >/dev/null 2>&1
      if adb shell pidof "$PKG" >/dev/null; then
        echo "PLAY round $round: still running"
      else
        echo "PLAY round $round: NOT running (crashed or closed)"
        break
      fi
    done
    adb shell dumpsys meminfo "$PKG" | grep -E "TOTAL|Native Heap|Graphics" | head -5
  fi
  echo "---- crash buffer ----"
  adb logcat -d -b crash | tail -n 120
  echo "---- errors (godot, runtime, native) ----"
  adb logcat -d '*:E' | grep -iE "godot|AndroidRuntime|DEBUG|FATAL|libc|bartender|neonads|Ads" | uniq | tail -n 150
  echo "---- what happened to the process ----"
  adb logcat -d | grep -E "$PKG|AndroidRuntime|lowmemorykiller|libprocessgroup" | grep -v "shader_gles3\|GL_MAX_FRAGMENT" | uniq | tail -n 60
  echo "---- ads log (AdMob SDK + consent) ----"
  adb logcat -d -s Ads:V UserMessagingPlatform:V NeonAds:V GoogleMobileAdsSdk:V | uniq | tail -n 120
  echo "---- godot log (all levels) ----"
  adb logcat -d -s godot:V | grep -v "shader_gles3\|Program linking\|GL_MAX_FRAGMENT\|godot   : $\|godot   : 1: $\|Method/function failed" | uniq | tail -n 80
done
