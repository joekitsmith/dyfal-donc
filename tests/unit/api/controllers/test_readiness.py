import pytest

from api.controllers import check_readiness
from persistence.database import UnitOfWork
from persistence.database.errors import DatabaseUnavailableError


class TestCheckReadiness:
    def test_is_ready_when_the_database_answers(
        self, reachable_unit_of_work: UnitOfWork
    ) -> None:
        response = check_readiness(reachable_unit_of_work)

        assert response.status == "ready"

    def test_lets_the_databases_error_through_when_it_does_not(
        self, unreachable_unit_of_work: UnitOfWork
    ) -> None:
        with pytest.raises(
            DatabaseUnavailableError, match="The database is unavailable"
        ):
            check_readiness(unreachable_unit_of_work)
