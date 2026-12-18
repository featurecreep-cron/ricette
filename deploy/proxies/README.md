# Reference reverse-proxy configurations

Each directory holds a configuration for one proxy, written as a Compose overlay on the
repository's `compose.yaml`. The project's system tests run each one against the app, both at
the root and under a sub-path (`tests/system/test_reference_proxies.py`).

What every configuration does, and what ricette needs from any proxy:

- **Terminate TLS** and forward plain HTTP to the app on port 8000.
- **Forward the full path unchanged.** Do not strip a sub-path; ricette expects to see
  `/ricette/...` when `PUBLIC_URL` is `https://example.org/ricette/`.
- **Send `X-Forwarded-For` and `X-Forwarded-Proto`**, and preferably `X-Forwarded-Host`.
- **List the proxy in `TRUSTED_PROXIES`** (an address or CIDR range). ricette ignores
  forwarded headers from every other address.

Settings the overlays read:

| Variable | Meaning | Default |
|---|---|---|
| `PUBLIC_URL` | the address users reach ricette at | required |
| `RICETTE_PREFIX` | the sub-path of `PUBLIC_URL`, with leading and trailing `/` | `/` |
| `PROXY_HTTPS_PORT` | the host port the proxy publishes for HTTPS | `443` |
| `PROXY_SUBNET`, `PROXY_ADDRESS` | the Compose network and the proxy's fixed address on it, which becomes `TRUSTED_PROXIES` | `172.31.250.0/24`, `172.31.250.10` |
| `PROXY_CERT_DIR` | nginx and Nginx Proxy Manager: a directory with `fullchain.pem` and `privkey.pem` | required for those two |

Run one, for example Caddy:

    PUBLIC_URL=https://localhost/ POSTGRES_PASSWORD=... DIAGNOSTICS_ENABLED=true \
      docker compose -f compose.yaml -f deploy/proxies/caddy/compose.yaml up -d

To check what ricette believes, set `DIAGNOSTICS_ENABLED=true` and open `<PUBLIC_URL>diagnostics/`.
The page shows the URL and scheme ricette has, and whether the request came through a trusted proxy.
It is unreachable while `DIAGNOSTICS_ENABLED` is unset; turn it off again once the proxy works.

Nginx Proxy Manager is configured in its web UI rather than by a file. `nginx-proxy-manager/proxy-host.json`
lists the settings to enter for the proxy host. The test applies the same settings through NPM's API.
NPM's own fallback HTTPS site is named `localhost` and refuses every TLS handshake, so a proxy host for
`localhost` never answers. Use your real domain; the test, which must use `localhost`, renames that
fallback first (`tests/system/npm.py`).
