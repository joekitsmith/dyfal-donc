# deploy

Requirements for running this repository anywhere other than your own machine, for which the Quickstart in the [root README](../README.md) is enough. The manifests for the cluster live in the `joekitsmith/homelab` repository.

## Images

| | `api` | `tts` | `web` |
| --- | --- | --- | --- |
| Port | 8000 | 8001 | 3000 |
| Liveness | `GET /health` | `GET /health` | `GET /health` |
| Readiness | `GET /ready` | `GET /health` | `GET /health` |

They run as user 10001 with a read-only root filesystem, and define no `HEALTHCHECK`: probes belong to the deployment. `/ready` needs the database. `api` connects to `tts` and Postgres. `tts` and `web` make no outbound connections. Piper is GPL-3.0, which is why `tts` is its own service.

## Building and publishing

The `Images` workflow builds `api`, `tts` and `web` for `linux/amd64` and `linux/arm64`, scans each one and fails on any high or critical vulnerability that has a fix. A pull request builds and scans. A push to `main` also publishes `ghcr.io/joekitsmith/dyfal-donc-api`, `-tts` and `-web`, each tagged with the first seven characters of the commit SHA and with `latest`.

`latest` is the newest build of `main`. Deploy by a release version or a SHA tag instead. A new tag reaches the cluster by editing the tag in the `homelab` repository.

Scan a local image with `mise run scan-image <image>`. A finding that cannot be fixed goes in `.trivyignore.yaml` with a reason and a review date.

The `Rescan` workflow runs `mise run scan-published` every day on the newest release, or on `latest` until there is one. Give the task a tag to scan another one, such as the tag the cluster uses. A failing run means an image needs a new build or an entry in `.trivyignore.yaml`.

## Releases

Every push to `main` whose images are published also creates a GitHub Release, versioned with [CalVer](https://calver.org). The three images get the same tag, so deploy by it. The git tag is the only place the version is defined.

A release that needs manual work when deploying, such as a changed table (existing tables are never altered) or a changed setting, should say so at the top of its notes. Edit the release to add it.

`mise run release-version <commit>` shows the version a commit has or would get, and `mise run promote-images <version> <commit> --dry-run` shows what would be tagged.

## Settings

Every setting is an environment variable, and nothing is baked into an image.

| Image | Variable | Notes |
| --- | --- | --- |
| `api` | `DATABASE_URL` | Required. A `postgresql+psycopg://` URL with the user, password, host and database name, from a Secret. |
| `api` | `TTS_URL` | Where `tts` is. |
| `api` | `WEBAUTHN_RP_ID`, `WEBAUTHN_ORIGINS` | See Passkeys. |
| `api` | `SESSION_COOKIE_SECURE` | Defaults to `true`. |
| `api` | `DOCS_ENABLED` | Serves `/docs`, `/redoc` and `/openapi.json`. Leave it unset. |
| `postgres` | `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | The official image. |

The API's other settings have defaults and are in [`backend/api/README.md`](../backend/api/README.md).

## Creating the tables

Run `python -m persistence.database` from the `api` image and let it finish before the API starts. It creates the tables that are missing and is safe to repeat. It never changes a table that exists, so a changed table needs a change to the database made by hand.

## Postgres

Postgres 17 is what Compose and the tests use. The database runs as a single instance and is not backed up. A major version upgrade is a manual dump and restore.

## Cluster

### Passkeys

`WEBAUTHN_RP_ID` is the host name the browser is on, with no scheme or port. Use the exact host: `localhost` is not accepted for a page on `dyfal.localhost`. Changing it makes every existing passkey unusable.

`WEBAUTHN_ORIGINS` is the comma-separated list of origins the app is served from, written as the browser reports them: scheme, host, and a port only when it is not the default. A request that changes something is refused unless its `Origin` is listed.

| | `WEBAUTHN_RP_ID` | `WEBAUTHN_ORIGINS` | `SESSION_COOKIE_SECURE` |
| --- | --- | --- | --- |
| Local cluster, plain HTTP | `dyfal.localhost` | `http://dyfal.localhost` | `false` |
| Production, HTTPS | `dyfal.example.com` | `https://dyfal.example.com` | `true` |

### Routing

The web app is served at `/` and the API at `/api`, with the prefix removed before the API sees it. The `web` image does not proxy `/api` itself.

The nginx configuration in `nginx/` is for local Compose only. It gives the browser one origin and applies no limits or headers.

### Security headers

`web` and `api` each set these on every response: `Content-Security-Policy`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` and `Permissions-Policy`. They are defined in `frontend/src/config/security-headers.ts` and `backend/api/security_headers.py`. The front layer should not add them, because a second copy is sent as a second header.

`Strict-Transport-Security` is not set by either image: add it where TLS ends.

### Limits the front layer should apply

Per client address, answering `429` once the rate and burst are used up. A limiter must key on the real client address, and a route with its own row is not counted against `/api/auth/`.

| Route | Rate | Burst |
| --- | --- | --- |
| `/api/auth/guest` | 10 per minute | 10 |
| `/api/auth/recovery/` | 10 per minute | 5 |
| `/api/auth/` | 5 per second | 20 |
| `/api/me/problem-reports` | 5 per minute | 3 |
| `/api/exercises/` and `/api/items/` | 20 per second | 40 |

Responses under `/api/` should not be buffered, and speech needs a 60 second read timeout. The nginx in Compose applies none of these limits.
