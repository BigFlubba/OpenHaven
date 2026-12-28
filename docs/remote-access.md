# Remote access: Tailscale, NetBird, and Cloudflare Tunnel

The default way to run OpenHaven on the public internet is a real domain name
with Caddy requesting a Let's Encrypt certificate — see
[custom-domain.md](custom-domain.md) and [self-hosting.md](self-hosting.md).
This guide covers the alternatives for when you **don't want to open ports**
on your router, don't have a domain, or only want your family (not the whole
internet) to reach the server.

## Which option should I pick?

| Situation | Pick |
|---|---|
| Everyone is on the same Wi-Fi/LAN | Nothing — use `http://<server-LAN-IP>`. See the ntfy caveat below. |
| Family devices only, from anywhere; you're fine installing an app on each phone | **Tailscale** (easiest, trusted certificates included) |
| You already run NetBird, or want self-hosted control-plane / policy-based access | **NetBird** |
| You want a normal public URL (no client app on phones) but no open ports, no static IP, or the server is behind CGNAT | **Cloudflare Tunnel** |
| You have a domain and don't mind opening 80/443 | Plain [custom domain](custom-domain.md) — no tunnel needed |

Notes on the LAN-only row: the Compose stack publishes ntfy (Android push) on
`127.0.0.1:2586` only, so phones on the LAN can't reach it without a change.
Either edit the `ntfy` port mapping in `docker-compose.yml` to `"2586:80"`
(exposes it to the LAN — acceptable on a trusted home network), or use one of
the options below, which also solves it.

All three options below work with the same stack; none of them require changes
to the API itself. The API already expects to run behind a proxy
(`TLS_BEHIND_PROXY=true` is the Compose default), and the admin panel's
WebSocket (`/api/admin/ws`) passes through all of them.

## How this stack is exposed (30-second refresher)

- **Caddy** is the only entrypoint: it listens on host ports **80/443** and
  reverse-proxies everything to the API on `api:8080`. When `SITE_ADDRESS` is
  a public domain, Caddy requests Let's Encrypt certificates automatically.
- **ntfy** (Android UnifiedPush) is bound to loopback `127.0.0.1:2586` on
  purpose. Its public URL is advertised to apps via `GET /config`
  (`NTFY_BASE_URL`), so phones always learn where to register push from the
  server itself.
- **Android push in production must be HTTPS.** The app and the ntfy
  distributor expect a TLS URL in production (`APP_ENV=production`).
- The **updater sidecar** (in-admin "Update server" button) is internal-only;
  it never needs a tunnel.

## Before you start: keep your edits in an override file

The updater sidecar runs `git merge --ff-only` + `docker compose up -d --build`
for you. If you hand-edit `docker-compose.yml`, that fast-forward can fail on
your local changes. Instead, put any additions (like a `cloudflared` service)
in **`docker-compose.override.yml`** next to `docker-compose.yml` — Compose
merges it automatically, and the updater's `docker compose` calls pick it up
too:

```yaml
# docker-compose.override.yml
services:
  cloudflared:
    image: cloudflare/cloudflared:latest
    restart: unless-stopped
    command: tunnel --no-autoupdate run
    environment:
      TUNNEL_TOKEN: ${CLOUDFLARE_TUNNEL_TOKEN}
```

`.env` survives self-updates, so keep secrets there.

---

## Option 1: Tailscale

Tailscale gives every device (server, phones) a private address inside your
"tailnet", plus **free, browser-trusted certificates** for `*.ts.net` hostnames
via `tailscale serve`. This is the smoothest path for a family-only deployment.

### 1. Install Tailscale on the server

Install the [Tailscale client](https://tailscale.com/download) on the machine
running Docker (VPS, NAS with a Linux package, etc.) and log in:

```bash
tailscale up
```

In the Tailscale admin console, enable **HTTPS Certificates** for your tailnet
(Settings → "Enable HTTPS certificates"). This is what makes
`tailscale serve` hand out trusted certificates for your node's
`<node>.<tailnet>.ts.net` name.

### 2. Serve OpenHaven with `tailscale serve`

Keep Caddy on plain HTTP (`SITE_ADDRESS=:80` is the Compose default) and let
Tailscale terminate TLS at the edge of your tailnet:

```bash
# API + admin panel: https://<node>.<tailnet>.ts.net -> Caddy on port 80
tailscale serve --bg --https=443 http://127.0.0.1:80

# ntfy push: https://<node>.<tailnet>.ts.net:8443 -> ntfy on loopback 2586
tailscale serve --bg --https=8443 http://127.0.0.1:2586
```

`--bg` makes both proxies persistent (they survive reboots). Check with
`tailscale serve status`.

### 3. Configure `.env`

```bash
SITE_ADDRESS=:80                       # Caddy stays HTTP; Tailscale does TLS
ALLOWED_ORIGIN=https://my-server.my-tailnet.ts.net
NTFY_BASE_URL=https://my-server.my-tailnet.ts.net:8443
APP_ENV=production                     # plus JWT_SECRET, POSTGRES_PASSWORD, etc.
```

`ALLOWED_ORIGIN` must match the origin **exactly**, scheme included, or app
clients fail CORS.

### 4. Connect family devices

Install the Tailscale app on each family phone, sign in to the same tailnet
(you can approve devices from the admin console), then enter
`https://my-server.my-tailnet.ts.net` as the server URL in OpenHaven.

### Can't install Tailscale on the host? Use a sidecar container

If the host can't run Tailscale (some NAS setups), add a sidecar to your
`docker-compose.override.yml` instead. It joins the same Docker network, so it
can proxy to `caddy` and `ntfy` by service name:

```yaml
# docker-compose.override.yml
services:
  tailscale:
    image: tailscale/tailscale:latest
    hostname: openhaven
    restart: unless-stopped
    environment:
      TS_AUTHKEY: ***
      TS_STATE_DIR: /var/lib/tailscale
      TS_EXTRA_ARGS: --advertise-tags=tag:container
    volumes:
      - tailscale-state:/var/lib/tailscale
```

Add `tailscale-state:` under `volumes:`, then run
`docker compose exec tailscale tailscale up` once and use `tailscale serve`
inside that container the same way as above (targeting `http://caddy:80` and
`http://ntfy:80` instead of loopback). Generate the auth key in the Tailscale
admin console (Settings → Keys → "Generate auth key"; mark it ephemeral or
reusable as you prefer).

> **Caddy note:** Caddy *can* fetch `*.ts.net` certificates directly from the
> local Tailscale daemon, but that requires the `tailscaled` socket to be
> reachable from inside the Caddy container and HTTPS enabled on the tailnet.
> The `tailscale serve` approach above avoids that wiring entirely and is the
> simpler default.

---

## Option 2: NetBird

NetBird works like Tailscale (WireGuard mesh, devices get private addresses
and DNS names) with a self-hostable management server and access policies.

### 1. Connect the server to NetBird

Either install the [NetBird client](https://docs.netbird.io/get-started/install)
on the host, or run it as a container. Host install is simpler:

```bash
netbird up --setup-key <YOUR-SETUP-KEY>
```

Setup keys are created in the NetBird dashboard (Settings → Setup Keys).
After connecting, note the peer's NetBird address or DNS name.

If you prefer a container, add this to `docker-compose.override.yml`:

```yaml
services:
  netbird:
    image: netbirdio/netbird:latest
    hostname: openhaven
    restart: unless-stopped
    cap_add:
      - NET_ADMIN
      - SYS_ADMIN
      - SYS_RESOURCE
    devices:
      - /dev/net/tun:/dev/net/tun
    network_mode: host
    environment:
      NB_SETUP_KEY: ***
    volumes:
      - netbird-state:/var/lib/netbird
```

(`network_mode: host` lets it reach the other Compose services on localhost.)

### 2. TLS: the honest caveat

NetBird encrypts traffic but does **not** hand out certificates. Caddy's
automatic Let's Encrypt flow needs a publicly resolvable domain, so on a pure
NetBird network you have two realistic choices:

- **`tls internal`**: create `caddy/Caddyfile.internal` with a Caddyfile that
  uses Caddy's own local CA, and set `CADDYFILE=Caddyfile.internal`:

  ```
  {$SITE_ADDRESS:localhost} {
      encode gzip
      tls internal
      reverse_proxy api:8080
  }
  ```

  Then install the Caddy root CA on your devices
  (`docker compose exec caddy cat /data/caddy/pki/authorities/local/root.cert`).
  Caveat: Android does not trust user-installed CAs for every app by default —
  if the OpenHaven app rejects the certificate, switch to Tailscale or
  Cloudflare Tunnel instead of fighting it.

- **Combine with a domain**: if you have a domain anyway, the plain
  [custom-domain](custom-domain.md) flow is simpler than any VPN.

### 3. Configure `.env`

```bash
SITE_ADDRESS=<netbird-hostname-or-ip>
ALLOWED_ORIGIN=https://<netbird-hostname-or-ip>     # must match exactly
NTFY_BASE_URL=https://<netbird-hostname-or-ip>:8443
APP_ENV=production
```

Family devices need the NetBird app and access to the server peer (approve
them in the NetBird dashboard or use an auto-group from the setup key).

---

## Option 3: Cloudflare Tunnel

Cloudflare Tunnel gives you a normal public HTTPS URL with **zero inbound
ports** — the server only makes outbound connections. Great for servers behind
CGNAT, and for families who won't install a VPN app. The trade-off: Cloudflare
terminates TLS at its edge and can see traffic (it's not end-to-end private
like the VPN options), and anyone who has the URL can reach the login page.

### 1. Create the tunnel

1. In the [Cloudflare Zero Trust dashboard](https://one.dash.cloudflare.com):
   **Networks → Tunnels → Create a tunnel** (choose Cloudflared).
2. Copy the **tunnel token** it gives you.
3. Add it to `.env`:

```bash
CLOUDFLARE_TUNNEL_TOKEN=<token>
```

### 2. Add the cloudflared service

Use the `docker-compose.override.yml` snippet from
[Before you start](#before-you-start-keep-your-edits-in-an-override-file)
above, then:

```bash
docker compose up -d
docker compose logs cloudflared   # should say "Registered tunnel connection"
```

### 3. Add public hostnames in the dashboard

Back in the tunnel's **Public Hostname** tab, add two hostnames (both with
service type **HTTP**):

| Public hostname | URL |
|---|---|
| `openhaven.example.com` | `http://caddy:80` |
| `push.example.com` | `http://ntfy:80` |

Cloudflare resolves those service names inside your Docker network, so no
ports need publishing at all. Cloudflare provides the public TLS certificate
for each hostname automatically — no Let's Encrypt step, no port 80 forwarding.

### 4. Configure `.env`

```bash
SITE_ADDRESS=:80                          # Caddy stays HTTP; Cloudflare does TLS
ALLOWED_ORIGIN=https://openhaven.example.com
NTFY_BASE_URL=https://push.example.com
PUBLIC_BASE_URL=https://openhaven.example.com   # if you use SMS share links
APP_ENV=production
```

Note this setup does **not** need `PUSH_ADDRESS` / `CADDYFILE.with-push`:
the ntfy hostname is routed by Cloudflare straight to the `ntfy` container,
bypassing Caddy. Keep ntfy bound to loopback as-is.

Because the server is reachable at a real public hostname, you can also keep
the plain Caddy + Let's Encrypt setup if you *do* open ports — the tunnel is
only needed to avoid opening them.

---

## TLS cheat sheet

| Setup | Who provides the certificate | What phones see |
|---|---|---|
| Public domain (no tunnel) | Let's Encrypt via Caddy | `https://openhaven.example.com` — trusted |
| Tailscale serve / funnel | Tailscale CA, trusted by OS/browsers | `https://<node>.<tailnet>.ts.net` — trusted |
| NetBird + `tls internal` | Caddy's local CA — **must be installed on devices** | `https://<netbird-name>` — trusted only after CA install |
| Cloudflare Tunnel | Cloudflare edge certificate | `https://openhaven.example.com` — trusted |

Rules of thumb:

- Caddy's automatic HTTPS **needs a publicly resolvable domain** that reaches
  ports 80/443 (or 443 with a DNS challenge). Private tailnet/NetBird names
  don't qualify — that's why the VPN options terminate TLS elsewhere.
- **Android push (ntfy/UnifiedPush) must be HTTPS in production.** Whatever
  you pick, make sure `NTFY_BASE_URL` is an `https://` URL that phones can
  actually reach, and that it matches what the server advertises on
  `GET /config`.
- `ALLOWED_ORIGIN` must match the app's origin exactly (scheme + host +
  port). A mismatch is the #1 "app can't connect" cause after switching
  access methods.

## Pitfalls

- **WebSocket through the tunnel.** The live map and admin dashboard use
  WebSockets (`/ws/stream`, `/api/admin/ws`). Tailscale serve, NetBird, and
  Cloudflare Tunnel all pass WebSockets through without special config. If a
  connection drops oddly, check for an extra proxy in front (some host-level
  nginx setups buffer or time out WebSockets) — with these options there is
  no extra proxy.
- **The updater and your customizations.** Self-update does
  `git merge --ff-only` + `docker compose up -d --build`. Local edits to
  `docker-compose.yml` can block the fast-forward; put additions in
  `docker-compose.override.yml` (picked up automatically) and secrets in
  `.env` (survives updates). If the updater's own image changed mid-run, the
  admin card may report the run as *interrupted* — verify health and press
  Update again.
- **ntfy base URL.** `NTFY_BASE_URL` is advertised to every app via
  `GET /config`, and the generic APK registers push from it. If you change
  how phones reach the server (new domain, new tunnel, new port), update
  `NTFY_BASE_URL` and recreate the API container, or phones keep polling the
  old URL.
- **Don't publish ntfy yourself.** Keep the Compose default
  (`127.0.0.1:2586`). The tunnel/serve options above reach ntfy through the
  private network; publishing `0.0.0.0:2586` would bypass the TLS story.
- **Tailscale serve persistence.** Use `--bg` (as shown) so proxies survive
  reboots; foreground `tailscale serve` dies when the session ends.
- **iOS push is unaffected.** APNs works the same regardless of which option
  you choose; only the Android/ntfy path depends on the URL above.

## Verify it works

1. From a device on the tailnet/NetBird (or the public URL for Cloudflare):

   ```bash
   curl https://<your-access-url>/healthz
   # {"status":"ok"}
   ```

2. Check what the server advertises for push:

   ```bash
   curl https://<your-access-url>/config
   # ntfyBaseUrl should be the https:// URL you set in NTFY_BASE_URL
   ```

3. Open `https://<your-access-url>/admin`, log in, and confirm the live map
   updates (that's the WebSocket working).

4. On an Android phone: install the ntfy app, register with OpenHaven, send a
   test SOS/check-in with the app closed.