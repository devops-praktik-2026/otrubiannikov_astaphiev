"""Создание базовой таблицы заказов.

Идентификатор: 0001
Предыдущая миграция: нет
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

LEGACY_COLUMNS = {"id", "account_id", "item", "quantity"}


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table("orders"):
        existing_columns = {column["name"] for column in inspector.get_columns("orders")}
        missing_columns = LEGACY_COLUMNS - existing_columns
        if missing_columns:
            raise RuntimeError(
                "Существующая таблица orders несовместима: отсутствуют столбцы "
                + ", ".join(sorted(missing_columns))
            )
        return

    op.create_table(
        "orders",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("account_id", sa.Integer(), nullable=False),
        sa.Column("item", sa.String(), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("orders")
