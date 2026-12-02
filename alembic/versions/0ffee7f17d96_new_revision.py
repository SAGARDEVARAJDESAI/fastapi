"""new revision

Revision ID: 0ffee7f17d96
Revises: aafa8b1f8228
Create Date: 2026-12-02 23:43:19.867800

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0ffee7f17d96'
down_revision: Union[str, Sequence[str], None] = 'aafa8b1f8228'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('posts',sa.Column('published',sa.Boolean(),nullable=False,server_default='False'))
    op.add_column('posts',sa.Column('created_at',sa.TIMESTAMP(timezone=True),nullable=False,server_default=sa.text('now()')))
    """Upgrade schema."""
    pass


def downgrade() -> None:
    op.drop_column('posts','published')
    op.drop_column('posts','created_at')
    """Downgrade schema."""
    pass
