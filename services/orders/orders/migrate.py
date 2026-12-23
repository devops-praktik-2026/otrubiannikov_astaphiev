"""Управление структурой базы данных сервиса заказов.

Запуск из установленного пакета:

    python -m orders.migrate upgrade
    python -m orders.migrate current
    python -m orders.migrate downgrade -1
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

import sqlalchemy as sa
from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext

from orders.config import Settings

MIGRATIONS_DIRECTORY = Path(__file__).with_name("migrations")


def build_config(database_url: str) -> Config:
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIRECTORY))
    config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
    return config


def get_current_revision(database_url: str) -> str | None:
    engine = sa.create_engine(database_url)
    try:
        with engine.connect() as connection:
            return MigrationContext.configure(connection).get_current_revision()
    finally:
        engine.dispose()


def upgrade_database(database_url: str, revision: str = "head") -> tuple[str | None, str | None]:
    before = get_current_revision(database_url)
    command.upgrade(build_config(database_url), revision)
    return before, get_current_revision(database_url)


def downgrade_database(database_url: str, revision: str = "-1") -> tuple[str | None, str | None]:
    before = get_current_revision(database_url)
    command.downgrade(build_config(database_url), revision)
    return before, get_current_revision(database_url)


def report_transition(action: str, before: str | None, after: str | None) -> str:
    before_name = before or "base"
    after_name = after or "base"
    if before == after:
        return f"orders database unchanged at {after_name}"
    return f"orders database {action}: {before_name} -> {after_name}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m orders.migrate",
        description="Применение и откат миграций базы данных сервиса заказов.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    upgrade_parser = subparsers.add_parser("upgrade", help="Применить миграции до версии")
    upgrade_parser.add_argument("revision", nargs="?", default="head")

    downgrade_parser = subparsers.add_parser("downgrade", help="Откатить миграции до версии")
    downgrade_parser.add_argument("revision", nargs="?", default="-1")

    subparsers.add_parser("current", help="Показать текущую ревизию схемы")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    database_url = Settings().database_url

    if args.command == "current":
        print(f"orders database revision: {get_current_revision(database_url) or 'base'}")
        return 0
    if args.command == "upgrade":
        before, after = upgrade_database(database_url, args.revision)
        print(report_transition("migrated", before, after))
        return 0
    before, after = downgrade_database(database_url, args.revision)
    print(report_transition("downgraded", before, after))
    return 0


if __name__ == "__main__":
    sys.exit(main())
