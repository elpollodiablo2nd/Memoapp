#!/usr/bin/env bash
# Apply custom launcher icon, app name, status-bar icon, alarm sound and
# notification permissions to the generated (gitignored) android/ project.
# Run AFTER `npx cap add android` / `cap sync`. Sources live in tools/launcher/ and tools/alarm/.
set -euo pipefail
cd "$(dirname "$0")/.."
RES=android/app/src/main/res
# GOTCHA: Capacitor's template ships its own robot vector in drawable-v24/, which SHADOWS
# drawable/ on API 24+ — write the custom vector to BOTH.
mkdir -p "$RES/drawable" "$RES/drawable-v24" "$RES/mipmap-anydpi-v26" "$RES/raw"
cp tools/launcher/ic_launcher_foreground.xml "$RES/drawable/ic_launcher_foreground.xml"
cp tools/launcher/ic_launcher_foreground.xml "$RES/drawable-v24/ic_launcher_foreground.xml"
cp tools/launcher/ic_launcher.xml "$RES/mipmap-anydpi-v26/ic_launcher.xml"
cp tools/launcher/ic_launcher_round.xml "$RES/mipmap-anydpi-v26/ic_launcher_round.xml"
# Legacy launchers (API < 26) use the PNG mipmaps — replace the default robot with your icon.
for d in mdpi hdpi xhdpi xxhdpi xxxhdpi; do
  mkdir -p "$RES/mipmap-$d"
  cp "tools/launcher/mipmap-$d/ic_launcher.png" "$RES/mipmap-$d/ic_launcher.png"
  cp "tools/launcher/mipmap-$d/ic_launcher_round.png" "$RES/mipmap-$d/ic_launcher_round.png"
done
# Background color: edit Capacitor's own file — adding values/colors.xml would be a duplicate resource.
sed -i 's|<color name="ic_launcher_background">[^<]*</color>|<color name="ic_launcher_background">#150C24</color>|' "$RES/values/ic_launcher_background.xml"
sed -i 's|<string name="app_name">[^<]*</string>|<string name="app_name">Memoapp</string>|' "$RES/values/strings.xml"
# Status-bar icon + alarm sound for local notifications.
cp tools/launcher/ic_stat_memo.xml "$RES/drawable/ic_stat_memo.xml"
cp tools/alarm/memo_alarm.wav "$RES/raw/memo_alarm.wav"
# Notification + exact-alarm permissions (Android 13+ / 12+).
python3 - <<'PY'
import io
p = "android/app/src/main/AndroidManifest.xml"
s = io.open(p, encoding="utf-8").read()
perms = [
    '<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />',
    '<uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" />',
    '<uses-permission android:name="android.permission.VIBRATE" />',
]
for perm in perms:
    if perm not in s:
        s = s.replace("<application", perm + "\n    <application", 1)
io.open(p, "w", encoding="utf-8").write(s)
PY
echo "launcher icon + app_name + notification assets applied"
