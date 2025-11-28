"""A module containing global database config and session."""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from settings import SETTINGS
from sqlmodel import Session, create_engine

DEFAULT_POOL_SIZE = 20

DB_ENGINE = create_engine(SETTINGS.get_postgres_dsn(), pool_size=DEFAULT_POOL_SIZE)


def get_db() -> Generator[Session, None, None]:
    """A session generator that opens a new session to the database via the global database engine.

    :return: Generator for a session
    """
    with Session(DB_ENGINE) as session:
        yield session


DB_SESSION = Annotated[Session, Depends(get_db)]
