from typing import NoReturn

import psycopg
import pytest
from sqlalchemy.exc import OperationalError

from persistence.database import session
from persistence.database.session import create_database_engine, create_session_factory


class TestSession:
    def test_creating_an_engine_does_not_connect(self) -> None:
        engine = create_database_engine("postgresql+psycopg://nobody@unreachable/db")

        assert engine.url.host == "unreachable"

    def test_sessions_keep_their_objects_after_commit(self) -> None:
        engine = create_database_engine("postgresql+psycopg://nobody@unreachable/db")

        factory = create_session_factory(engine)

        assert factory.kw["expire_on_commit"] is False

    def test_asks_the_driver_to_give_up_on_a_database_that_never_answers(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        connections: list[dict[str, object]] = []

        def refuse(*_args: object, **kwargs: object) -> NoReturn:
            connections.append(kwargs)
            raise psycopg.OperationalError("connection refused")

        monkeypatch.setattr(psycopg, "connect", refuse)
        engine = create_database_engine("postgresql+psycopg://nobody@db.example/db")

        with pytest.raises(OperationalError, match="connection refused"):
            engine.connect()

        assert connections[0]["connect_timeout"] == session.CONNECT_TIMEOUT_SECONDS
