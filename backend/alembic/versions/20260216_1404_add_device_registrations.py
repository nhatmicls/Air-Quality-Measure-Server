"""Add device_registrations table and UUID columns to sensors

Revision ID: 002_device_registrations
Revises: 001_initial
Create Date: 2026-02-16 14:04:00

Creates:
- device_registrations table for registration workflow
- device_uuid column in sensors table
- registration_id foreign key in sensors table
- Indexes for UUID validation
- Constraints for data integrity
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

# revision identifiers
revision: str = "002_device_registrations"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add device_registrations table and UUID support to sensors."""

    # Create helper function for updated_at trigger
    op.execute("""
        CREATE OR REPLACE FUNCTION aqms.update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = NOW();
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    # Create device_registrations table
    op.create_table(
        "device_registrations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("device_id", sa.String(length=100), nullable=False),
        sa.Column("api_version", sa.String(length=10), nullable=False, server_default="1.0"),
        sa.Column("request_timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("request_timezone", sa.String(length=10), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="pending"),
        sa.Column("device_uuid", UUID(as_uuid=True), nullable=True),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("approved_by", sa.String(length=100), nullable=True),
        sa.Column("rejected_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("rejected_by", sa.String(length=100), nullable=True),
        sa.Column("rejection_reason", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("NOW()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("NOW()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint(
            "status IN ('pending', 'approved', 'rejected')",
            name="chk_status"
        ),
        sa.CheckConstraint(
            "(status = 'approved' AND device_uuid IS NOT NULL AND approved_at IS NOT NULL AND approved_by IS NOT NULL) OR status != 'approved'",
            name="chk_approved"
        ),
        sa.CheckConstraint(
            "(status = 'rejected' AND rejected_at IS NOT NULL AND rejected_by IS NOT NULL) OR status != 'rejected'",
            name="chk_rejected"
        ),
        schema="aqms",
    )

    # Create indexes
    op.create_index(
        "idx_device_registrations_device_id",
        "device_registrations",
        ["device_id"],
        unique=False,
        schema="aqms",
    )
    op.create_index(
        "idx_device_registrations_device_uuid",
        "device_registrations",
        ["device_uuid"],
        unique=False,
        postgresql_where=sa.text("device_uuid IS NOT NULL"),
        schema="aqms",
    )
    op.create_index(
        "idx_device_registrations_uuid_unique",
        "device_registrations",
        ["device_uuid"],
        unique=True,
        postgresql_where=sa.text("device_uuid IS NOT NULL"),
        schema="aqms",
    )
    op.create_index(
        "idx_device_registrations_status",
        "device_registrations",
        ["status"],
        unique=False,
        schema="aqms",
    )
    op.create_index(
        "idx_device_registrations_created_at",
        "device_registrations",
        [sa.text("created_at DESC")],
        unique=False,
        schema="aqms",
    )

    # Add trigger
    op.execute("""
        CREATE TRIGGER trg_device_registrations_updated_at
            BEFORE UPDATE ON aqms.device_registrations
            FOR EACH ROW
            EXECUTE FUNCTION aqms.update_updated_at_column();
    """)

    # Modify sensors table - add UUID columns
    op.add_column(
        "sensors",
        sa.Column("device_uuid", UUID(as_uuid=True), nullable=True),
        schema="aqms",
    )
    op.add_column(
        "sensors",
        sa.Column("registration_id", sa.Integer(), nullable=True),
        schema="aqms",
    )

    # Add foreign key
    op.create_foreign_key(
        "fk_sensors_registration_id",
        "sensors",
        "device_registrations",
        ["registration_id"],
        ["id"],
        source_schema="aqms",
        referent_schema="aqms",
        ondelete="SET NULL",
    )

    # Add indexes
    op.create_index(
        "idx_sensors_device_uuid",
        "sensors",
        ["device_uuid"],
        unique=True,
        postgresql_where=sa.text("device_uuid IS NOT NULL"),
        schema="aqms",
    )
    op.create_index(
        "idx_sensors_registration_id",
        "sensors",
        ["registration_id"],
        unique=False,
        schema="aqms",
    )


def downgrade() -> None:
    """Remove device_registrations table and UUID columns from sensors."""

    # Drop sensors columns and indexes
    op.drop_index("idx_sensors_registration_id", table_name="sensors", schema="aqms")
    op.drop_index("idx_sensors_device_uuid", table_name="sensors", schema="aqms")
    op.drop_constraint("fk_sensors_registration_id", "sensors", schema="aqms", type_="foreignkey")
    op.drop_column("sensors", "registration_id", schema="aqms")
    op.drop_column("sensors", "device_uuid", schema="aqms")

    # Drop trigger
    op.execute("DROP TRIGGER IF EXISTS trg_device_registrations_updated_at ON aqms.device_registrations;")

    # Drop indexes
    op.drop_index("idx_device_registrations_created_at", table_name="device_registrations", schema="aqms")
    op.drop_index("idx_device_registrations_status", table_name="device_registrations", schema="aqms")
    op.drop_index("idx_device_registrations_uuid_unique", table_name="device_registrations", schema="aqms")
    op.drop_index("idx_device_registrations_device_uuid", table_name="device_registrations", schema="aqms")
    op.drop_index("idx_device_registrations_device_id", table_name="device_registrations", schema="aqms")

    # Drop table
    op.drop_table("device_registrations", schema="aqms")

    # Drop helper function
    op.execute("DROP FUNCTION IF EXISTS aqms.update_updated_at_column();")
