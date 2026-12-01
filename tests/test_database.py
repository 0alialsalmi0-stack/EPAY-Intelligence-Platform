
from sqlalchemy import create_engine, inspect
from sqlalchemy.pool import StaticPool

from app.core import database


def test_init_db_creates_evidence_table(monkeypatch):
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    monkeypatch.setattr(database, "engine", test_engine)

    try:
        database.init_db()

        table_names = inspect(test_engine).get_table_names()

        assert "evidence_records" in table_names
    finally:
        test_engine.dispose()


def test_init_db_can_run_more_than_once(monkeypatch):
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    monkeypatch.setattr(database, "engine", test_engine)

    try:
        database.init_db()
        database.init_db()

        table_names = inspect(test_engine).get_table_names()

        assert "evidence_records" in table_names
    finally:
        test_engine.dispose()
