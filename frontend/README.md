# frontend

The lesson player, a Next.js app that talks to the API only through its `/api` proxy.

Node and pnpm come from mise, once per machine:

```
mise install
cd frontend && pnpm install
```

Then:

```
mise run web-dev     # on localhost:3000, with the API on localhost:8000 (mise run stack-up-debug)
mise run web-check   # lint, types, formatting, tests, generated-types drift, unused code
mise run web-e2e     # the browser tests in e2e/, against the stack on mise run stack-up
mise run web-build   # the Docker image
mise run web-types   # regenerate openapi.json and the API types after changing the API
```

In `mise run web-dev`, `API_URL` says where `/api` is proxied to (default `http://localhost:8000`). In Docker, nginx does that, so the image has no API address in it. `GET /health` answers without rendering a page or calling the API. The app sets its own security headers on every route: see `src/config/security-headers.ts`.

## Layout

- `src/app/`: routes and providers. Nothing else.
- `src/features/<name>/`: one feature, with its own `api/` (requests and their react-query hooks), `components/`, `hooks/`, `constants.ts` and page. Other code imports it only through `index.ts`.
- `src/api/`, `components/`, `config/`, `hooks/`, `theme/`, `types/`, `utils/`: shared code. It never imports a feature.
- `tests/`: mirrors `src/`.
- `e2e/`: Playwright tests that drive the player against the running stack. Install the browser once with `pnpm exec playwright install chromium`.

ESLint enforces these boundaries.
