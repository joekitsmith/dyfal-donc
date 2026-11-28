from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker


CONNECT_TIMEOUT_SECONDS = 3


def create_database_engine(url: str) -> Engine:
    """An engine for the database. It connects when first used, and gives up after a few seconds."""
    return create_engine(
        url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": CONNECT_TIMEOUT_SECONDS},
    )


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(engine, expire_on_commit=False)
