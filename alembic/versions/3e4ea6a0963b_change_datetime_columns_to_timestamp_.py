"""Change datetime columns to TIMESTAMP WITH TIME ZONE in arrangements

Revision ID: 3e4ea6a0963b
Revises: 04c91c9b5451
Create Date: 2025-07-07 12:09:52.750500

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3e4ea6a0963b'
down_revision: Union[str, None] = '04c91c9b5451'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade():
    op.alter_column('arrangements', 'eventStartsOn',
        type_='TIMESTAMP WITH TIME ZONE',
        existing_type='TIMESTAMP WITHOUT TIME ZONE'
    )
    op.alter_column('arrangements', 'eventEndsOn',
        type_='TIMESTAMP WITH TIME ZONE',
        existing_type='TIMESTAMP WITHOUT TIME ZONE'
    )
    op.alter_column('arrangements', 'publishedOn',
        type_='TIMESTAMP WITH TIME ZONE',
        existing_type='TIMESTAMP WITHOUT TIME ZONE'
    )
    op.alter_column('arrangements', 'expiredOn',
        type_='TIMESTAMP WITH TIME ZONE',
        existing_type='TIMESTAMP WITHOUT TIME ZONE'
    )


def downgrade():
    op.alter_column('arrangements', 'eventStartsOn',
        type_='TIMESTAMP WITHOUT TIME ZONE',
        existing_type='TIMESTAMP WITH TIME ZONE'
    )
    op.alter_column('arrangements', 'eventEndsOn',
        type_='TIMESTAMP WITHOUT TIME ZONE',
        existing_type='TIMESTAMP WITH TIME ZONE'
    )
    op.alter_column('arrangements', 'publishedOn',
        type_='TIMESTAMP WITHOUT TIME ZONE',
        existing_type='TIMESTAMP WITH TIME ZONE'
    )
    op.alter_column('arrangements', 'expiredOn',
        type_='TIMESTAMP WITHOUT TIME ZONE',
        existing_type='TIMESTAMP WITH TIME ZONE'
    )