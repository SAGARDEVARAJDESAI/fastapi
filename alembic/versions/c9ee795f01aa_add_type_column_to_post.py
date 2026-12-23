"""add type column to post

Revision ID: c9ee795f01aa
Revises: 09f407cb2ba3
Create Date: 2026-12-23 18:49:59.824468

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c9ee795f01aa'
down_revision: Union[str, Sequence[str], None] = '09f407cb2ba3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('posts',sa.Column('type',sa.String(),nullable=False,server_default='normal'))
    """Upgrade schema."""
    pass


def downgrade() -> None:
    op.drop_column('posts','type')
    """Downgrade schema."""
    pass
