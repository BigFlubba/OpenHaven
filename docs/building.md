# Building OpenHaven

Developer-only build instructions. Users self-hosting via Docker do not need
any of this — see the [Quick start](../README.md#quick-start) in the README.

## Repository layout

```
├── backend/          Go API (REST + WebSocket, embedded admin SPA)
├── app/              Flutter app (Android + iOS)
├── web/              Admin panel source (Vite + React + Leaflet)
├── caddy/            Caddyfile
├── apk/              Cached GitHub Release APK
└── docker-compose.yml
```

Migrations live in `backend/internal/db/migrations/` and run automatically
at API startup.

## Run the API without Docker

```bash
cd backend
go build -o server ./cmd/server
DATABASE_URL="postgres://openhaven:***@localhost:5432/openhaven?sslmode=disable" \
JWT_SECRET="$(openssl rand -base64 48)" \
./server
```

## Rebuild the admin panel

The admin SPA is embedded into the Go binary with `go:embed`, so rebuild the
binary after changing anything under `web/`:

```bash
cd web
npm install
npm run build          # writes backend/web/dist/
cd ../backend
go build ./...         # embeds dist/ into the binary
```

## Building the Android APK

### CI release builds

The server does **not** build APKs. CI
([`.github/workflows/apk.yml`](../.github/workflows/apk.yml)) builds a signed
release APK on merge to `main` (when `app/` changes) and publishes it as a
GitHub Release tagged `apk-<shortsha>`, named after the commit it was built
from, for testers. Those CI tags are not GitHub Latest. Release-please
release commits (`chore: release X.Y.Z`) are skipped by `apk.yml`, so a
public `v*` release carries exactly one APK: `openhaven-v<version>.apk`,
attached by `release-please.yml`.

### Signing

Release APKs are signed with a dedicated upload keystore so Android can
install each new build as an in-place update. CI requires these repository
secrets:

- `ANDROID_KEYSTORE_BASE64` — base64-encoded `upload-keystore.jks`
- `ANDROID_KEYSTORE_PASSWORD` — keystore and key password
- `ANDROID_KEY_ALIAS` — key alias (`upload`)

Keep a backup of `app/android/upload-keystore.jks` and
`app/android/key.properties` (both gitignored). Losing the keystore means
users have to uninstall before they can install a newly signed APK.

`versionCode` is the workflow `run_number` (`flutter build apk --build-number`).
Bump `version:` in `app/pubspec.yaml` only when you want the user-visible
`versionName` to change.

### Running the app from source

```bash
cd app
flutter create .        # generates missing platform scaffolding
flutter pub get
flutter run --dart-define=OPENHAVEN_API_URL=http://localhost
```

| Target | `OPENHAVEN_API_URL` |
|---|---|
| iOS simulator | `http://localhost` |
| Android emulator | `http://10.0.2.2` (host loopback from inside the emulator) |
| Physical device | `http://<your-LAN-IP>` (e.g. `http://192.168.1.20`) |

One generic APK works for every deployment because the app shows a runtime
server-URL screen when `OPENHAVEN_API_URL` is unset at build time.

iOS-specific setup — Xcode, simulator, device signing, and APNs push — is
covered in [ios-setup.md](ios-setup.md).

## Terminology

The shared-location group is called a **family** everywhere. Earlier builds
used “group” and “circle” for the same idea; those are gone.