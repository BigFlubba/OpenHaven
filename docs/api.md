# API reference

<details>
<summary>Family API</summary>

| Method | Path | Purpose |
|---|---|---|
| GET | `/healthz` | Health check |
| GET | `/config` | Public ntfy, tile URLs, and whether APNs / SMS are configured |
| POST | `/auth/register` | Create account |
| POST | `/auth/login` | Password + optional TOTP → token pair |
| POST | `/auth/refresh` | Rotate refresh token |
| GET | `/me` | Signed-in profile |
| PATCH | `/me` | Update display name and/or phone |
| PATCH | `/me/password` | Change password (requires current password) |
| GET | `/me/contacts` | List emergency contacts |
| POST | `/me/contacts` | Add an emergency contact |
| DELETE | `/me/contacts/{id}` | Remove an emergency contact |
| GET | `/api/profile` | Own profile and avatar metadata |
| GET | `/api/profile/avatar` | Private profile image |
| PUT | `/api/profile/avatar` | Upload PNG/JPEG (raw body, max 5 MiB) |
| DELETE | `/api/profile/avatar` | Remove profile image |
| GET | `/family/members/{id}/avatar` | Same-family member's private image |
| GET | `/family/members/{id}/history?from&to` | One day of trail + visits |
| POST | `/families` | Create a family (caller becomes admin) |
| GET | `/family` | Get your family |
| PATCH | `/family` | Rename (admin) |
| POST | `/family/leave` | Leave (last admin cannot) |
| GET | `/family/members` | List members |
| PATCH | `/family/members/{id}/role` | Change a member's role |
| POST | `/family/invites` | Create an invite code (admin) |
| POST | `/family/join` | Join by invite code |
| GET / POST | `/family/places` | List / create places |
| PATCH / DELETE | `/family/places/{id}` | Update / delete a place |
| GET / POST | `/family/geofences` | List / create geofences |
| PATCH / DELETE | `/family/geofences/{id}` | Update / delete a geofence |
| GET | `/audit` | Recent audit entries (admin) |
| POST | `/devices` | Register a device |
| GET | `/devices` | List your devices |
| PATCH | `/devices/{id}` | Attach or clear push / UnifiedPush endpoint |
| POST | `/locations` | Ingest a location point |
| POST | `/alerts/check-in` | Check in (WS + push + optional SMS) |
| POST | `/alerts/help` | Help alert (family only) |
| POST | `/alerts/sos` | SOS to family plus emergency contacts |
| POST | `/alerts/{id}/resolve` | I'm-safe follow-up (sender only) |
| GET | `/alerts/share/{token}` | Public 24h share page (no auth) |
| WS | `/ws/stream` | Live position stream (family-scoped) |

</details>

<details>
<summary>Platform-admin API</summary>

All routes require a platform admin. The SPA at `/admin` calls these under
`/api/admin/*`.

| Method | Path | Purpose |
|---|---|---|
| GET / POST | `/api/admin/families` | List / create families |
| PATCH / DELETE | `/api/admin/families/{id}` | Rename / delete a family |
| GET | `/api/admin/families/{id}/members` | List one family's members |
| GET | `/api/admin/members` | List every member |
| GET | `/api/admin/members/{id}/avatar` | Member's private image |
| GET | `/api/admin/members/{id}/history?from&to` | One day of history |
| PATCH | `/api/admin/members/{id}/family` | Move a member to another family |
| GET / POST | `/api/admin/users` | List / create accounts |
| PATCH | `/api/admin/users/{id}/family` | Assign or unassign a family |
| PATCH | `/api/admin/users/{id}/role` | Change family role |
| PATCH | `/api/admin/users/{id}/password` | Reset password |
| GET | `/api/admin/places` | Every saved place |
| GET / POST | `/api/admin/invites` | List / create invite codes |
| GET | `/api/admin/apk` | Download the latest Android APK (GitHub Release, cached in `APK_DIR`) |
| POST | `/api/admin/apk/build` | Optional on-server build (needs Flutter) |
| GET | `/api/admin/apk/status` | Poll that build |
| GET / PUT / DELETE | `/api/admin/settings/sms` | Twilio SMS settings (token never returned) |
| GET | `/api/admin/update/status` | Deployed vs. latest commit; updater availability |
| POST | `/api/admin/update/apply` | Pull + rebuild + rolling restart (needs the updater sidecar) |
| GET | `/api/admin/update/log` | Tail of the updater's log |
| WS | `/api/admin/ws` | Live positions across all families |

</details>