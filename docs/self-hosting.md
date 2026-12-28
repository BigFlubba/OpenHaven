# Self-hosting OpenHaven

Production checklist for operators. The README [Quick start](../README.md#quick-start)
is enough for a laptop. Use this before you invite a family onto a VPS or NAS
that is reachable from the internet.

If you'd rather not open ports or buy a domain — Tailscale, NetBird, or
Cloudflare Tunnel — see [remote-access.md](remote-access.md).

## Install from prebuilt images

Every release publishes the two repo-built images to GHCR:
`ghcr.io/bigflubba/openhaven-api` and `ghcr.io/bigflubba/openhaven-updater`
(tags: the release version, plus `latest`). Publishing is automatic — the
release workflow dispatches the image build, so no manual step is needed.
Pulling them skips the local build — useful on a NAS or small VPS. Do the
`.env` checklist below first, then:

```bash
cp .env.example .env    # edit per the checklist below
docker compose -f docker-compose.yml -f docker-compose.ghcr.yml pull
docker compose -f docker-compose.yml -f docker-compose.ghcr.yml up -d
```

Pin a release instead of following `latest` (recommended for production —
`latest` moves with every release):

```bash
OPENHAVEN_IMAGE_TAG=1.1.1 docker compose -f docker-compose.yml \
  -f docker-compose.ghcr.yml pull
OPENHAVEN_IMAGE_TAG=1.1.1 docker compose -f docker-compose.yml \
  -f docker-compose.ghcr.yml up -d
```

### Updating a prebuilt install

The admin **Update server** button runs plain `docker compose build` + `up`
from the git checkout — it does not use the GHCR override, so after a button
update the stack runs locally built images. To stay on pulled images, update
manually instead (the same commands as install):

```bash
git pull --ff-only
docker compose -f docker-compose.yml -f docker-compose.ghcr.yml pull
docker compose -f docker-compose.yml -f docker-compose.ghcr.yml up -d
```

Unreleased commits are available as per-PR dev images
(`openhaven-api-dev` / `openhaven-updater-dev`, tag `pr-<N>-<sha>`); each PR
gets a comment with its exact command.

## Before `docker compose up`

1. Copy `.env.example` to `.env`. Do not commit `.env`.
2. Set `APP_ENV=production`.
3. Set `JWT_SECRET` to at least 32 random bytes (`openssl rand -base64 48`).
4. Set `POSTGRES_PASSWORD` (and `DATABASE_URL` with `sslmode=require` if Postgres
   is not on the Compose network).
5. Set `SITE_ADDRESS=openhaven.example.com` (Caddy will request a certificate).
6. Set `PLATFORM_ADMIN_EMAIL` and `PLATFORM_ADMIN_PASSWORD`. This creates the
   first admin and **closes open registration** (invite codes required).
7. Set `TLS_BEHIND_PROXY=true` (Compose default) so the API accepts HTTP from
   Caddy on the private network.

Step 5 in detail — DNS records, certificate behavior, and troubleshooting — is
covered in [custom-domain.md](custom-domain.md). The admin panel's
**Settings → Custom domain** card runs live DNS and HTTPS checks against your
setup.

## Android push (ntfy)

Do **not** publish ntfy on `0.0.0.0:2586`. Current Compose binds loopback only.

For phones on the public internet:

```bash
PUSH_ADDRESS=push.example.com
NTFY_BASE_URL=https://push.example.com
CADDYFILE=Caddyfile.with-push
```

Install the [ntfy Android app](https://ntfy.sh/) on each phone. UnifiedPush
registration is silent; if alerts never arrive, ntfy is usually missing.

## Map tiles

Default street tiles are public OSM; satellite is Esri. Those hosts see the
viewport. To use another raster provider (API key goes in the URL):

```bash
TILE_URL=https://tiles.example.com/{z}/{x}/{y}.png?api_key=xxx
SATELLITE_TILE_URL=
```

The API returns these on `GET /config`. The generic APK does not need a rebuild.
A key in `TILE_URL` is visible to every phone.

## Optional SMS

Set `TWILIO_*` and `PUBLIC_BASE_URL=https://openhaven.example.com` so SOS
messages carry a share link instead of raw coordinates. The same values can
be saved on the admin **Settings** page; a saved row overrides empty env
values without restarting. Emergency contacts appear in the app only when
SMS is configured.

## Backups and disk encryption

- Volume `pgdata` is the family database. Snapshot it. Schedule `pg_dump`.
- Enable host disk encryption (LUKS, Synology volume encryption, cloud disk
  encryption). The app does not encrypt rows itself.
- Keep `app/android/upload-keystore.jks` (or CI signing secrets) backed up.
  Losing the keystore forces every phone to uninstall before they can update.

## Family setup (give this to members)

1. Install the Android APK from the admin **Builds** page (or the GitHub
   Release).
2. Enter `https://openhaven.example.com` and Connect.
3. Create an account (invite code if the server requires one).
4. Allow **Always** location, notifications, and the battery exemption.
5. Install **ntfy** so alerts arrive when the app is closed.
