"""initial schema

Revision ID: 001
Revises:
Create Date: 2024-01-01 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'users',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'projects',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('ga4_property_id', sa.String(50), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index('idx_projects_user_id', 'projects', ['user_id'])

    op.create_table(
        'uploads',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('project_id', sa.String(36), sa.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False),
        sa.Column('csv_type', sa.String(20), nullable=False),
        sa.Column('filename', sa.String(500), nullable=False),
        sa.Column('storage_path', sa.String(1000), nullable=True),
        sa.Column('status', sa.String(20), nullable=False, server_default='pending'),
        sa.Column('period_start', sa.Date(), nullable=True),
        sa.Column('period_end', sa.Date(), nullable=True),
        sa.Column('row_count', sa.Integer(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('uploaded_by', sa.String(36), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index('idx_uploads_project_id', 'uploads', ['project_id'])

    op.create_table(
        'upload_errors',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('upload_id', sa.String(36), sa.ForeignKey('uploads.id', ondelete='CASCADE'), nullable=False),
        sa.Column('row_number', sa.Integer(), nullable=True),
        sa.Column('column_name', sa.String(100), nullable=True),
        sa.Column('error_code', sa.String(50), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('raw_value', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'daily_summary_metrics',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('project_id', sa.String(36), sa.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False),
        sa.Column('upload_id', sa.String(36), sa.ForeignKey('uploads.id', ondelete='CASCADE'), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('sessions', sa.Integer(), nullable=True),
        sa.Column('users', sa.Integer(), nullable=True),
        sa.Column('new_users', sa.Integer(), nullable=True),
        sa.Column('pageviews', sa.Integer(), nullable=True),
        sa.Column('bounce_rate', sa.Numeric(5, 4), nullable=True),
        sa.Column('avg_session_duration_sec', sa.Numeric(10, 2), nullable=True),
        sa.Column('conversions', sa.Integer(), nullable=True),
        sa.Column('conversion_rate', sa.Numeric(5, 4), nullable=True),
        sa.Column('revenue', sa.Numeric(15, 2), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint('project_id', 'date', name='uq_dsm_project_date'),
    )
    op.create_index('idx_dsm_project_date', 'daily_summary_metrics', ['project_id', 'date'])

    op.create_table(
        'channel_metrics',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('project_id', sa.String(36), sa.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False),
        sa.Column('upload_id', sa.String(36), sa.ForeignKey('uploads.id', ondelete='CASCADE'), nullable=False),
        sa.Column('period_start', sa.Date(), nullable=False),
        sa.Column('period_end', sa.Date(), nullable=False),
        sa.Column('channel_group', sa.String(100), nullable=False),
        sa.Column('sessions', sa.Integer(), nullable=True),
        sa.Column('users', sa.Integer(), nullable=True),
        sa.Column('new_users', sa.Integer(), nullable=True),
        sa.Column('bounce_rate', sa.Numeric(5, 4), nullable=True),
        sa.Column('avg_session_duration_sec', sa.Numeric(10, 2), nullable=True),
        sa.Column('conversions', sa.Integer(), nullable=True),
        sa.Column('conversion_rate', sa.Numeric(5, 4), nullable=True),
        sa.Column('revenue', sa.Numeric(15, 2), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint('project_id', 'period_start', 'period_end', 'channel_group', name='uq_cm_project_period_channel'),
    )

    op.create_table(
        'landing_page_metrics',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('project_id', sa.String(36), sa.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False),
        sa.Column('upload_id', sa.String(36), sa.ForeignKey('uploads.id', ondelete='CASCADE'), nullable=False),
        sa.Column('period_start', sa.Date(), nullable=False),
        sa.Column('period_end', sa.Date(), nullable=False),
        sa.Column('landing_page', sa.String(2000), nullable=False),
        sa.Column('sessions', sa.Integer(), nullable=True),
        sa.Column('users', sa.Integer(), nullable=True),
        sa.Column('new_users', sa.Integer(), nullable=True),
        sa.Column('bounce_rate', sa.Numeric(5, 4), nullable=True),
        sa.Column('avg_session_duration_sec', sa.Numeric(10, 2), nullable=True),
        sa.Column('conversions', sa.Integer(), nullable=True),
        sa.Column('conversion_rate', sa.Numeric(5, 4), nullable=True),
        sa.Column('revenue', sa.Numeric(15, 2), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint('project_id', 'period_start', 'period_end', 'landing_page', name='uq_lpm_project_period_lp'),
    )

    op.create_table(
        'device_metrics',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('project_id', sa.String(36), sa.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False),
        sa.Column('upload_id', sa.String(36), sa.ForeignKey('uploads.id', ondelete='CASCADE'), nullable=False),
        sa.Column('period_start', sa.Date(), nullable=False),
        sa.Column('period_end', sa.Date(), nullable=False),
        sa.Column('device_category', sa.String(50), nullable=False),
        sa.Column('sessions', sa.Integer(), nullable=True),
        sa.Column('users', sa.Integer(), nullable=True),
        sa.Column('new_users', sa.Integer(), nullable=True),
        sa.Column('bounce_rate', sa.Numeric(5, 4), nullable=True),
        sa.Column('avg_session_duration_sec', sa.Numeric(10, 2), nullable=True),
        sa.Column('conversions', sa.Integer(), nullable=True),
        sa.Column('conversion_rate', sa.Numeric(5, 4), nullable=True),
        sa.Column('revenue', sa.Numeric(15, 2), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint('project_id', 'period_start', 'period_end', 'device_category', name='uq_dm_project_period_device'),
    )

    op.create_table(
        'event_metrics',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('project_id', sa.String(36), sa.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False),
        sa.Column('upload_id', sa.String(36), sa.ForeignKey('uploads.id', ondelete='CASCADE'), nullable=False),
        sa.Column('period_start', sa.Date(), nullable=False),
        sa.Column('period_end', sa.Date(), nullable=False),
        sa.Column('event_name', sa.String(200), nullable=False),
        sa.Column('event_count', sa.BigInteger(), nullable=True),
        sa.Column('users', sa.Integer(), nullable=True),
        sa.Column('events_per_user', sa.Numeric(10, 2), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint('project_id', 'period_start', 'period_end', 'event_name', name='uq_em_project_period_event'),
    )

    op.create_table(
        'insights',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('project_id', sa.String(36), sa.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False),
        sa.Column('upload_id', sa.String(36), sa.ForeignKey('uploads.id', ondelete='SET NULL'), nullable=True),
        sa.Column('insight_type', sa.String(50), nullable=False),
        sa.Column('severity', sa.String(10), nullable=False, server_default='info'),
        sa.Column('title', sa.String(300), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('metric_key', sa.String(100), nullable=True),
        sa.Column('metric_value', sa.Numeric(20, 4), nullable=True),
        sa.Column('threshold', sa.Numeric(20, 4), nullable=True),
        sa.Column('period_start', sa.Date(), nullable=True),
        sa.Column('period_end', sa.Date(), nullable=True),
        sa.Column('is_dismissed', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'metric_dictionary',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('key', sa.String(100), unique=True, nullable=False),
        sa.Column('label_ja', sa.String(200), nullable=False),
        sa.Column('label_en', sa.String(200), nullable=False),
        sa.Column('description_ja', sa.Text(), nullable=False),
        sa.Column('unit', sa.String(20), nullable=True),
        sa.Column('category', sa.String(50), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table('metric_dictionary')
    op.drop_table('insights')
    op.drop_table('event_metrics')
    op.drop_table('device_metrics')
    op.drop_table('landing_page_metrics')
    op.drop_table('channel_metrics')
    op.drop_table('daily_summary_metrics')
    op.drop_table('upload_errors')
    op.drop_table('uploads')
    op.drop_index('idx_projects_user_id', table_name='projects')
    op.drop_table('projects')
    op.drop_table('users')
