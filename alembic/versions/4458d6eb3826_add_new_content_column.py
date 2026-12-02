"""add new content column

Revision ID: 4458d6eb3826
Revises: d494b99ba6bc
Create Date: 2026-12-02 22:11:13.489580

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4458d6eb3826'
down_revision: Union[str, Sequence[str], None] = 'd494b99ba6bc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('posts',sa.Column('content',sa.String(),nullable=False))
    """Upgrade schema."""

    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('posts','content')
    pass
