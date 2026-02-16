"""Migrate existing sensors to UUID system

Revision ID: 003_migrate_sensors
Revises: 002_device_registrations
Create Date: 2026-02-16 17:07:00
"""

from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision = "003_migrate_sensors"
down_revision = "002_device_registrations"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Run migration script to assign UUIDs to existing sensors.

    This is a data migration that calls the Python script.

    Note: Alembic data migrations should be run manually or via script
    because they require async context and service dependencies.

    To run this migration:
    docker exec -it aqms-backend-dev python -m app.scripts.migrate_existing_sensors
    """
    pass


def downgrade() -> None:
    """
    Rollback migration (remove UUIDs from sensors).

    WARNING: This will break devices that have already been migrated.
    """
    # Remove UUIDs and registration links from auto-migrated sensors
    op.execute("""
        UPDATE aqms.sensors
        SET device_uuid = NULL, registration_id = NULL
        WHERE registration_id IN (
            SELECT id FROM aqms.device_registrations
            WHERE approved_by = 'auto_migration'
        );
    """)

    # Delete auto-migration registrations
    op.execute("""
        DELETE FROM aqms.device_registrations
        WHERE approved_by = 'auto_migration';
    """)
