import os
import sqlite3
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, event, inspect
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

ROOT = Path(__file__).resolve().parents[2]


@event.listens_for(Engine, "connect")
def _enable_sqlite_foreign_keys(connection, _record):
    if isinstance(connection, sqlite3.Connection):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


@pytest.fixture
def session(tmp_path, monkeypatch):
    database_url = os.getenv("TEST_DATABASE_URL")
    if database_url is None:
        database_url = f"sqlite:///{tmp_path / 'integration.db'}"

    monkeypatch.setenv("DATABASE_URL", database_url)
    config = Config(str(ROOT / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))

    if os.getenv("TEST_DATABASE_URL") is not None:
        engine = create_engine(database_url)
        try:
            if inspect(engine).has_table("alembic_version"):
                command.downgrade(config, "base")
        finally:
            engine.dispose()

    command.upgrade(config, "head")
    options = (
        {"connect_args": {"check_same_thread": False}} if database_url.startswith("sqlite") else {}
    )
    engine = create_engine(database_url, **options)
    factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = factory()

    try:
        yield db
    finally:
        db.close()
        engine.dispose()
        command.downgrade(config, "base")
