# Features

The full feature list. The README keeps a condensed version; this page is the
reference. The admin panel has its own page: [admin-panel.md](admin-panel.md).

## Live map

- Full-bleed **OpenStreetMap**, updated over a WebSocket —
  [flutter_map](https://docs.fleaflet.dev/) on the phone,
  [Leaflet](https://leafletjs.com/) in the admin panel. No Google Maps, no
  Mapbox, no Google Places
- Member bubbles with photo avatars, per-person color rings, battery, and
  last-seen time
- Status rings for live, low battery, GPS trouble, stopped, and error
- Driving and cycling badges on the live map; Home / Work / Gym on the
  history timeline
- Zoom-aware clustering with tap-to-fan-out when people overlap
- Street (OSM) and optional satellite layers
- Approximate-location zone when GPS accuracy is poor
- A dedicated **People** roster (live status, invite, tap through to a
  member profile)

## Places and geofences

- Named places you save (Home, School, Work, Gym, or custom) — stored on
  your server, not looked up from Google Places
- Per-place radius and arrive / leave alerts
- Server-side geofencing with a 60-second debounce so jitter at the boundary
  does not spam notifications
- Role-gated: children can see places, only admins and members can edit them
- Save a place by dropping a pin on the map

## Safety

- **SOS** — tap to send, or press-and-hold for a discreet 10-second countdown
  with slide-to-cancel; practice mode; “I'm safe” follow-up
- **Help** — a non-emergency ping to the family only (no emergency contacts)
- **Check in** — “I'm here” with an optional note
- Emergency contacts who receive SOS even without the app (shown only when SMS is configured)
- Optional Twilio SMS from admin Settings or `TWILIO_*`; in-app push and WebSocket still work without it
- A public 24-hour share page for an alert (token in the SMS, no login)

## History

- Per-member day view: map trail plus a visit timeline
- Named place stays, unnamed dwells, and in-transit segments
- Save an unnamed stop as a family place
- 90-day retention (TimescaleDB); last-known position is kept so inactive
  members stay on the map

## Families and accounts

- Create a family or join with an invite code
- Roles: **admin**, **member**, **child**
- Invite codes (8-character, Crockford alphabet, default 7-day / single-use)
- Rename the family, change roles, leave (last admin cannot leave)
- Profile name, phone, and a private avatar (never a public URL)
- Location-sharing toggle: this device stops reporting when you turn it off
- Optional biometric unlock (Face ID / Touch ID / Android biometrics) on
  cold start and return-to-foreground

## Push and background location

- Android: foreground service with a persistent notification; restarts after
  reboot; battery-optimization exemption prompt so OEM killers do not stale
  the fix
- iOS: `location` background mode
- Tracking starts after login and stops on logout
- ntfy / UnifiedPush on Android; APNs on iOS
- One generic APK for every deployment — first launch asks for the server URL

Operational detail for background location and push:
[mobile-apps.md](mobile-apps.md).