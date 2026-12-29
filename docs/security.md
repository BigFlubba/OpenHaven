# Security

What OpenHaven protects — and the tradeoffs it makes deliberately. To report
a vulnerability privately, see [SECURITY.md](../SECURITY.md).

- Passwords are hashed with **Argon2id**. TOTP is verified at login when
  enabled on the account.
- Access tokens are short-lived; refresh tokens rotate via `/auth/refresh`.
- Production (`APP_ENV=production`) refuses to boot on a default `JWT_SECRET`
  or an insecure `DATABASE_URL`.
- **Encryption at rest is yours to provide.** The app does not encrypt the
  database. Enable host disk encryption (LUKS, FileVault, Synology volume
  encryption) or PostgreSQL TDE so a stolen disk is not readable location
  data.
- **90-day location retention.** TimescaleDB drops history older than 90
  days; `member_positions` keeps the last-known point.
- **Audit log** of auth, role changes, location ingest, and place / geofence
  management (`GET /audit`, family admins).
- **No third-party location pipeline.** Self-hosted tiles and ntfy keep
  viewports and notifications off vendor servers. APNs is the iOS exception
  (platform vendor; no coordinates in the payload).
- **SMS is optional.** Twilio sees destination numbers and a short-lived
  share URL on *your* server — not live coordinates, unless
  `PUBLIC_BASE_URL` is missing or not public HTTPS, in which case the
  message falls back to lat/lon. Leave Twilio unset to keep alerts on push
  and WebSocket only.
- **Background credentials** live in `shared_preferences` so the background
  isolate can refresh tokens. Biometric unlock covers the interactive UI; it
  does not encrypt those credentials or stop opted-in background reporting.
  `android:allowBackup="false"` keeps them off cloud backup.
- **No end-to-end encryption of location.** The server must read coordinates
  to evaluate geofences, build history, and fan out the live map. That is a
  deliberate tradeoff, not an oversight.