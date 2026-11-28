from collections.abc import Iterator
from pathlib import Path

import httpx2
import pytest
from fastapi import FastAPI, Response
from fastapi.testclient import TestClient

from api.app import create_app
from api.security_headers import (
    CONTENT_SECURITY_POLICY,
    SECURITY_HEADERS,
    SecurityHeadersMiddleware,
)
from api.settings import Settings
from persistence.database import DatabaseSettings

HEADER_NAMES = (
    "Content-Security-Policy",
    *(name for name, _ in SECURITY_HEADERS),
)


def assert_each_header_once(response: httpx2.Response) -> None:
    for name in HEADER_NAMES:
        assert len(response.headers.get_list(name)) == 1, name


class TestPolicy:
    def test_denies_everything_a_json_response_could_load_or_be_framed_by(self) -> None:
        assert CONTENT_SECURITY_POLICY == "default-src 'none'; frame-ancestors 'none'"

    def test_matches_the_headers_the_web_app_sends(self) -> None:
        assert dict(SECURITY_HEADERS) == {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Referrer-Policy": "same-origin",
            "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
        }

    def test_leaves_out_strict_transport_security(self) -> None:
        assert "Strict-Transport-Security" not in HEADER_NAMES


class TestApp:
    def test_json_responses_carry_every_header_once(self, client: TestClient) -> None:
        response = client.get("/health")

        assert_each_header_once(response)
        assert response.headers["content-security-policy"] == CONTENT_SECURITY_POLICY
        assert response.headers["x-content-type-options"] == "nosniff"
        assert response.headers["x-frame-options"] == "DENY"
        assert response.headers["referrer-policy"] == "same-origin"
        assert (
            response.headers["permissions-policy"]
            == "camera=(), microphone=(), geolocation=()"
        )

    @pytest.mark.parametrize(
        ("path", "status_code"),
        [("/nonsense", 404), ("/me", 401)],
    )
    def test_error_responses_carry_them_too(
        self, client: TestClient, path: str, status_code: int
    ) -> None:
        response = client.get(path)

        assert response.status_code == status_code
        assert_each_header_once(response)

    def test_audio_carries_them(self, audio_client: TestClient) -> None:
        response = audio_client.get("/exercises/i-can-go/audio/welsh/standard")

        assert response.headers["content-type"] == "audio/wav"
        assert_each_header_once(response)

    @pytest.mark.parametrize("path", ["/docs", "/redoc", "/openapi.json"])
    def test_the_docs_are_not_served_by_default(
        self, client: TestClient, path: str
    ) -> None:
        response = client.get(path)

        assert response.status_code == 404
        assert_each_header_once(response)


class TestDocsEnabled:
    @pytest.fixture
    def docs_client(self, curriculum_directory: Path) -> Iterator[TestClient]:
        app = create_app(
            Settings(
                docs_enabled=True,
                curriculum_directory=curriculum_directory,
                database=DatabaseSettings(
                    url="postgresql+psycopg://test@unreachable/db"
                ),
            )
        )
        with TestClient(app) as test_client:
            yield test_client

    def test_the_interactive_docs_are_served(self, docs_client: TestClient) -> None:
        for path in ("/docs", "/redoc", "/openapi.json"):
            assert docs_client.get(path).status_code == 200, path

    def test_html_has_no_content_security_policy(self, docs_client: TestClient) -> None:
        response = docs_client.get("/docs")

        assert response.headers["content-type"].startswith("text/html")
        assert "content-security-policy" not in response.headers
        assert response.headers["x-frame-options"] == "DENY"

    def test_json_still_has_it(self, docs_client: TestClient) -> None:
        response = docs_client.get("/openapi.json")

        assert response.headers["content-security-policy"] == CONTENT_SECURITY_POLICY


class TestMiddleware:
    def test_replaces_a_header_the_route_already_set(self) -> None:
        app = FastAPI()
        app.add_middleware(SecurityHeadersMiddleware)

        @app.get("/own-headers")
        def own_headers() -> Response:
            return Response(
                headers={
                    "X-Frame-Options": "SAMEORIGIN",
                    "Content-Security-Policy": "default-src *",
                }
            )

        response = TestClient(app).get("/own-headers")

        assert response.headers.get_list("x-frame-options") == ["DENY"]
        assert response.headers.get_list("content-security-policy") == [
            CONTENT_SECURITY_POLICY
        ]
