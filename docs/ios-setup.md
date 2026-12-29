# iOS app setup

How to build and run the OpenHaven iOS app from source. There is no App
Store build — see the store Q&A in
[mobile-apps.md](mobile-apps.md#official-store-apps-why-are-there-none) —
so an iOS device install goes through Xcode, not a store listing. The
generic Android APK story is unchanged: the app shows a runtime
server-URL screen when no build-time URL is set
([mobile-apps.md](mobile-apps.md)).

## Prerequisites

- **macOS with Xcode** (Mac App Store). CI builds on macOS 15 with Flutter
  **3.47.0 stable** — the version this repo pins in
  [`.github/workflows/ios.yml`](../.github/workflows/ios.yml). Match it:
  `flutter channel stable && flutter upgrade` until `flutter --version`
  reports 3.47.0.
- **Xcode command line tools:** `xcode-select --install`.
- **CocoaPods:** `brew install cocoapods` (or `sudo gem install cocoapods`).
- **An Apple Account.** A free account is enough for the simulator and for
  device testing; see [Device signing](#device-signing) for what a paid
  membership adds.

The app targets **iOS 15.0+** (`platform :ios, '15.0'` in
[`app/ios/Podfile`](../app/ios/Podfile), kept in sync with
`IPHONEOS_DEPLOYMENT_TARGET` in the Xcode project).

## Install dependencies

```bash
cd app
flutter pub get          # required before pod install
cd ios && pod install
```

The Podfile reads `ios/Flutter/Generated.xcconfig` and raises if it is
missing, so `flutter pub get` must run first. The iOS scaffolding ships with
the repo; run `flutter create .` only if platform folders are missing (see
[building.md](building.md#running-the-app-from-source)).

The vendored `background_locator_2` (in `app/packages/`, wired in through
`dependency_overrides` in [`pubspec.yaml`](../app/pubspec.yaml)) ships its
own iOS pod, so background location needs no extra step.

## Run on the simulator

The simulator build needs no codesign and no Apple account — that is
exactly what CI does:

```bash
cd app
flutter run                          # attaches to a booted simulator
# or, mirroring CI:
flutter build ios --simulator --no-codesign --debug
```

Point the app at a server running on your Mac with
`--dart-define=OPENHAVEN_API_URL=http://localhost` (the simulator reaches
the host's loopback), or leave it unset and use the runtime server screen.
See [building.md](building.md#running-the-app-from-source).

The simulator has no real GPS. For map testing, set a simulated location in
Xcode (menu bar → **Features → Location**); background tracking is only
meaningful on a physical device.

## Run on a physical device

There is no App Store build, so device installs go through Xcode with
automatic signing:

1. Connect the iPhone, unlock it, and **Trust** the Mac. On iOS 16+, enable
   **Settings → Privacy & Security → Developer Mode** if prompted.
2. Open `app/ios/Runner.xcworkspace` in Xcode.
3. Runner target → **Signing & Capabilities** → select your team. Sign in
   first under Xcode → Settings → Accounts if needed. A free **Personal
   Team** works for device testing — no paid membership required.
4. Run from `app/` with `flutter run`, or Product → Run in Xcode.
5. On the phone, trust the developer profile: **Settings → General → VPN &
   Device Management**.

### Device signing

A free Personal Team is enough to install and test on a device
([Apple: Developer account
overview](https://developer.apple.com/help/account/basics/about-your-developer-account)):

- Up to **10 App IDs**, **3 devices**, and **3 apps per device**.
- Provisioning profiles expire after **7 days** — rebuild and reinstall
  (`flutter run`) after expiry.

The bundle identifier is `app.openhaven`. If Xcode reports an App ID
conflict on the free team, change the bundle identifier under Signing &
Capabilities for local builds.

### When you need the paid Apple Developer Program ($99/year)

Device installs do **not** need it. The paid
[Apple Developer Program](https://developer.apple.com/programs/enroll/) is
required for:

- **APNs push.** The Push Notifications capability is not available to free
  Personal Teams ([Apple: supported
  capabilities](https://developer.apple.com/support/app-capabilities)).
  Server-side settings are `APNS_KEY_FILE` (the `.p8` key), `APNS_KEY_ID`,
  `APNS_TEAM_ID`, `APNS_TOPIC`, and `APNS_PRODUCTION` — see
  [configuration.md](configuration.md#backend). An empty `APNS_KEY_FILE`
  disables APNs. The `aps-environment` entitlement is already declared in
  [`Runner.entitlements`](../app/ios/Runner/Runner.entitlements) for
  development signing. Without APNs the app still runs; alerts simply do not
  arrive while it is closed ([mobile-apps.md](mobile-apps.md#push)).
- **App Store or TestFlight distribution** — not currently planned; see
  [mobile-apps.md](mobile-apps.md#official-store-apps-why-are-there-none).

## Background location ("Always")

The iOS build declares the `location` and `remote-notification` background
modes in [`Info.plist`](../app/ios/Runner/Info.plist). Background tracking
needs **Always** authorization, not "While Using": Settings → Privacy &
Security → Location Services → OpenHaven → **Always**. See
[mobile-apps.md](mobile-apps.md#background-location).

## Tests

```bash
cd app
flutter test          # Dart/widget tests
```

The native `RunnerTests` target runs in CI with signing disabled; mirror it
locally with:

```bash
cd app
xcodebuild test -workspace ios/Runner.xcworkspace -scheme Runner \
  -destination 'platform=iOS Simulator,name=<an available iPhone simulator>' \
  CODE_SIGNING_ALLOWED=NO
```

## Troubleshooting

- **`pod install` fails or plugin registration errors** — run `flutter pub
  get` first, then `cd ios && pod install`. For stale pods, delete
  `ios/Pods` and `ios/Podfile.lock`, then re-run `flutter pub get` and
  `pod install`.
- **"Signing for 'Runner' requires a development team"** — sign in with an
  Apple Account in Xcode and select your Personal Team under Signing &
  Capabilities.
- **The app expires after 7 days on a device** — free Personal Team
  provisioning; rebuild and reinstall (`flutter run`).
- **Push notifications never arrive** — APNs needs a paid membership and the
  `APNS_*` server settings; see
  [configuration.md](configuration.md#backend).
- **iOS build breaks in CI** — the iOS Parity workflow
  ([`.github/workflows/ios.yml`](../.github/workflows/ios.yml)) builds and
  launches the app on a simulator whenever `app/**` changes; a red run
  means the iOS shell broke.