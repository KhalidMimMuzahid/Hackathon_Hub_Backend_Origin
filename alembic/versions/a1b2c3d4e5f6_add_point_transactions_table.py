"""Add PointTransaction table and relationships

Revision ID: a1b2c3d4e5f6
Revises: 973cd6f925f3
Create Date: 2025-07-17 17:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, None] = '973cd6f925f3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create the TransactionType enum
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE transactiontype AS ENUM (
                'module_completion',
                'project_completion', 
                'bonus_award',
                'penalty_deduction',
                'manual_adjustment'
            );
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    # Create pointTransactions table
    op.create_table('pointTransactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('points', sa.Integer(), nullable=False),
        sa.Column('transactionType', sa.Enum('module_completion', 'project_completion', 'bonus_award', 'penalty_deduction', 'manual_adjustment', name='transactiontype'), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('solverUserId', sa.Integer(), nullable=False),
        sa.Column('judgeUserId', sa.Integer(), nullable=True),
        sa.Column('moduleId', sa.Integer(), nullable=True),
        sa.Column('projectId', sa.Integer(), nullable=True),
        sa.Column('submissionForModuleId', sa.Integer(), nullable=True),
        sa.Column('createdAt', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updatedAt', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['judgeUserId'], ['users.id'], ),
        sa.ForeignKeyConstraint(['moduleId'], ['modules.id'], ),
        sa.ForeignKeyConstraint(['projectId'], ['projects.id'], ),
        sa.ForeignKeyConstraint(['solverUserId'], ['users.id'], ),
        sa.ForeignKeyConstraint(['submissionForModuleId'], ['submissionForModules.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for better query performance
    op.create_index('ix_pointTransactions_id', 'pointTransactions', ['id'])
    op.create_index('ix_pointTransactions_solverUserId', 'pointTransactions', ['solverUserId'])
    op.create_index('ix_pointTransactions_judgeUserId', 'pointTransactions', ['judgeUserId'])
    op.create_index('ix_pointTransactions_moduleId', 'pointTransactions', ['moduleId'])
    op.create_index('ix_pointTransactions_projectId', 'pointTransactions', ['projectId'])
    op.create_index('ix_pointTransactions_submissionForModuleId', 'pointTransactions', ['submissionForModuleId'])
    op.create_index('ix_pointTransactions_createdAt', 'pointTransactions', ['createdAt'])


def downgrade() -> None:
    # Drop indexes
    op.drop_index('ix_pointTransactions_createdAt', table_name='pointTransactions')
    op.drop_index('ix_pointTransactions_submissionForModuleId', table_name='pointTransactions')
    op.drop_index('ix_pointTransactions_projectId', table_name='pointTransactions')
    op.drop_index('ix_pointTransactions_moduleId', table_name='pointTransactions')
    op.drop_index('ix_pointTransactions_judgeUserId', table_name='pointTransactions')
    op.drop_index('ix_pointTransactions_solverUserId', table_name='pointTransactions')
    op.drop_index('ix_pointTransactions_id', table_name='pointTransactions')
    
    # Drop table
    op.drop_table('pointTransactions')
    
    # Drop enum type
    op.execute("DROP TYPE IF EXISTS transactiontype")
