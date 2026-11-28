# syntax=docker/dockerfile:1
FROM python:3.14.10-slim-trixie AS build

ARG POETRY_VERSION=2.5.2

ENV POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_NO_INTERACTION=1

WORKDIR /app

RUN --mount=type=cache,target=/root/.cache/pip \
    pip install poetry==${POETRY_VERSION}

COPY pyproject.toml poetry.lock ./
RUN --mount=type=cache,target=/root/.cache/pypoetry \
    poetry install --only main --no-root
RUN .venv/bin/python -m pip uninstall --yes pip


FROM python:3.14.10-slim-trixie

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH=/app/.venv/bin:$PATH \
    PYTHONPATH=/app/core:/app/backend

RUN python -m pip uninstall --yes pip \
    && groupadd --gid 10001 dyfal \
    && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin dyfal

WORKDIR /app

COPY --from=build /app/.venv .venv
COPY core core
COPY backend/api backend/api
COPY backend/persistence backend/persistence
COPY curriculum curriculum

USER 10001:10001

EXPOSE 8000
CMD ["uvicorn", "api.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
