# dyfal-donc

```
Dyfal donc a dyrr y garreg
Persistent tapping breaks the stone
```

This course operates the same way: a little speaking each day, with each word coming back just before it fades.

A spaced-repetition Welsh speaking course (South Wales Welsh) with LLM-assisted, human-curated content. Each exercise follows the same loop: hear the English, say it in Welsh, then hear the Welsh.

## Quickstart

Needs Docker and [mise](https://mise.jdx.dev/getting-started.html), which installs every other tool at the version the project pins.

```sh
mise install
cp .env.example .env
mise run stack-up          # Postgres, the speech service, the API, the web app and nginx
```

Then open http://localhost:8080. Only nginx is published: it serves the app and sends `/api` to the API, so the browser sees one origin.

## Layout

- `core/`: the pure domain library. It must never import `backend`, and a unit test enforces it.
  - [`engine/`](core/engine/README.md): the course logic
  - [`cymraeg/`](core/cymraeg/README.md): rule-based Welsh handling, independent of the engine
- `backend/`: everything that uses `core`
  - [`api/`](backend/api/README.md): a FastAPI app that runs the learn loop
  - [`persistence/`](backend/persistence/README.md): the Postgres layer
  - [`tts/`](backend/tts/README.md): the speech service
  - [`evals/`](backend/evals/README.md): gold sentences and the lemmatiser benchmark
  - [`simulation/`](backend/simulation/README.md): a seeded fake learner
  - [`tools/`](backend/tools/suggest_forms.py): command-line helpers for authors
- [`frontend/`](frontend/README.md): the lesson player, a Next.js app
- [`deploy/`](deploy/README.md): what a deployment needs, and the nginx configuration for the local Compose stack
- [`curriculum/`](curriculum/README.md): the course content as YAML
- `tests/`: unit and integration tests, mirroring the package names

## Deployment

The images, their settings and what a deployment must provide are in [`deploy/`](deploy/README.md).

## Development

Run `mise tasks` to list the tasks. With [mise activated in your shell](https://mise.jdx.dev/getting-started.html#activate-mise), `poetry` and `pnpm` are the pinned ones.

```sh
poetry install
pre-commit install         # run the checks on every commit
mise run check             # YAML, shell and workflow lint, then the four Python checks below, apart from the integration tests
mise run scan              # gitleaks over the history, Trivy over the Dockerfiles
poetry run poe format      # ruff format
poetry run poe lint        # ruff check (lint-fix to apply fixes)
poetry run poe mypy
poetry run poe tests-unit
poetry run poe tests-integration   # needs Docker: it starts a throwaway Postgres
mise run web-check         # the frontend's checks
mise run web-e2e           # the frontend's browser tests, against mise run stack-up
```

Run the parts yourself instead of `mise run stack-up`. These tasks also publish each service's own port:

```sh
mise run db-up             # Postgres on localhost:5432; its data lives in a volume
poetry run poe db-create   # create the tables that are missing (safe to repeat)
mise run tts-up            # the speech service on localhost:8001, for audio
poetry run poe api         # the API on http://localhost:8000 (docs at /docs)
mise run web-dev           # the lesson player on http://localhost:3000
```

Or run everything in Docker with those ports published, and develop the web app against it:

```sh
mise run stack-up-debug
mise run web-dev
```

Start again with an empty database (for example after changing a table). This does the `db-up` and `db-create` steps itself:

```sh
mise run db-reset          # delete the volume, then start empty with the tables created
```

The Simplemma and Stanza lemmatisers are optional: `poetry install --with lemmatisers`.
