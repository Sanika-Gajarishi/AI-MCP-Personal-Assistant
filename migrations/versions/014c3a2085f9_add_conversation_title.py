"""add conversation title

Revision ID: 014c3a2085f9
Revises: 2a6d4ecb6320
Create Date: 2026-12-04 15:59:34.293956

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '014c3a2085f9'
down_revision: Union[str, Sequence[str], None] = '2a6d4ecb6320'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'conversations',
        sa.Column(
            'title',
            sa.String(length=200),
            nullable=False,
            server_default='New Chat'
        )
    )


def downgrade() -> None:
    op.drop_column('conversations', 'title')