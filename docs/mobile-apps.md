# Mobile apps

The Flutter app (`app/`) covers Android and iOS: onboarding, the live map,
places, safety, history, and foreground + background location reporting.

A release APK does not need a dart-define. If the URL is unset, the app
shows a server-config screen and stores the origin you type — one generic APK
works for every deployment.

To run the app from source (simulator, emulator, or physical device), see
[building.md](building.md#running-the-app-from-source).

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