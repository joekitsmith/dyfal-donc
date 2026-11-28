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
    poetry install --only tts --no-root
RUN .venv/bin/python -m pip uninstall --yes pip


# The voices, pinned to an exact revision and checked against their SHA-256
FROM scratch AS models

ADD --chmod=644 --checksum=sha256:13511d46f195733c36f5e443be34c0c0dcaf3f43c7e0f8ecd9a1808107e44ac9 https://huggingface.co/techiaith/cy_GB-bu_tts/resolve/34a3def7d656f3c73f747fbe32faf4cc09de5a0c/cy_GB-bu_tts.onnx /models/
ADD --chmod=644 --checksum=sha256:d1983d55c964d4733ed01bd35a48f1d8b7996b66e5ec1309b70c73db7b4c3c65 https://huggingface.co/techiaith/cy_GB-bu_tts/resolve/34a3def7d656f3c73f747fbe32faf4cc09de5a0c/cy_GB-bu_tts.onnx.json /models/
ADD --chmod=644 --checksum=sha256:0a309668932205e762801f1efc2736cd4b0120329622adf62be09e56339d3330 https://huggingface.co/rhasspy/piper-voices/resolve/6b9cfaacb4fb2e02a9621227e3c1a48bec9710c3/en/en_GB/alan/medium/en_GB-alan-medium.onnx /models/
ADD --chmod=644 --checksum=sha256:c0f0d124e5895c00e7c03b35dcc8287f319a6998a365b182deb5c8e752ee8c1e https://huggingface.co/rhasspy/piper-voices/resolve/6b9cfaacb4fb2e02a9621227e3c1a48bec9710c3/en/en_GB/alan/medium/en_GB-alan-medium.onnx.json /models/


FROM python:3.14.10-slim-trixie

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    # Stops onnxruntime connecting to Microsoft's telemetry service
    ORT_DISABLE_TELEMETRY=1 \
    PATH=/app/.venv/bin:$PATH \
    PYTHONPATH=/app/backend

RUN python -m pip uninstall --yes pip \
    && groupadd --gid 10001 dyfal \
    && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin dyfal

WORKDIR /app

COPY --from=build /app/.venv .venv
COPY --from=models /models /models
COPY backend/tts backend/tts

USER 10001:10001

EXPOSE 8001
CMD ["uvicorn", "tts.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8001"]
