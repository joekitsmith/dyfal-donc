from pathlib import Path

from fastapi.testclient import TestClient

from api.app import create_app
from api.dependencies import get_unit_of_work
from api.settings import Settings
from persistence.database import DatabaseSettings, UnitOfWork


class TestHealth:
    def test_reports_ok(self, client: TestClient) -> None:
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    def test_does_not_touch_the_database(
        self, unreachable_unit_of_work: UnitOfWork, curriculum_directory: Path
    ) -> None:
        with serving(curriculum_directory, unreachable_unit_of_work) as client:
            assert client.get("/health").status_code == 200


class TestReady:
    def test_reports_ready_when_the_database_answers(
        self, reachable_unit_of_work: UnitOfWork, curriculum_directory: Path
    ) -> None:
        with serving(curriculum_directory, reachable_unit_of_work) as client:
            response = client.get("/ready")

        assert response.status_code == 200
        assert response.json() == {"status": "ready"}

    def test_reports_unavailable_when_the_database_does_not(
        self, unreachable_unit_of_work: UnitOfWork, curriculum_directory: Path
    ) -> None:
        with serving(curriculum_directory, unreachable_unit_of_work) as client:
            response = client.get("/ready")

        assert response.status_code == 503
        assert response.json() == {"detail": "The database is unavailable"}


def serving(curriculum_directory: Path, unit_of_work: UnitOfWork) -> TestClient:
    """The app with every request given this unit of work, in place of a database."""
    app = create_app(
        Settings(
            curriculum_directory=curriculum_directory,
            database=DatabaseSettings(url="postgresql+psycopg://test@unreachable/db"),
        )
    )
    app.dependency_overrides[get_unit_of_work] = lambda: unit_of_work
    return TestClient(app)
