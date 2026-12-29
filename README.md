<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/openhaven/openhaven-logo-horizontal-dark.svg">
    <img src="assets/brand/openhaven/openhaven-logo-horizontal.svg" alt="OpenHaven" width="720">
  </picture>
</p>

<p align="center">
  <strong>A self-hosted family GPS locator.</strong> You run the server.
  Your family's location never leaves it.<br>
  Life360-style live map, SOS, places, and history — not a calendar or shopping app.
</p>

[![Release](https://img.shields.io/github/v/release/BigFlubba/OpenHaven)](https://github.com/BigFlubba/OpenHaven/releases)
[![Build](https://img.shields.io/github/actions/workflow/status/BigFlubba/OpenHaven/test.yml?branch=main&label=build)](https://github.com/BigFlubba/OpenHaven/actions/workflows/test.yml)
[![Go](https://img.shields.io/badge/Go-1.25-00ADD8?logo=go&logoColor=white)](https://go.dev/)
[![Flutter](https://img.shields.io/badge/Flutter-3.x-02569B?logo=flutter&logoColor=white)](https://flutter.dev/)
[![OpenStreetMap](https://img.shields.io/badge/Maps-OpenStreetMap-7EBC6F?logo=openstreetmap&logoColor=white)](https://www.openstreetmap.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-PostGIS%20%2B%20TimescaleDB-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)

> [!IMPORTANT]
> 🚧 **Work in progress — rebrand and extension in flight**
>
> **OpenHaven** is a fork of [OpenFamily](https://github.com/wheresfrank/openfamily) (AGPL-3.0, by wheresfrank), being rebranded and extended. The transition will take time: the core (Go API + Flutter app + Docker stack) stays as-is for now; branding and artwork have been migrated, the site is still pending, and new capabilities are being built on top — starting with per-person visibility control ("who sees what") and permission templates.
>
> Until the transition completes, some internal identifiers and links may still reference OpenFamily or its [openfamily.app](https://openfamily.app) site. License and copyright notices are retained per AGPL-3.0.

OpenHaven is an open-source alternative to commercial family locators
(a self-hosted Life360 alternative). A Flutter app for Android and iOS talks
to a Go API you host with Docker — on a VPS, a Synology NAS, or a machine on
your LAN. There is no vendor cloud, no analytics SDK, and no Google Play
Services requirement on Android.

This repository is a **family GPS location tracker**.

![OpenHaven — keep your family close without giving up your privacy](assets/brand/openhaven/openhaven-social-card.png)

```mermaid
flowchart LR
    D["Family devices / web"] --> RP["Reverse Proxy (TLS)"]
    RP --> API["Go API (REST + WebSocket)"]
    API --> DB[("PostgreSQL + PostGIS + TimescaleDB")]
    API --> NTFY["ntfy - UnifiedPush"]
```

## Table of contents

- [Why self-host this](#why-self-host-this)
- [Features](#features)
- [Quick start](#quick-start)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgments](#acknowledgments)

## Why self-host this

Commercial family trackers send live coordinates to someone else's cloud and
monetize the result. OpenHaven is the opposite posture:

- **You own the data.** Locations, places, and history live in your Postgres.
- **Android push is self-hosted.** [UnifiedPush](https://unifiedpush.org/) via
  [ntfy](https://ntfy.sh/) — no Firebase, no Google account on the phone.
- **Maps are OpenStreetMap, not Google.** No Google Maps SDK, no Google
  Places. Point the app at your own tile server so pan/zoom does not even
  hit the public OSM or Esri endpoints — see
  [docs/self-hosting.md](docs/self-hosting.md#map-tiles).
- **iOS push is honest.** Apple requires APNs. Payloads carry no coordinates;
  the app fetches the real content from *your* server over TLS.

This is a family app, not a fleet tracker. It is built for a handful of people
who share a home, not for vehicles, tools, or public sharing.

## Features

- **Live map** — full-bleed OpenStreetMap updated over a WebSocket, member
  bubbles with avatars and status rings, zoom-aware clustering, and an
  optional satellite layer. No Google Maps, no Mapbox, no Google Places.
- **Places and geofences** — named places with per-place radius and
  arrive/leave alerts, server-side geofencing with debounce, role-gated
  editing, and drop-a-pin saving.
- **Safety** — SOS (tap or press-and-hold countdown with slide-to-cancel),
  Help, and Check in; emergency contacts; optional Twilio SMS; a public
  24-hour share page for alerts.
- **History** — per-member day view (map trail plus visit timeline), 90-day
  retention via TimescaleDB, and a kept last-known position for inactive
  members.
- **Families and accounts** — invite codes, admin/member/child roles, private
  avatars, a location-sharing toggle, and optional biometric unlock.
- **Push and background location** — ntfy/UnifiedPush on Android and APNs on
  iOS; a foreground service that survives reboot and OEM battery killers; one
  generic APK for every deployment.
- **Web admin panel** — a platform-admin view of every family, account
  management, invite codes, APK download, and in-panel server updates.

Full details: [docs/features.md](docs/features.md) and
[docs/admin-panel.md](docs/admin-panel.md).

## Quick start

No domain or certificate is required to get started: Caddy serves plain HTTP
on port **80** (`SITE_ADDRESS=:80` is the default), so the whole stack works
on an IP address from the first `docker compose up`.

**Prerequisites:** Docker and Docker Compose. Go 1.25+ is only needed to run
the API outside Docker; Flutter 3.x only to build the app yourself.

### 1. Start the stack

```bash
cp .env.example .env
# Set a strong POSTGRES_PASSWORD and JWT_SECRET
docker compose up -d --build
```

To skip the local build and run the prebuilt GHCR images instead, see
[docs/self-hosting.md](docs/self-hosting.md#install-from-prebuilt-images).

The stack is reachable on the server at `http://localhost` and from any other
machine on the network at `http://<server-ip>`:

```bash
curl http://localhost/healthz        # on the server itself
# {"status":"ok"}
```

### 2. Create an account

Run these on the server, or replace `http://localhost` with
`http://<server-ip>`:

```bash
curl -X POST http://localhost/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"alice@example.com","password":"supersecret1","name":"Alice"}'

curl -X POST http://localhost/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"alice@example.com","password":"supersecret1"}'
```

For a managed server (invite-only registration and the admin panel), set
`PLATFORM_ADMIN_EMAIL` and `PLATFORM_ADMIN_PASSWORD` in `.env` before the
first start. See [docs/admin-panel.md](docs/admin-panel.md).

### 3. Point the app at your server

Download the Android APK from the
[latest release](https://github.com/BigFlubba/OpenHaven/releases/latest) (or
the admin panel's **Builds** page), or run from source (see
[docs/mobile-apps.md](docs/mobile-apps.md)). On first launch, enter your
server URL in `http://<ip>` form — port 80 is the default, so no port suffix
is needed (for example `http://192.168.1.20`). If you exposed the API on a
different port, use `http://<ip>:<port>` instead.

> [!NOTE]
> **No official store apps.** OpenHaven has never been published on Google
> Play or the Apple App Store, and none is currently planned — official
> releases come only from this repo or the openhaven.me website. Why:
> [docs/mobile-apps.md](docs/mobile-apps.md#official-store-apps-why-are-there-none).

- **Sideload the APK.** Follow
  [docs/sideloading.md](docs/sideloading.md) for Google's current
  verification steps (unknown-apps permission, Play Protect, and developer
  verification).
- **Plain HTTP is fine on a trusted LAN.** On the public internet, put TLS in
  front first — see [docs/reverse-proxy.md](docs/reverse-proxy.md).
- **Push (ntfy):** phones can register for UnifiedPush only once
  `NTFY_BASE_URL` points at an address they can reach — see
  [docs/self-hosting.md](docs/self-hosting.md#android-push-ntfy).

Public internet deployments: follow [docs/self-hosting.md](docs/self-hosting.md)
before you invite anyone.

## Documentation

This README is the hub; every topic has a page in [`docs/`](docs/):

**Get running**

- [Self-hosting](docs/self-hosting.md) — production checklist, prebuilt GHCR
  images, Android push, map tiles, backups
- [Synology NAS](docs/synology.md) — Container Manager deployment
- [Portainer](docs/portainer.md) — deploy as a Portainer stack instead of Docker Compose
- [Remote access](docs/remote-access.md) — Tailscale, NetBird, Cloudflare Tunnel
- [Reverse proxy](docs/reverse-proxy.md) — Caddy (bundled), Traefik, nginx
- [Custom domains](docs/custom-domain.md) — DNS records and certificates

**Apps and families**

- [Family setup](docs/family-setup.md) — the member-facing checklist
- [Mobile apps](docs/mobile-apps.md) — server URL, map tiles, background
  location, push
- [iOS app setup](docs/ios-setup.md) — Xcode, simulator, device signing,
  APNs push
- [Sideloading](docs/sideloading.md) — install the APK with Google's
  verification steps
- [Building](docs/building.md) — repository layout, API without Docker, APK
  signing
- [Google Play release](docs/google-play-release.md)

**Reference**

- [Features](docs/features.md) — the full feature list
- [Web admin panel](docs/admin-panel.md) — platform admin, invite codes, APK
  builds, updating the server
- [Configuration](docs/configuration.md) — every environment variable and
  dart-define
- [API reference](docs/api.md) — REST and WebSocket endpoints
- [Security](docs/security.md) — what OpenHaven protects, and what it does not
- [Comparison](docs/compare.md) — OpenHaven vs Life360-class apps, OwnTracks,
  Traccar, Dawarich
- [Roadmap](docs/roadmap.md) — shipped and planned

**Reference material**

- [Bar inventory](docs/bar-inventory.md) — design reference for the admin panel
- [CA trust incident](docs/ca-trust-incident.md) — postmortem

Project documents: [CONTRIBUTING.md](CONTRIBUTING.md) ·
[SECURITY.md](SECURITY.md) · [PRIVACY.md](PRIVACY.md) ·
[CHANGELOG.md](CHANGELOG.md) · [LICENSE](LICENSE)

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

Report security issues privately — see [SECURITY.md](SECURITY.md).

## License

OpenHaven is licensed under the [GNU Affero General Public License
v3.0](LICENSE).

## Acknowledgments

- [OpenFamily](https://github.com/wheresfrank/openfamily) by wheresfrank (AGPL-3.0) —
  the self-hosted family location tracker OpenHaven is forked from and rebranded.
- [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors for
  the map data (© ODbL)
- [flutter_map](https://docs.fleaflet.dev/) and [Leaflet](https://leafletjs.com/)
  for rendering it
- [ntfy](https://ntfy.sh/) and [UnifiedPush](https://unifiedpush.org/) for
  Google-free Android notifications
- [TimescaleDB](https://www.timescale.com/) and [PostGIS](https://postgis.net/)
  for history and geofences
- [tileserver-gl](https://github.com/maptiler/tileserver-gl) for private maps
- [background_locator_2](https://pub.dev/packages/background_locator_2) for
  the background location isolate we vendor and patch

<!-- ci-note -->

## Star History

<a href="https://www.star-history.com/?repos=bigflubba%2Fopenhaven&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=bigflubba/openhaven&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=bigflubba/openhaven&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=bigflubba/openhaven&type=date&legend=top-left" />
 </picture>
</a>