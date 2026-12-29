# Roadmap

Shipped: auth, families, devices, live map, places, geofences, ntfy / APNs,
SOS / Help / Check in, emergency contacts, history, avatars, biometric
unlock, 90-day retention, audit log, invite-gated registration, and the
web admin panel.

Not in this release (ideas, not promises):

- Adaptive, battery-aware tracking driven by activity recognition
- Driving reports / trip summaries
- Passkeys (WebAuthn)
- End-to-end encryption of location (conflicts with server-side geofences)
- Crash detection

iOS background tracking is limited by Apple; Android OEM battery managers
can still kill the service despite a correct foreground service. Those are
platform constraints, not bugs we can fully paper over.