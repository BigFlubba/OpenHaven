# Deploying OpenHaven with Portainer

OpenHaven normally runs as a plain Docker Compose stack
(`docker compose up -d`). If you already manage containers with
[Portainer](https://www.portainer.io/), you can deploy the same stack as a
Portainer **stack** instead. This page covers the two Portainer deployment
paths, the environment variables, the network model, and the updater
sidecar's behavior under Portainer.

> The link to this page from the docs index will be added at merge time by
> the maintainer (README/docs edits are handled separately).

## Why a separate compose file?

Portainer stacks run prebuilt images — Portainer does not execute `build:`
sections (it will not run `docker build` for a stack). The repository's
`docker-compose.yml` builds the `api` and `updater` images locally, so it is
not suitable as-is. `docker-compose.portainer.yml` is the same stack with:

- `api` and `updater` pulled from the prebuilt GHCR images published by
  `.github/workflows/docker-publish.yml`:
  `ghcr.io/bigflubba/openhaven-api` and `ghcr.io/bigflubba/openhaven-updater`
  (same image variables as `docker-compose.ghcr.yml`:
  `OPENHAVEN_API_IMAGE`, `OPENHAVEN_UPDATER_IMAGE`, `OPENHAVEN_IMAGE_TAG`).
- `caddy:2-alpine`, `timescale/timescaledb-ha:pg16`, `binwiederhier/ntfy`
  — identical to `docker-compose.yml`.
- The same environment passthrough as `.env.example`, the same healthchecks,
  `depends_on` conditions, and volumes.
- The same `edge` / `internal` network split (see "Network model" below).

Use `docker-compose.portainer.yml` for **both** Portainer stack types.

## Option A: Git-based stack

1. In Portainer, go to **Stacks → Add stack**.
2. Name it `openhaven`.
3. Choose **Repository** (Git-based) and enter:
   - Repository URL: `https://github.com/BigFlubba/OpenHaven`
   (the repository must be public or the URL must carry credentials)
4. Set the compose path to `docker-compose.portainer.yml`.
5. Fill in the **Environment** tab (see "Environment variables" below).
6. Click **Deploy the stack**.

Updates: use Portainer's **Update the stack** action (or enable auto-update)
to re-pull the repository and redeploy. This is the recommended update path
under Portainer — see the updater caveats below.

Caveat: with a Git-based stack the repository is cloned by the Portainer
agent, so relative bind mounts (`./caddy/...`, `.` for `REPO_DIR`) resolve
inside the agent-managed checkout rather than a host directory you control.
If a bind mount does not resolve the way you expect, set the absolute-path
variables (`CADDY_DIR`, `REPO_DIR`) instead of relying on the relative
defaults.

## Option B: Web-editor stack

1. In Portainer, go to **Stacks → Add stack**.
2. Name it `openhaven` and choose **Web editor**.
3. Paste the full contents of `docker-compose.portainer.yml`.
4. Fill in the **Environment** tab (see below).
5. Click **Deploy the stack**.

Because the web editor has no repository checkout, two paths need absolute
host directories:

- **Caddyfile**: copy `caddy/Caddyfile` (or `caddy/Caddyfile.with-push` for
  production UnifiedPush) to a host directory, e.g. `/opt/openhaven/caddy/`,
  and set `CADDY_DIR=/opt/openhaven/caddy`. The compose file mounts
  `${CADDY_DIR:-./caddy}/${CADDYFILE:-Caddyfile}`.
- **APK cache / updater**: set `REPO_DIR` to an absolute host path (see
  below). If you only want the APK cache, an empty directory is enough; the
  api mounts `${REPO_DIR:-.}/apk` at `/data/apk`.

## Environment variables

Set these in the Portainer stack's **Environment** tab (they map 1:1 to the
variables in `.env.example`; the compose file applies the same defaults, so
unset variables behave exactly as with plain Docker Compose):

| Variable | Notes |
| --- | --- |
| `SITE_ADDRESS` | Public address, e.g. `openhaven.example.com`. Local dev: `:80` (HTTP only). |
| `PUSH_ADDRESS` | Optional public ntfy address for UnifiedPush (production). |
| `CADDYFILE` | `Caddyfile` (default) or `Caddyfile.with-push`. |
| `CADDY_DIR` | Web-editor stacks only: absolute host dir containing the Caddyfile. |
| `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` | Database identity. Keep existing values when upgrading. |
| `DATABASE_URL` | Optional full connection string; defaults to the postgres service with `sslmode=disable`. In production set `sslmode=require` or `verify-full`. |
| `JWT_SECRET` | Signing secret (`openssl rand -base64 48`). |
| `ALLOWED_ORIGIN` | CORS origin; empty = same-origin only. |
| `NTFY_BASE_URL` | Public ntfy origin advertised to the app. Production must be `https://` on `PUSH_ADDRESS`. Local default: `http://localhost:2586`. |
| `TILE_URL` / `SATELLITE_TILE_URL` | Optional raster tile templates. |
| `APP_ENV` | `development` (default) or `production` (fails fast on insecure defaults). |
| `TLS_BEHIND_PROXY` | Keep `true` — Caddy terminates TLS in front of the api. |
| `TLS_CERT_FILE` / `TLS_KEY_FILE` | Only when NOT behind a proxy. |
| `INSECURE_HTTP` | Explicit cleartext opt-out; trusted private networks only. |
| `VERBOSE_PUSH` | Include the tracked user's name in push payloads. |
| `APNS_KEY_FILE` / `APNS_KEY_ID` / `APNS_TEAM_ID` / `APNS_TOPIC` / `APNS_PRODUCTION` | iOS push. Under Docker, mount the `.p8` key into the api container (see the commented volume in `docker-compose.yml`) and set `APNS_KEY_FILE` to the container path. |
| `TWILIO_ACCOUNT_SID` / `TWILIO_AUTH_TOKEN` / `TWILIO_FROM` | Optional SMS alerts. |
| `PUBLIC_BASE_URL` | Public https origin for SMS share links. |
| `PLATFORM_ADMIN_EMAIL` / `PLATFORM_ADMIN_PASSWORD` | Bootstrap the first platform admin and close open registration (invite codes required). |
| `APK_DIR` / `APK_GITHUB_REPO` / `APK_GITHUB_TOKEN` | GitHub Release APK caching (defaults match `docker-compose.yml`). |
| `FLUTTER_APP_DIR` | Only for on-server `flutter build apk` (dev machines). |
| `UPDATER_TOKEN` | Shared token for the in-admin "Update server" button. Empty disables self-update (default — see below). |
| `UPDATE_BRANCH` | Branch the Update button deploys; empty = remote default. |
| `OPENHAVEN_IMAGE_TAG` | Pin a release tag instead of `latest` for the api/updater images. |
| `OPENHAVEN_API_IMAGE` / `OPENHAVEN_UPDATER_IMAGE` | Override the image repositories (e.g. `-dev` images from `pr-image-publish.yml`). |
| `REPO_DIR` | Absolute **host** path (see updater caveats). |

Secrets note: Portainer stores stack environment variables in its database;
treat the Portainer instance itself as a sensitive component (its admin
API/UI can read them).

## Network model

Identical to `docker-compose.yml` after the networks split:

- **`edge`** — caddy + api. The only user-facing path; caddy publishes
  `80:80` and `443:443`. Caddy also joins `internal` because
  `caddy/Caddyfile.with-push` reverse-proxies to `ntfy:80` and the active
  Caddyfile is chosen at runtime via `CADDYFILE`.
- **`internal`** — api + postgres, ntfy, updater. Database traffic never
  touches the edge network. The only published port besides caddy's is
  ntfy's loopback-only `127.0.0.1:2586` (the local-dev default
  `NTFY_BASE_URL=http://localhost:2586` depends on it).

Neither network is `internal: true`: caddy needs outbound internet for
Let's Encrypt and the updater needs it for git fetch / image pulls. The goal
is service isolation, not internet blocking.

The stack pins `name: openhaven` (same as `docker-compose.yml`), so the
project name stays stable regardless of the Portainer stack name.

## Updater sidecar caveats under Portainer

The `updater` service powers the in-admin **Update server** button: it
fast-forwards a git clone and runs `docker compose up -d --build` on behalf
of the api. Under Portainer this behaves differently from plain Compose:

1. **`REPO_DIR` must be an absolute host path.** The updater mounts
   `${REPO_DIR:-.}:/repo` and drives `docker compose` from inside its own
   container, where a relative path resolves against the container, not the
   host. With a web-editor stack there is no repository checkout at all, so
   clone the repository somewhere on the host (e.g. `/opt/openhaven`) and
   set `REPO_DIR=/opt/openhaven`. The api also uses `REPO_DIR` for its APK
   cache mount (`${REPO_DIR:-.}/apk` → `/data/apk`).
2. **Docker socket.** The updater mounts `/var/run/docker.sock`, which is
   root-equivalent host access. On a local Docker environment (Portainer
   agent on the same host as Docker) this is the host socket and works. On a
   remote/agent-managed environment the socket belongs to the agent host —
   the updater would recreate containers *there*, which may or may not be
   where your Portainer stack runs.
3. **Conflict with Portainer's stack management.** The updater runs
   `docker compose up -d --build` from the `REPO_DIR` checkout, i.e. it
   recreates services from the repository's `docker-compose.yml` (build
   sections), not from your Portainer stack definition. Because the project
   name is pinned to `openhaven` in both files, the containers collide on
   name — but Portainer tracks its stack resources with its own labels, so
   a button-driven update can leave Portainer's view of the stack out of
   sync (containers recreated outside Portainer's bookkeeping).
4. **Self-update works, but is not the recommended path.** With
   `UPDATER_TOKEN` set, `REPO_DIR` pointing at a host clone, and a local
   Docker environment, the button does function. For the cleanest
   Portainer-native workflow, leave `UPDATER_TOKEN` empty (self-update
   disabled — the button then shows version information only) and update by
   redeploying the stack in the Portainer UI:
   - Git-based stack: **Update the stack** (re-pulls and redeploys).
   - Web-editor stack: re-deploy with an updated compose definition, or
     bump `OPENHAVEN_IMAGE_TAG` to a newer release and redeploy.

   Note that image-tag updates via `OPENHAVEN_IMAGE_TAG` pull new prebuilt
   GHCR images — no rebuild — which is exactly what Portainer stacks are
   for.

## Backups

Backups are unchanged by the Portainer deployment: the database lives in the
`pgdata` volume and the rest of the state in named volumes (`caddy_data`,
`caddy_config`, `ntfy_cache`, `ntfy_etc`, `deploy_meta`, `updater_data`)
plus whatever `REPO_DIR` points at on the host. See
[docs/self-hosting.md](self-hosting.md) ("Backups and disk encryption") for
the backup procedure and disk-encryption guidance.

## Troubleshooting

- **Stack deploys but caddy serves nothing / wrong site**: check
  `SITE_ADDRESS`, and for web-editor stacks that `CADDY_DIR` points at a
  directory that actually contains the Caddyfile (a missing bind-mount
  source makes Docker create an empty directory and Caddy fail to parse it).
- **api unhealthy**: `docker compose -f docker-compose.portainer.yml
  logs api` (or Portainer's container console). The api healthcheck hits
  `http://127.0.0.1:8080/healthz` inside the container.
- **Images not found**: confirm `OPENHAVEN_IMAGE_TAG` matches a published
  release tag (tags without the leading `v`, or `latest`), and that the
  GHCR images are public (or `docker login ghcr.io` on the Docker host).