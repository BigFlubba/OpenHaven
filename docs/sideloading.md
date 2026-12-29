# Sideloading the Android APK

OpenHaven has no Google Play app — none published, none currently planned
(see the store Q&A in [mobile-apps.md](mobile-apps.md#official-store-apps-why-are-there-none)).
Sideloading the release APK **is** the official Android channel, alongside
the openhaven.me website. This page covers where to get the APK and
Google's current verification steps for installing it.

## Where to get the APK

| Channel | Tag | Asset |
|---|---|---|
| Public release | `v<version>` (e.g. `v1.2.0`) | `openhaven-v<version>.apk` (e.g. `openhaven-v1.2.0.apk`) |
| Tester / pre-release | `apk-<short-commit-sha>` | `openhaven-<short-commit-sha>.apk` |

- Public `v*` releases are cut by release-please, which attaches the
  `openhaven-v<version>.apk` asset and skips the tester build entirely.
- The admin panel's APK download button matches any `.apk` asset on the
  latest `v*` release, so it serves the same file regardless of the asset
  name.
- One generic APK works for every deployment — no dart-define is needed
  ([mobile-apps.md](mobile-apps.md)).
- The APK is signed with the repo's upload keystore (v2 signing), so each
  new release installs **in place** over the previous one — no uninstall
  step. Losing the keystore would force an uninstall first; see
  [building.md](building.md#signing).

## Install steps

1. Download `openhaven-v<version>.apk` from the
   [latest release](https://github.com/BigFlubba/OpenHaven/releases/latest)
   (or openhaven.me) on the phone.
2. When Android blocks the install, the prompt offers **Settings** for that
   source. Turn on **Allow from this source** for the browser or file
   manager you downloaded with. To pre-enable it: **Settings → Apps →
   Special app access → Install unknown apps** → choose your browser or
   file manager → **Allow from this source**. (Names vary by OEM — on
   Samsung: Settings → Security and privacy → Install unknown apps.)
3. Google Play Protect scans the app at install time. Keep it on:
   **Play Store → profile → Play Protect → Settings → Scan apps with Play
   Protect**. With **Improve harmful app detection** on, Play Protect can
   send unknown apps to Google for analysis and offer a code-level scan for
   an app it does not recognize.
4. Tap **Install**, then enter your server URL on first launch.

## Google's third-party app verification (December 2026)

### Android developer verification

Google now verifies developer identities so apps can be checked at install
time by the on-device Android Developer Verifier service
(`com.google.android.verifier`). Developers verify with government ID; a
full-distribution account costs $25, and limited-distribution accounts (up
to 50 devices) are free without ID
([developer verification FAQ](https://developer.android.com/developer-verification/guides/faq)).

Where and when it is enforced:

- Since **September 30, 2026**, certified Android devices (Android 8+, API
  26+) enforce it for apps installed from **participating stores** — Google
  Play, Samsung Galaxy Store, Xiaomi GetApps, OPPO App Market, HONOR App
  Market, Transsion Palm Store, vivo V-Appstore — in **Brazil, Indonesia,
  Singapore, and Thailand**.
- **Direct sideloading is not enforced yet.** Installing an APK from a
  browser or file manager is unaffected until the global rollout, planned
  for **2027**, which expands verification to all apps on certified
  devices.
- OpenHaven's APK is currently **unregistered** with a verified developer —
  expected for an app distributed outside Play. When enforcement reaches
  your region, install it through the one-time **advanced flow**:
  1. Enable Developer Mode (Settings → About phone → tap **Build number**
     repeatedly), then open **Settings → System → Developer options** and
     turn on **Allow apps from unverified developers**.
  2. Follow the prompts: a **24-hour security delay**, then confirm with
     biometrics or the device PIN and choose **7 days** or **indefinite**.
  3. Install the APK and tap **Install anyway** at the warning.
- **ADB installs bypass verification** entirely, with no waiting period:
  `adb install openhaven-v1.2.0.apk`.
- Unregistered apps can only be installed or updated while the advanced
  flow is enabled (or via ADB) — if you turn it off, updates fail. Once
  enabled, Developer options do not need to stay on.

### Sources

- [Android developer verification overview and timeline](https://developer.android.com/developer-verification)
- [Learn about Android developer verification](https://support.google.com/android/answer/17065026)
- [Allow app installs from unverified developers (advanced flow)](https://support.google.com/android/answer/17588095)
- [Developer verification FAQ](https://developer.android.com/developer-verification/guides/faq)
- [Google Play Protect](https://support.google.com/android/answer/2812853)
- [Install apps from other sources (Pixel)](https://support.google.com/pixelphone/answer/7391672)

## Updating

Download the new `openhaven-v<version>.apk` from the latest release and
install it over the existing app. The upload-keystore signature lets it
update in place; your server URL and family data live on the server, not in
the APK.

## Troubleshooting

- **Install blocked as from an unverified developer** — enable the advanced
  flow above, or install via ADB.
- **Play Protect warning or scan prompt** — the app is new and not widely
  installed; you can send it to Google for a code-level evaluation or
  continue with the install.
- **Updates fail after disabling the advanced flow** — re-enable it or use
  ADB; unregistered apps cannot update while it is off.
- **Installing from a computer** — `adb install openhaven-v<version>.apk`
  needs no verification and no waiting period.