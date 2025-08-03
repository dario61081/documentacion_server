"""Add webhook fields to GitRepository

Revision ID: add_webhook_fields
Revises: 
Create Date: 2024-01-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from datetime import datetime

# revision identifiers, used by Alembic.
revision = 'add_webhook_fields'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    """Add webhook configuration fields to git_repositories table"""
    
    # Add webhook_activo column
    op.add_column('git_repositories', 
                  sa.Column('webhook_activo', sa.Boolean(), nullable=True, default=False))
    
    # Add fecha_ultimo_webhook column
    op.add_column('git_repositories', 
                  sa.Column('fecha_ultimo_webhook', sa.DateTime(), nullable=True))
    
    # Set default values for existing records
    connection = op.get_bind()
    connection.execute(
        "UPDATE git_repositories SET webhook_activo = 0 WHERE webhook_activo IS NULL"
    )
    
    # Make webhook_activo not nullable after setting defaults
    op.alter_column('git_repositories', 'webhook_activo', nullable=False)

def downgrade():
    """Remove webhook configuration fields from git_repositories table"""
    
    # Remove the added columns
    op.drop_column('git_repositories', 'fecha_ultimo_webhook')
    op.drop_column('git_repositories', 'webhook_activo')