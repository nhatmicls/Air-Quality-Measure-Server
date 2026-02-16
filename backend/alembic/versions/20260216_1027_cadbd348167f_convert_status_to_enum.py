"""convert_status_to_enum

Revision ID: cadbd348167f
Revises: 003_migrate_sensors
Create Date: 2026-02-16 10:27:52.541013

Converts device_registrations.status from VARCHAR to PostgreSQL ENUM type.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'cadbd348167f'
down_revision: Union[str, None] = '003_migrate_sensors'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Convert status column from VARCHAR to ENUM."""
    # Create the enum type
    op.execute("CREATE TYPE aqms.registration_status AS ENUM ('pending', 'approved', 'rejected')")

    # Drop the CHECK constraint (no longer needed with ENUM)
    op.drop_constraint('chk_status', 'device_registrations', schema='aqms', type_='check')

    # Drop the default value first (it's a string and can't be cast)
    op.execute("ALTER TABLE aqms.device_registrations ALTER COLUMN status DROP DEFAULT")

    # Convert the column to use the enum type
    op.execute("""
        ALTER TABLE aqms.device_registrations
        ALTER COLUMN status TYPE aqms.registration_status
        USING status::aqms.registration_status
    """)

    # Set the new default using the enum type
    op.execute("ALTER TABLE aqms.device_registrations ALTER COLUMN status SET DEFAULT 'pending'::aqms.registration_status")


def downgrade() -> None:
    """Revert status column from ENUM back to VARCHAR."""
    # Convert column back to VARCHAR
    op.execute("""
        ALTER TABLE aqms.device_registrations
        ALTER COLUMN status TYPE VARCHAR(20)
        USING status::text
    """)

    # Recreate the CHECK constraint
    op.create_check_constraint(
        'chk_status',
        'device_registrations',
        "status IN ('pending', 'approved', 'rejected')",
        schema='aqms'
    )

    # Drop the enum type
    op.execute("DROP TYPE aqms.registration_status")
