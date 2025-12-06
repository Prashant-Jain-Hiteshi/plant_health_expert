"""Add alert management tables

Revision ID: alert_mgmt_001
Revises: 51cf5c16dd9b
Create Date: 2025-10-23 18:38:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'alert_mgmt_001'
down_revision = 'f12a71303ab4'
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # Ensure environmental_factors exists for FK
    if not insp.has_table('environmental_factors'):
        op.create_table(
            'environmental_factors',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.PrimaryKeyConstraint('id')
        )

    # Create alert_thresholds table
    op.create_table('alert_thresholds',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('environmental_factor_id', sa.Integer(), nullable=True),
        sa.Column('threshold_type', sa.String(length=100), nullable=False),
        sa.Column('min_value', sa.DECIMAL(10, 2), nullable=True),
        sa.Column('max_value', sa.DECIMAL(10, 2), nullable=True),
        sa.Column('severity', sa.String(length=50), nullable=False),
        sa.Column('notification_message', sa.String(length=500), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, default=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('tenant_id', sa.String(length=36), nullable=False),
        sa.ForeignKeyConstraint(['environmental_factor_id'], ['environmental_factors.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for alert_thresholds
    op.create_index('idx_alert_thresholds_factor', 'alert_thresholds', ['environmental_factor_id'])
    op.create_index('idx_alert_thresholds_tenant', 'alert_thresholds', ['tenant_id'])
    op.create_index('idx_alert_thresholds_type', 'alert_thresholds', ['threshold_type'])
    op.create_index('idx_alert_thresholds_severity', 'alert_thresholds', ['severity'])
    op.create_index('idx_alert_thresholds_active', 'alert_thresholds', ['is_active'])
    op.create_index(op.f('ix_alert_thresholds_id'), 'alert_thresholds', ['id'])

    # Create generated_alerts table
    op.create_table('generated_alerts',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('alert_threshold_id', sa.Integer(), nullable=True),
        sa.Column('acknowledged_by', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('alert_type', sa.String(length=100), nullable=False),
        sa.Column('severity', sa.String(length=50), nullable=False),
        sa.Column('message', sa.String(length=1000), nullable=False),
        sa.Column('related_entity_type', sa.String(length=100), nullable=True),
        sa.Column('related_entity_id', sa.Integer(), nullable=True),
        sa.Column('triggered_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False, default='open'),
        sa.Column('acknowledged_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('resolved_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('notes', sa.String(length=2000), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('tenant_id', sa.String(length=36), nullable=False),
        sa.ForeignKeyConstraint(['alert_threshold_id'], ['alert_thresholds.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['acknowledged_by'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for generated_alerts
    op.create_index('idx_generated_alerts_threshold', 'generated_alerts', ['alert_threshold_id'])
    op.create_index('idx_generated_alerts_status', 'generated_alerts', ['status'])
    op.create_index('idx_generated_alerts_triggered', 'generated_alerts', ['triggered_at'])
    op.create_index('idx_generated_alerts_acknowledged_by', 'generated_alerts', ['acknowledged_by'])
    op.create_index('idx_generated_alerts_tenant', 'generated_alerts', ['tenant_id'])
    op.create_index('idx_generated_alerts_severity', 'generated_alerts', ['severity'])
    op.create_index('idx_generated_alerts_type', 'generated_alerts', ['alert_type'])
    op.create_index(op.f('ix_generated_alerts_id'), 'generated_alerts', ['id'])


def downgrade():
    # Drop generated_alerts table and indexes
    op.drop_index(op.f('ix_generated_alerts_id'), table_name='generated_alerts')
    op.drop_index('idx_generated_alerts_type', table_name='generated_alerts')
    op.drop_index('idx_generated_alerts_severity', table_name='generated_alerts')
    op.drop_index('idx_generated_alerts_tenant', table_name='generated_alerts')
    op.drop_index('idx_generated_alerts_acknowledged_by', table_name='generated_alerts')
    op.drop_index('idx_generated_alerts_triggered', table_name='generated_alerts')
    op.drop_index('idx_generated_alerts_status', table_name='generated_alerts')
    op.drop_index('idx_generated_alerts_threshold', table_name='generated_alerts')
    op.drop_table('generated_alerts')
    
    # Drop alert_thresholds table and indexes
    op.drop_index(op.f('ix_alert_thresholds_id'), table_name='alert_thresholds')
    op.drop_index('idx_alert_thresholds_active', table_name='alert_thresholds')
    op.drop_index('idx_alert_thresholds_severity', table_name='alert_thresholds')
    op.drop_index('idx_alert_thresholds_type', table_name='alert_thresholds')
    op.drop_index('idx_alert_thresholds_tenant', table_name='alert_thresholds')
    op.drop_index('idx_alert_thresholds_factor', table_name='alert_thresholds')
    op.drop_table('alert_thresholds')
