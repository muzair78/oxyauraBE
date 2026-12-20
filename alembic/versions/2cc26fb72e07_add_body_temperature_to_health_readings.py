"""add body temperature to health readings

Revision ID: 2cc26fb72e07
Revises: 685749a0649a
Create Date: 2026-12-20 22:40:19.189327

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2cc26fb72e07'
down_revision: Union[str, Sequence[str], None] = '685749a0649a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "health_readings",
        sa.Column("body_temperature_c", sa.Numeric(4, 1), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("health_readings", "body_temperature_c")
