# Memoapp

A retro pixel-styled memo app (Mistral Pixel UI) shipped as an Android APK.

## Features

- Add memo items to a list, flag each one complete/incomplete with the checkbox.
- The launcher icon badge shows the number of incomplete items (Android, via `@capawesome/capacitor-badge`).
- Per-item reminders: pick a date and time, get a local notification with a sound alert (`@capacitor/local-notifications`, custom `memo_alarm.wav`). Reminders are re-scheduled when the app resumes and past reminders are cleaned up.
- HUD stats: open / done / alarms.
- Data persists in `localStorage`; also runs as a plain web page (`index.html`).
- UI follows the `mistral-pixel-ui` skill: Mistral rainbow palette, Press Start 2P / VT323, CRT scanlines, pixel borders, Le chonck credit footer.

## Download

- Debug APK: [`Memoapp-debug.apk`](Memoapp-debug.apk) (debug-signed, for testing — not for Play Store distribution).

## Layout

- `index.html` — the web app (single source of truth).
- `chonck.svg` — Le chonck credit sprite.
- `capacitor.config.json` — Capacitor config (app id `com.elpollodiablo.memoapp`, LocalNotifications sound `memo_alarm`, badge plugin).
- `tools/sync-www.sh` — copies the web app into `www/` for Capacitor.
- `tools/apply-launcher.sh` — applies launcher icon, app name, status-bar icon, alarm sound and notification permissions to the generated `android/` project.
- `tools/make_icons.py` / `tools/make_alarm.py` — regenerate launcher PNGs and the alarm WAV.

## Build (bare Linux, no Android Studio)

```bash
npm install
bash tools/sync-www.sh
npx cap add android
bash tools/apply-launcher.sh
npx cap sync android
cd android && JAVA_HOME=/path/to/jdk21 ANDROID_HOME=/path/to/sdk ./gradlew assembleDebug
cp android/app/build/outputs/apk/debug/app-debug.apk Memoapp-debug.apk
```

Requires JDK 21, Android SDK (`platforms;android-36`, `build-tools;36.0.0`, `platform-tools`), Node 24+ for the Capacitor 9 CLI.
