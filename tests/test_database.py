
from sqlalchemy import create_engine, inspect
from sqlalchemy.pool import StaticPool

from app.core import database


def create_test_engine():
    return create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )


def test_init_db_creates_all_required_tables(monkeypatch):
    test_engine = create_test_engine()
    monkeypatch.setattr(database, "engine", test_engine)

    try:
        database.init_db()

        table_names = set(
            inspect(test_engine).get_table_names()
        )

        assert "evidence_records" in table_names
        assert "groundwater_assessments" in table_names

    finally:
        test_engine.dispose()


def test_init_db_can_run_more_than_once(monkeypatch):
    test_engine = create_test_engine()
    monkeypatch.setattr(database, "engine", test_engine)

    try:
        database.init_db()
        database.init_db()

        table_names = set(
            inspect(test_engine).get_table_names()
        )

        assert "evidence_records" in table_names
        assert "groundwater_assessments" in table_names

    finally:
        test_engine.dispose()

