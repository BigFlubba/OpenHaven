# Run on a Synology NAS

1. **Requirements:** an x86_64 model with **Container Manager** (Docker) and
   **4 GB+ RAM** (Postgres + TimescaleDB is the main consumer).
2. Copy this repo to the NAS (`git clone` or a shared folder).
3. In Container Manager → **Project**, point at `docker-compose.yml`, or SSH:

   ```bash
   cd /path/to/openhaven
   cp .env.example .env   # set strong secrets
   docker compose up -d --build
   ```

4. **Storage:** the `pgdata` volume holds all data. Put it on a volume with
   snapshots, and schedule `pg_dump`.
5. **Remote access:** do **not** expose ports publicly if you can avoid it.
   Use Tailscale or WireGuard, then set
   `SITE_ADDRESS=openhaven.<your-tailnet>.ts.net` so Caddy gets a real
   certificate. For a public domain, set `SITE_ADDRESS=openhaven.example.com`
   and open 80/443. Full options: [remote-access.md](remote-access.md).
6. **ntfy / UnifiedPush:** set `PUSH_ADDRESS` and `NTFY_BASE_URL` so Android
   push works over TLS. `PUSH_ADDRESS` alone does not enable TLS — add a
   Caddy site block for ntfy (commented example in `caddy/Caddyfile`).
   Install the [ntfy Android app](https://ntfy.sh/) on family devices.