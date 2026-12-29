# Mobile apps

The Flutter app (`app/`) covers Android and iOS: onboarding, the live map,
places, safety, history, and foreground + background location reporting.

A release APK does not need a dart-define. If the URL is unset, the app
shows a server-config screen and stores the origin you type — one generic APK
works for every deployment.

To run the app from source (simulator, emulator, or physical device), see
[building.md](building.md#running-the-app-from-source). iOS-specific setup
(Xcode, device signing, APNs push): [ios-setup.md](ios-setup.md).

## Official store apps: why are there none?

**Q: Is OpenHaven published on Google Play or the Apple App Store?**

No. No official OpenHaven app has been published on Google Play or the
Apple App Store, and none is currently planned. Official releases come only
from this repository's [GitHub
Releases](https://github.com/BigFlubba/OpenHaven/releases) or the
[openhaven.me](https://openhaven.me) website. Android users sideload the
release APK ([sideloading.md](sideloading.md)); iOS users build the app from
source ([ios-setup.md](ios-setup.md)).

**Q: What would publishing on Google Play require?**

- A Play Console developer account: a **$25 one-time registration fee** and
  identity verification with a government-issued photo ID and proof of
  address ([Get started with Play
  Console](https://support.google.com/googleplay/android-developer/answer/6112435),
  [Verify your identity](https://support.google.com/googleplay/android-developer/answer/9198012)).
- Personal accounts created after November 13, 2023 must first run a closed
  test with **at least 12 testers opted in continuously for 14 days** before
  they can apply for production access
  ([App testing requirements](https://support.google.com/googleplay/android-developer/answer/14151465)).
- Google reviews the app and store listing before production access, and
  every later update goes through review as well.

Preparation work exists — the English listing and its declarations are saved
in Play Console — but no app release has been uploaded or published, and
publishing is not currently planned:
[google-play-release.md](google-play-release.md).

**Q: What would publishing on the App Store require?**

- An **Apple Developer Program** membership at **$99 per membership year**
  ([Become a member](https://developer.apple.com/programs/enroll/)).
- Individual enrollment: your legal name plus identity verification with a
  **government-issued photo ID** (driver's license or passport)
  ([Enrolling with the Apple Developer
  app](https://developer.apple.com/help/account/membership/enrolling-in-the-app/)).
  Organization enrollment additionally requires a legal entity with a
  **D-U-N-S number** and authority to bind the organization
  ([Program enrollment](https://developer.apple.com/help/account/membership/program-enrollment/)).
- Apple reviews every submission and update
  ([App Store Review Guidelines](https://developer.apple.com/app-store/review/)).

**Q: Why are no official store apps planned?**

The maintainer's reasoning, in first person:

> It comes down to price, size, and verification. Google Play costs $25 one
> time and the Apple Developer Program costs $99 every year — a recurring
> bill for an app that is free and self-hosted. This repo is large, so every
> store release adds listing upkeep, screenshots, and a review cycle on top
> of the code itself. Verification means handing government ID to both
> stores — and Google's Android developer verification now asks developers
> who distribute outside Play to verify too ($25 plus ID for a full
> distribution account; see [sideloading.md](sideloading.md)). Funds are
> limited. If the repo grows, I will look into releasing official mobile
> apps.

**Q: How do I install OpenHaven without a store?**

- **Android:** sideload the release APK —
  [sideloading.md](sideloading.md).
- **iOS:** build from source — [ios-setup.md](ios-setup.md).
- The admin panel's APK download serves the same asset from the latest
  `v*` release.

## Map tiles

The map is **OpenStreetMap** throughout. The phone uses
[flutter_map](https://docs.fleaflet.dev/); the admin panel uses
[Leaflet](https://leafletjs.com/). Neither Google Maps nor Google Places is
in the stack.

By default the street layer is the public OSM tile server. The optional
satellite layer defaults to Esri World Imagery (still not Google). Both
receive the map viewport on every pan/zoom.

Operators override that without rebuilding the APK by setting `TILE_URL` and
`SATELLITE_TILE_URL` in `.env`; the server returns both on `GET /config`.
Self-hosting your own tiles: [self-hosting.md](self-hosting.md#map-tiles).

## Background location

Tracking uses a vendored, patched
[`background_locator_2`](https://pub.dev/packages/background_locator_2)
(upstream is unmaintained; the copy in `app/packages/` drops jcenter and
builds on Gradle 8).

- **Android:** a foreground service keeps reporting when the app is
  backgrounded or killed, and after reboot. Settings → **Background updates**
  opens the battery-optimization exemption screen — needed on many OEMs.
- **iOS:** the `location` background mode keeps updates flowing while
  backgrounded. “Always” authorization is required.
- Credentials are mirrored to `shared_preferences` so the background isolate
  (which cannot reach secure storage) can authenticate. See
  [security.md](security.md).

## Push

- **Android:** install [ntfy](https://ntfy.sh/) (or another UnifiedPush
  distributor). The API advertises `NTFY_BASE_URL` on `GET /config` so the
  generic APK can register without a rebuild.
- **iOS:** APNs. Requires an Apple Developer account and an auth key — see
  [configuration.md](configuration.md). Payloads do not include coordinates.