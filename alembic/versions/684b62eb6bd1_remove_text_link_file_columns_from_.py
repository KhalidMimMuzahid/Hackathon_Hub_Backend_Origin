"""Remove text, link, file columns from submittals table

Revision ID: 684b62eb6bd1
Revises: 3e4ea6a0963b
Create Date: 2025-07-12 06:01:47.162652

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '684b62eb6bd1'
down_revision: Union[str, None] = '3e4ea6a0963b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Remove text, link, file columns from submittals table
    op.drop_column('submittals', 'text')
    op.drop_column('submittals', 'link')
    op.drop_column('submittals', 'file')
    op.drop_column('submittals', 'type')


def downgrade() -> None:
    # Add back text, link, file columns to submittals table
    op.add_column('submittals', sa.Column('text', sa.String(), nullable=True))
    op.add_column('submittals', sa.Column('link', sa.String(), nullable=True))
    op.add_column('submittals', sa.Column('file', sa.String(), nullable=True))
    op.add_column('submittals', sa.Column('type', sa.Enum('text', 'link', 'file', name='submittaltype'), nullable=False))
