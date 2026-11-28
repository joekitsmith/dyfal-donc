import pytest
from sqlalchemy.orm import Session

from persistence.database import UnitOfWork, create_database_engine
from persistence.database.errors import DatabaseUnavailableError


class TestPing:
    def test_reports_a_database_that_refuses_the_connection(self) -> None:
        engine = create_database_engine("postgresql+psycopg://nobody@127.0.0.1:1/db")

        with Session(engine) as database_session:
            with pytest.raises(
                DatabaseUnavailableError, match="The database is unavailable"
            ):
                UnitOfWork(database_session).ping()

        engine.dispose()
