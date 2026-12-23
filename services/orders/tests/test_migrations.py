"""Проверки схемы базы данных и миграций сервиса заказов."""

import pytest
import sqlalchemy as sa
from alembic.util.exc import CommandError
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from orders import migrate
from orders.db import Base
from orders.main import app
from orders.models import OrderModel


@pytest.fixture()
def database_url(tmp_path) -> str:
    return f"sqlite:///{tmp_path / 'orders.db'}"


def columns_metadata(database_url: str, table: str = "orders") -> dict[str, dict]:
    engine = sa.create_engine(database_url)
    try:
        with engine.connect() as connection:
            return {column["name"]: column for column in sa.inspect(connection).get_columns(table)}
    finally:
        engine.dispose()


def column_names(database_url: str, table: str = "orders") -> set[str]:
    return set(columns_metadata(database_url, table))


def test_startup_does_not_create_schema(monkeypatch: pytest.MonkeyPatch):
    def fail_on_create(*args, **kwargs):
        pytest.fail("Схема базы данных не должна создаваться при запуске приложения")

    monkeypatch.setattr(Base.metadata, "create_all", fail_on_create)

    with TestClient(app):
        pass


def test_upgrade_creates_schema_with_nullable_created_at(database_url: str):
    before, after = migrate.upgrade_database(database_url)

    assert (before, after) == (None, "0002")
    assert column_names(database_url) == {
        "id",
        "account_id",
        "item",
        "quantity",
        "created_at",
    }
    assert columns_metadata(database_url)["created_at"]["nullable"] is True


def test_repeated_upgrade_is_unchanged(database_url: str):
    migrate.upgrade_database(database_url)

    before, after = migrate.upgrade_database(database_url)

    assert (before, after) == ("0002", "0002")
    assert migrate.report_transition("migrated", before, after) == (
        "orders database unchanged at 0002"
    )


def test_upgrade_adopts_existing_unversioned_table_and_keeps_rows(database_url: str):
    engine = sa.create_engine(database_url)
    try:
        with engine.begin() as connection:
            connection.execute(
                sa.text(
                    "CREATE TABLE orders ("
                    "id INTEGER NOT NULL PRIMARY KEY, "
                    "account_id INTEGER NOT NULL, "
                    "item VARCHAR NOT NULL, "
                    "quantity INTEGER NOT NULL)"
                )
            )
            connection.execute(
                sa.text(
                    "INSERT INTO orders (account_id, item, quantity) VALUES (1, 'Кофемолка', 2)"
                )
            )
    finally:
        engine.dispose()

    before, after = migrate.upgrade_database(database_url)

    assert (before, after) == (None, "0002")
    engine = sa.create_engine(database_url)
    try:
        with engine.connect() as connection:
            row = connection.execute(
                sa.text("SELECT account_id, item, quantity, created_at FROM orders")
            ).one()
    finally:
        engine.dispose()
    assert tuple(row) == (1, "Кофемолка", 2, None)


def test_schema_works_with_previous_application_version(database_url: str):
    migrate.upgrade_database(database_url)
    engine = sa.create_engine(database_url)
    try:
        with engine.begin() as connection:
            connection.execute(
                sa.text(
                    "INSERT INTO orders (account_id, item, quantity) VALUES (1, 'Кофемолка', 2)"
                )
            )
        with Session(engine) as session:
            order = OrderModel(account_id=1, item="Чайник", quantity=1)
            session.add(order)
            session.commit()
            session.refresh(order)
            assert order.created_at is not None
    finally:
        engine.dispose()


def test_downgrade_removes_new_column_and_keeps_rows_compatible(database_url: str):
    migrate.upgrade_database(database_url)
    engine = sa.create_engine(database_url)
    try:
        with engine.begin() as connection:
            connection.execute(
                sa.text(
                    "INSERT INTO orders (account_id, item, quantity) VALUES (1, 'Кофемолка', 2)"
                )
            )
    finally:
        engine.dispose()

    before, after = migrate.downgrade_database(database_url, "-1")

    assert (before, after) == ("0002", "0001")
    assert column_names(database_url) == {"id", "account_id", "item", "quantity"}
    engine = sa.create_engine(database_url)
    try:
        with engine.begin() as connection:
            connection.execute(
                sa.text("INSERT INTO orders (account_id, item, quantity) VALUES (1, 'Чайник', 1)")
            )
            count = connection.execute(sa.text("SELECT count(*) FROM orders")).scalar_one()
    finally:
        engine.dispose()
    assert count == 2


def test_upgrade_after_downgrade_restores_column(database_url: str):
    migrate.upgrade_database(database_url)
    migrate.downgrade_database(database_url, "-1")

    before, after = migrate.upgrade_database(database_url)

    assert (before, after) == ("0001", "0002")
    assert "created_at" in column_names(database_url)


def test_incompatible_existing_table_is_rejected(database_url: str):
    engine = sa.create_engine(database_url)
    try:
        with engine.begin() as connection:
            connection.execute(sa.text("CREATE TABLE orders (id INTEGER PRIMARY KEY)"))
    finally:
        engine.dispose()

    with pytest.raises(RuntimeError, match="отсутствуют столбцы account_id, item, quantity"):
        migrate.upgrade_database(database_url)


def test_cli_reports_changes_and_unchanged_state(
    database_url: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
):
    monkeypatch.setenv("DATABASE_URL", database_url)

    assert migrate.main(["upgrade"]) == 0
    assert capsys.readouterr().out.strip() == "orders database migrated: base -> 0002"

    assert migrate.main(["upgrade"]) == 0
    assert capsys.readouterr().out.strip() == "orders database unchanged at 0002"

    assert migrate.main(["current"]) == 0
    assert capsys.readouterr().out.strip() == "orders database revision: 0002"

    assert migrate.main(["downgrade", "-1"]) == 0
    assert capsys.readouterr().out.strip() == "orders database downgraded: 0002 -> 0001"


def test_upgrade_rejects_unknown_revision(database_url: str):
    with pytest.raises(CommandError):
        migrate.upgrade_database(database_url, "9999")
