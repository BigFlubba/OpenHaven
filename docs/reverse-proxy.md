# Reverse proxy

How to put OpenHaven behind a reverse proxy: the bundled Caddy setup
(default), or Traefik and nginx if you prefer those.

## What the stack expects

Whatever proxy you use, these invariants hold:

- The **API listens on `:8080`** (plain HTTP, `HTTP_ADDR`). It is not published
  to the host by default — the proxy talks to it over the Compose network
  (or you publish `127.0.0.1:8080` yourself, see the nginx section).
- Set **`TLS_BEHIND_PROXY=true`** whenever the proxy terminates TLS (the
  Compose default already does). The API refuses to serve cleartext location
  data otherwise, unless `INSECURE_HTTP=true` on a trusted private network.
- **WebSockets** power the live map (`/ws/stream`) and the admin panel
  (`/api/admin/ws`, SPA served at `/admin`). The proxy must pass
  `Upgrade`/`Connection` headers through — Caddy and Traefik do this
  automatically; nginx needs the explicit headers shown below.
- `ALLOWED_ORIGIN` must match the exact origin clients use (scheme included),
  and `PUBLIC_BASE_URL` should be the public HTTPS origin for SMS share
  links.

## Caddy (bundled default)

`docker-compose.yml` ships a Caddy service that publishes ports 80/443 and
reverse-proxies everything to `api:8080`. Its config is
`caddy/Caddyfile`, parameterized by `SITE_ADDRESS` in `.env`.

### IP address only (no domain)

The default `SITE_ADDRESS=:80` serves plain HTTP on port 80 — no domain, no
certificate:

```bash
cp .env.example .env   # SITE_ADDRESS=:80 is already the default
docker compose up -d --build
curl http://<server-ip>/healthz   # {"status":"ok"}
```

Reach the app at `http://<server-ip>` (see the README Quick start). Fine for
a trusted LAN; put TLS in front before exposing it to the internet. Note that
ntfy is loopback-only by default, so phones on other devices cannot register
for UnifiedPush until `NTFY_BASE_URL` points somewhere they can reach.

### Custom domain with automatic HTTPS

Serving behind a real domain name (for example `openhaven.example.com`) gives
every device automatic HTTPS: Caddy requests and renews a Let's Encrypt
certificate for you. No certbot, no manual renewal.

The admin panel (**Settings → Custom domain**) shows your current setup and
runs live DNS and HTTPS checks against it, so you can verify each step below
without SSH-ing into the server.

#### 1. Point DNS at the server

At your DNS provider, create a record for the name you want:

| Record | Name                    | Value                  |
|--------|-------------------------|------------------------|
| A      | `openhaven.example.com` | your server's public IPv4 |
| AAAA   | `openhaven.example.com` | your server's public IPv6 (optional) |

If your server sits behind a router (home NAS), forward external ports **80**
and **443** to it. Port 80 is required even though traffic ends up on 443:
Let's Encrypt uses it for the initial challenge and for HTTP→HTTPS redirects.

DNS changes can take minutes to hours to propagate. The panel's **DNS** check
tells you when the name resolves.

#### 2. Set the domain in `.env`

In the `.env` file next to `docker-compose.yml`:

```bash
SITE_ADDRESS=openhaven.example.com
ALLOWED_ORIGIN=https://openhaven.example.com
PUBLIC_BASE_URL=https://openhaven.example.com
APP_ENV=production
```

- `SITE_ADDRESS` — what Caddy serves; this is what triggers certificate
  issuance.
- `ALLOWED_ORIGIN` — must match the origin exactly (scheme included) or app
  clients will fail CORS.
- `PUBLIC_BASE_URL` — used for share links in SMS alerts.

#### 3. Apply and verify

```bash
docker compose up -d
```

Caddy obtains the certificate on startup (it may take a few seconds). The
panel's **HTTPS** check passes once `https://your-domain/healthz` answers from
the server with a valid certificate.

Then point the apps at `https://your-domain` (Settings → About → Copy server
URL in the web panel).

> **Home-network note:** some routers do not support NAT loopback, so the
> server may not be able to reach its own domain even though phones outside
> the network can. If the HTTPS check fails but everything else works, test
> from a phone on mobile data before debugging further.

### Android push on its own subdomain

Phones on the public internet need to reach the ntfy push server over TLS.
Give it a second name (e.g. `push.example.com`, an A record at the same IP)
and set in `.env`:

```bash
PUSH_ADDRESS=push.example.com
NTFY_BASE_URL=https://push.example.com
CADDYFILE=Caddyfile.with-push
```

`caddy/Caddyfile.with-push` adds a second site block that reverse-proxies
`{$PUSH_ADDRESS}` to `ntfy:80`. Keep ntfy bound to loopback only (the Compose
default); the proxy is the only public entrypoint. See
[self-hosting.md](self-hosting.md) for details.

### Caddy troubleshooting

- **"DNS check fails: does not resolve yet"** — the record does not exist or
  has not propagated. Double-check the name and value at your provider.
- **Certificate errors right after switching** — Caddy needs outbound access
  to Let's Encrypt and inbound port 80 for the challenge. Wait a minute and
  re-run the checks.
- **App can't connect after the switch** — `ALLOWED_ORIGIN` usually doesn't
  match `https://your-domain` exactly.
- **Domain changed?** Update `SITE_ADDRESS`, `ALLOWED_ORIGIN`,
  `PUBLIC_BASE_URL` (and the push trio if used) together, then
  `docker compose up -d`. All values live in `.env`, which survives server
  self-updates.

## Traefik

Traefik works the same way: terminate TLS at the edge, forward to
`api:8080`, and WebSockets pass through without extra configuration.

Create a `docker-compose.traefik.yml` override next to `docker-compose.yml`
and run `docker compose -f docker-compose.yml -f docker-compose.traefik.yml
up -d`:

```yaml
services:
  traefik:
    image: traefik:v3
    command:
      - --providers.docker=true
      - --providers.docker.exposedbydefault=false
      - --entrypoints.web.address=:80
      - --entrypoints.websecure.address=:443
      - --certificatesresolvers.le.acme.email=you@example.com
      - --certificatesresolvers.le.acme.storage=/letsencrypt/acme.json
      - --certificatesresolvers.le.acme.httpchallenge=true
      - --certificatesresolvers.le.acme.httpchallenge.entrypoint=web
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
      - letsencrypt:/letsencrypt

  api:
    labels:
      - traefik.enable=true
      - traefik.docker.network=openhaven_default
      - traefik.http.routers.openhaven.rule=Host(`openhaven.example.com`)
      - traefik.http.routers.openhaven.entrypoints=websecure
      - traefik.http.routers.openhaven.tls.certresolver=le
      - traefik.http.services.openhaven.loadbalancer.server.port=8080

volumes:
  letsencrypt:
```

Notes:

- The network name is `<compose-project>_default`; the pinned project name in
  `docker-compose.yml` is `openhaven`, hence `openhaven_default`. Check with
  `docker network ls` if you renamed the project.
- For an IP-only setup (no domain), drop the TLS lines and use a rule like
  `traefik.http.routers.openhaven.rule=Host(\`192.168.1.20\`)` (or omit the
  rule) on the `web` entrypoint, and keep `SITE_ADDRESS`/`ALLOWED_ORIGIN`
  matching `http://<ip>`.
- To stop shipping Caddy alongside it, add `profiles: ["caddy"]` to the caddy
  service in the override (or `docker compose stop caddy`).
- To proxy ntfy for UnifiedPush, add the same label pattern to the `ntfy`
  service with `loadbalancer.server.port=80` and a `Host(\`push.example.com\`)`
  router, then set `NTFY_BASE_URL=https://push.example.com`.

## nginx

nginx needs explicit WebSocket headers because the API's live map and admin
panel stream over `/ws/stream` and `/api/admin/ws`.

The API is not published to the host by default. Either run nginx as a
service on the Compose network and proxy to `http://api:8080`, or publish the
API port locally and proxy to loopback:

```yaml
# in an override file
services:
  api:
    ports:
      - "127.0.0.1:8080:8080"
```

Server block (TLS terminated by nginx, e.g. via certbot):

```nginx
server {
    listen 80;
    server_name openhaven.example.com;
    # certbot will add the 443/TLS block; redirect 80 -> 443 there.

    location / {
        proxy_pass http://127.0.0.1:8080;   # or http://api:8080 on the Compose network
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 3600s;   # keep long-lived WebSocket streams alive
    }
}
```

Then in `.env`:

```bash
ALLOWED_ORIGIN=https://openhaven.example.com
PUBLIC_BASE_URL=https://openhaven.example.com
APP_ENV=production
TLS_BEHIND_PROXY=true
```

`TLS_BEHIND_PROXY=true` is already the Compose default, so the API accepts
plain HTTP from nginx on the private network. `SITE_ADDRESS` only drives the
bundled Caddy config and the admin panel's domain-status card; with nginx you
can leave it at the domain anyway so the panel checks match reality.

For ntfy/UnifiedPush, add a second server block proxying `push.example.com`
to `http://127.0.0.1:2586` (the loopback binding from Compose) and set
`NTFY_BASE_URL=https://push.example.com`.