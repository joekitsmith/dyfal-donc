from fastapi.testclient import TestClient

from api.app import create_app
from api.settings import DEFAULT_CURRICULUM_DIRECTORY, Settings
from persistence.database import DatabaseSettings


class TestReady:
    def test_is_ready_when_the_database_answers(self, client: TestClient) -> None:
        response = client.get("/ready")

        assert response.status_code == 200
        assert response.json() == {"status": "ready"}

    def test_is_not_ready_when_the_database_cannot_be_reached(self) -> None:
        app = create_app(
            Settings(
                curriculum_directory=DEFAULT_CURRICULUM_DIRECTORY,
                database=DatabaseSettings(
                    url="postgresql+psycopg://nobody@127.0.0.1:1/db"
                ),
            )
        )

        with TestClient(app) as unreachable:
            ready = unreachable.get("/ready")
            health = unreachable.get("/health")

        assert ready.status_code == 503
        assert ready.json() == {"detail": "The database is unavailable"}
        assert health.status_code == 200
