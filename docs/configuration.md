# Configuration

Every environment variable and build-time flag. The operator checklist for
fresh production installs is in
[self-hosting.md](self-hosting.md#before-docker-compose-up).

## Backend

| Variable | Default | Purpose |
|---|---|---|
| `HTTP_ADDR` | `:8080` | API listen address |
| `DATABASE_URL` | local dev URL | PostgreSQL connection string |
| `POSTGRES_USER` / `POSTGRES_DB` | `openhaven` | Database identity for fresh Compose installs |
| `JWT_SECRET` | `change-me-in-production` | JWT signing secret (**set this**) |
| `ACCESS_TOKEN_TTL` | `15m` | Access token lifetime |
| `REFRESH_TOKEN_TTL` | `720h` | Refresh token lifetime |
| `ALLOWED_ORIGIN` | *(empty)* | CORS origin |
| `APP_ENV` | `development` | `production` fails fast on insecure defaults |
| `TLS_CERT_FILE` / `TLS_KEY_FILE` | *(empty)* | Direct HTTPS (Caddy is the usual path) |
| `TLS_BEHIND_PROXY` | `false` | `true` when a reverse proxy terminates TLS |
| `INSECURE_HTTP` | `false` | Opt-out of TLS (trusted private networks only) |
| `VERBOSE_PUSH` | `false` | Include the user's name in push payloads |
| `NTFY_BASE_URL` | *(empty)* | Public ntfy origin advertised on `GET /config` |
| `TILE_URL` | OSM public tiles | Street `{z}/{x}/{y}` template on `GET /config` |
| `SATELLITE_TILE_URL` | Esri public tiles | Satellite template on `GET /config` |
| `PLATFORM_ADMIN_EMAIL` | *(empty)* | First platform admin; also closes open registration |
| `PLATFORM_ADMIN_PASSWORD` | *(empty)* | Password for the auto-created admin account |
| `APNS_KEY_FILE` | *(empty)* | APNs `.p8` key (empty disables APNs) |
| `APNS_KEY_ID` / `APNS_TEAM_ID` / `APNS_TOPIC` | *(empty)* | APNs identifiers |
| `APNS_PRODUCTION` | `false` | Use the APNs production endpoint |
| `TWILIO_ACCOUNT_SID` / `TWILIO_AUTH_TOKEN` / `TWILIO_FROM` | *(empty)* | Optional SMS; empty keeps alerts in-app |
| `PUBLIC_BASE_URL` | *(empty)* | HTTPS origin for SMS share links |
| `APK_DIR` | `/data/apk` | Directory that caches the GitHub Release APK |
| `APK_GITHUB_REPO` | *(empty)* | GitHub `owner/name` whose latest v* semver Release holds the APK |
| `APK_GITHUB_TOKEN` | *(empty)* | Optional PAT to fetch the APK (needed for a private fork; Contents: Read) |

## Flutter app (`--dart-define`)

| Variable | Default | Purpose |
|---|---|---|
| `OPENHAVEN_API_URL` | *(empty)* | Backend base URL (runtime screen if unset) |
| `OPENHAVEN_NOMINATIM_URL` | *(empty)* | Optional Nominatim endpoint for address search |
| `OPENHAVEN_APP_VERSION` | `0.1.0` | Version reported when registering this device |