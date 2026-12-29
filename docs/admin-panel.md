# Web admin panel

The backend serves the panel at `/admin`. The Vite + React + Leaflet SPA is
embedded with `go:embed`; no separate web server.

A **platform admin** — distinct from a family admin — can:

- Watch a live map of every family and member
- Browse per-member day history
- Create, rename, and delete families; move people between them
- Manage every account (including people with no family): create users,
  assign families, change roles, reset passwords
- Generate invite codes for any family
- Download the Android APK
- Jump with a ⌘K command menu

Setting `PLATFORM_ADMIN_EMAIL` also **closes open registration**: new users
need a valid invite code.

## Grant platform-admin access

Platform admin is a per-user flag (`users.platform_admin`), not family admin.
There is no self-service signup for it.

1. Set `PLATFORM_ADMIN_EMAIL` and `PLATFORM_ADMIN_PASSWORD` in `.env`.
2. Start the API. On startup it creates that account if needed, marks it
   `platform_admin`, and creates a family for it. If the account already
   exists, it is promoted (idempotent — safe to leave set).

Setting `PLATFORM_ADMIN_EMAIL` **closes open registration**.

## Use it

1. `docker compose up -d --build` and open `https://<your-host>/admin`.
2. Log in with the platform-admin account (same `/auth/login` flow, including
   TOTP if enabled on the account).
3. **Dashboard** — live map of every family (color rings, status dots,
   movement badges, Home / School / Work pins) over `/api/admin/ws`.
   **History** — one day's trail and visits for any member.
   **Families** — create / rename / delete, move members, invite codes.
   **Users** — every account, including people with no family; create,
   assign, change role, reset password.
   **Builds** — download the Android APK.
   **Settings** — your account (name, password, photo), this server, and
   server updates (see [Updating the server](#updating-the-server)).

## Invite codes

When registration is closed, a new user must present a valid invite. Each
code is bound to a family and role (admin / member / child), default 7-day
expiry, single use.

Codes are 8-character strings from a Crockford-style alphabet (ambiguous
`0`/`O` and `1`/`I`/`L` removed). They are case-insensitive and tolerate
spaces and dashes (`ab12-cd34` matches `AB12CD34`).

- Family admins generate codes in the app (`POST /family/invites`).
- Platform admins generate codes for any family from **Families**.
- Register with `invite_code`, or join later with `POST /family/join`.

## APK builds

Public `v*` GitHub Releases ship the signed Android APK asset named after
the version (`openhaven-v<version>.apk`, for example `openhaven-v1.2.0.apk`)
— download it from the
[latest release](https://github.com/BigFlubba/OpenHaven/releases/latest).
The `apk-*` CI releases are prereleases: dev and tester builds named after
their commit (`openhaven-<shortsha>.apk`) that are never marked Latest and
are not the supported install path.

The server does **not** build APKs. The admin **Download** button follows the
latest user-facing `v*` semver GitHub Release that has an `.apk` asset and
caches it in `APK_DIR`. It does not use the `apk-*` CI firehose.

Public GitHub Releases do not need a token. Set `APK_GITHUB_TOKEN` in
`.env` only if you fetch from a private fork or hit GitHub's
unauthenticated rate limit, then recreate the API container.

One generic APK works for every deployment because of the runtime server URL
screen.

For CI build details, signing keystores, and `versionCode`/`versionName`
rules, see [building.md](building.md#building-the-android-apk).

## Updating the server

The admin **Settings → Server updates** card shows the commit the server is
running and whether a newer commit exists upstream, with an **Update now**
button that pulls the latest code and rebuilds/recreates changed containers —
no shell access required.

The button is powered by the `updater` sidecar (docker-compose service), which
mounts the compose project directory and the Docker socket and runs
`git fetch`, checks out the remote default branch (or `UPDATE_BRANCH`),
fast-forwards it with `--ff-only`, then `docker compose up -d --build` on
behalf of the API, which cannot update itself from inside its own container.

To enable it, set a long random shared token in `.env`:

```bash
UPDATER_TOKEN=*** rand -hex 32)
```

then `docker compose up -d --build` once more (this builds the sidecar). The
token must be identical on both sides; compose wires it to both services.
Leave it empty to disable self-update entirely — the card still reports
versions and tells you the manual commands. The updater listens only on the
internal Docker network (no published ports) and rejects every request without
the token.

Notes:

- **Security:** mounting `/var/run/docker.sock` is root-equivalent host access.
  That is inherent to in-panel updates; the sidecar is internal-only,
  token-gated, runs exactly two fixed commands, and update triggers are
  audit-logged as `admin.update_apply`.
- The updater always deploys the remote default branch (usually `main`), even
  if the clone was left on a feature branch whose remote copy was deleted
  after merge. Override with `UPDATE_BRANCH` if you deploy something else.
- Local changes in the clone make checkout or `git merge --ff-only` fail
  loudly rather than silently clobbering them; resolve and re-run the button.
- If the sidecar's own image changed, its container may be recreated mid-run;
  the card then reports the run as *interrupted*. Verify container health and
  press the button again.
- Without the sidecar enabled you can always update manually:
  `git checkout main && git pull --ff-only origin main && docker compose up -d --build`.
- Running from the prebuilt GHCR images (the `docker-compose.ghcr.yml`
  override)? The button rebuilds from source and does not use the override;
  see [self-hosting.md](self-hosting.md#install-from-prebuilt-images)
  for the manual pull-based update flow.