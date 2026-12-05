#!/usr/bin/env bash
# Apply custom launcher icon, app name, status-bar icon, alarm sound and
# notification permissions to the generated (gitignored) android/ project.
# Run AFTER `npx cap add android` / `cap sync`. Sources live in tools/launcher/ and tools/alarm/.
set -euo pipefail
cd "$(dirname "$0")/.."
RES=android/app/src/main/res
SHORT=$(git rev-parse --short HEAD 2>/dev/null || echo dev)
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
sed -i 's|<string name="app_name">[^<]*</string>|<string name="app_name">Le memo</string>|' "$RES/values/strings.xml"
# the launcher icon text uses the ACTIVITY label -> title_activity_main; keep it in sync
sed -i 's|<string name="title_activity_main">[^<]*</string>|<string name="title_activity_main">Le memo</string>|' "$RES/values/strings.xml"
# Status-bar icon + alarm sound for local notifications.
cp tools/launcher/ic_stat_memo.xml "$RES/drawable/ic_stat_memo.xml"
cp tools/alarm/memo_alarm.wav "$RES/raw/memo_alarm.wav"
# Notification + exact-alarm permissions (Android 13+ / 12+).
python3 - <<'PY'
import io, subprocess

# 1. manifest permissions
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

# 2. build id string (git short sha) so MainActivity can detect app updates
build_id = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"]).decode().strip()
sp = "android/app/src/main/res/values/strings.xml"
s = io.open(sp, encoding="utf-8").read()
if '<string name="build_id">' in s:
    import re
    s = re.sub(r'<string name="build_id">[^<]*</string>', '<string name="build_id">%s</string>' % build_id, s)
else:
    s = s.replace("</resources>", '    <string name="build_id">%s</string>\n</resources>' % build_id)
io.open(sp, "w", encoding="utf-8").write(s)

# 3. MainActivity: clear the WebView cache when the build id changes, so an
#    in-place APK update can never serve a stale cached index.html again.
mp = "android/app/src/main/java/com/elpollodiablo/memoapp/MainActivity.java"
s = io.open(mp, encoding="utf-8").read()
if "clearWebViewCacheOnBuildChange" not in s:
    s = s.replace("import com.getcapacitor.BridgeActivity;",
                  "import com.getcapacitor.BridgeActivity;\nimport android.content.SharedPreferences;\nimport android.webkit.WebView;")
    s = s.replace("        EdgeToEdge.enable(this);\n    }",
                  "        EdgeToEdge.enable(this);\n        clearWebViewCacheOnBuildChange();\n    }\n\n"
                  "    private void clearWebViewCacheOnBuildChange() {\n"
                  "        SharedPreferences prefs = getSharedPreferences(\"memoapp\", MODE_PRIVATE);\n"
                  "        String buildId = getString(R.string.build_id);\n"
                  "        if (!buildId.equals(prefs.getString(\"build_id\", \"\"))) {\n"
                  "            WebView wv = getBridge() != null ? getBridge().getWebView() : null;\n"
                  "            if (wv != null) wv.clearCache(true);\n"
                  "            prefs.edit().putString(\"build_id\", buildId).apply();\n"
                  "        }\n    }")
    io.open(mp, "w", encoding="utf-8").write(s)
PY
echo "launcher icon + app_name + notification assets + cache-bust applied (build $SHORT)"
