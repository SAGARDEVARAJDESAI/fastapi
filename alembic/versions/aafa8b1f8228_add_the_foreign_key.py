"""add the foreign_key

Revision ID: aafa8b1f8228
Revises: b5d50cbd2e32
Create Date: 2026-12-02 23:38:31.663459

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'aafa8b1f8228'
down_revision: Union[str, Sequence[str], None] = 'b5d50cbd2e32'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('posts',sa.Column('owner_id',sa.Integer(),nullable=False))
    op.create_foreign_key('post_users_fk',source_table='posts',referent_table='users',local_cols=['owner_id'],remote_cols=['id'],ondelete='CASCADE')
    pass


def downgrade() -> None:
    op.drop_column('posts','owner_id')
    op.drop_constraint('post_users_fk',table_name='posts')
    """Downgrade schema."""
    pass
