"""
Initial schema with TimescaleDB hypertables

Revision ID: 001_initial
Revises:
Create Date: 2026-02-16 11:05:00

Creates:
- locations table
- sensors table
- sensor_readings table (converted to hypertable)
- Indexes for efficient queries
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import text


# revision identifiers, used by Alembic.
revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Create initial database schema with TimescaleDB hypertables.
    """

    # Create locations table
    op.create_table(
        "locations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("altitude", sa.Float(), nullable=True),
        sa.Column("floor_number", sa.Integer(), nullable=True),
        sa.Column("room_number", sa.String(length=50), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        schema="aqms",
    )
    op.create_index(op.f("ix_aqms_locations_id"), "locations", ["id"], unique=False, schema="aqms")
    op.create_index(op.f("ix_aqms_locations_name"), "locations", ["name"], unique=True, schema="aqms")

    # Create sensors table
    op.create_table(
        "sensors",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("device_id", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("model", sa.String(length=100), nullable=True),
        sa.Column("manufacturer", sa.String(length=100), nullable=True),
        sa.Column("location_id", sa.Integer(), nullable=False),
        sa.Column("mqtt_topic", sa.String(length=255), nullable=False),
        sa.Column("calibration_data", sa.JSON(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("is_online", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("firmware_version", sa.String(length=50), nullable=True),
        sa.Column("hardware_version", sa.String(length=50), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["location_id"], ["aqms.locations.id"], name="fk_sensors_location_id"),
        sa.PrimaryKeyConstraint("id"),
        schema="aqms",
    )
    op.create_index(op.f("ix_aqms_sensors_id"), "sensors", ["id"], unique=False, schema="aqms")
    op.create_index(op.f("ix_aqms_sensors_device_id"), "sensors", ["device_id"], unique=True, schema="aqms")
    op.create_index(op.f("ix_aqms_sensors_location_id"), "sensors", ["location_id"], unique=False, schema="aqms")
    op.create_index(op.f("ix_aqms_sensors_mqtt_topic"), "sensors", ["mqtt_topic"], unique=False, schema="aqms")
    op.create_index(op.f("ix_aqms_sensors_is_active"), "sensors", ["is_active"], unique=False, schema="aqms")

    # Create sensor_readings table
    op.create_table(
        "sensor_readings",
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("sensor_id", sa.Integer(), nullable=False),
        sa.Column("pm25", sa.Float(), nullable=True),
        sa.Column("pm10", sa.Float(), nullable=True),
        sa.Column("pm1", sa.Float(), nullable=True),
        sa.Column("temperature", sa.Float(), nullable=True),
        sa.Column("humidity", sa.Float(), nullable=True),
        sa.Column("pressure", sa.Float(), nullable=True),
        sa.Column("co2", sa.Float(), nullable=True),
        sa.Column("co", sa.Float(), nullable=True),
        sa.Column("no2", sa.Float(), nullable=True),
        sa.Column("o3", sa.Float(), nullable=True),
        sa.Column("so2", sa.Float(), nullable=True),
        sa.Column("voc", sa.Float(), nullable=True),
        sa.Column("aqi", sa.Integer(), nullable=True),
        sa.Column("aqi_category", sa.String(length=50), nullable=True),
        sa.Column("battery_level", sa.Float(), nullable=True),
        sa.Column("signal_strength", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(
            ["sensor_id"],
            ["aqms.sensors.id"],
            name="fk_sensor_readings_sensor_id",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("timestamp", "sensor_id"),
        schema="aqms",
    )
    op.create_index(op.f("ix_aqms_sensor_readings_sensor_id"), "sensor_readings", ["sensor_id"], unique=False, schema="aqms")
    op.create_index(op.f("ix_aqms_sensor_readings_aqi"), "sensor_readings", ["aqi"], unique=False, schema="aqms")
    op.create_index(
        "idx_sensor_readings_sensor_time",
        "sensor_readings",
        ["sensor_id", "timestamp"],
        unique=False,
        schema="aqms",
    )

    # Convert sensor_readings to TimescaleDB hypertable
    op.execute(
        text(
            """
            SELECT create_hypertable(
                'aqms.sensor_readings',
                'timestamp',
                chunk_time_interval => INTERVAL '1 day',
                if_not_exists => TRUE
            );
            """
        )
    )

    # Enable compression on hypertable (compress data older than 7 days)
    op.execute(
        text(
            """
            ALTER TABLE aqms.sensor_readings SET (
                timescaledb.compress,
                timescaledb.compress_segmentby = 'sensor_id',
                timescaledb.compress_orderby = 'timestamp DESC'
            );
            """
        )
    )

    # Add compression policy
    op.execute(
        text(
            """
            SELECT add_compression_policy(
                'aqms.sensor_readings',
                INTERVAL '7 days',
                if_not_exists => TRUE
            );
            """
        )
    )

    # Create continuous aggregate for hourly averages
    op.execute(
        text(
            """
            CREATE MATERIALIZED VIEW aqms.sensor_readings_hourly
            WITH (timescaledb.continuous) AS
            SELECT
                time_bucket('1 hour', timestamp) AS bucket,
                sensor_id,
                AVG(pm25) as pm25_avg,
                MAX(pm25) as pm25_max,
                MIN(pm25) as pm25_min,
                AVG(pm10) as pm10_avg,
                MAX(pm10) as pm10_max,
                MIN(pm10) as pm10_min,
                AVG(temperature) as temp_avg,
                AVG(humidity) as humidity_avg,
                AVG(co2) as co2_avg,
                AVG(aqi) as aqi_avg,
                MAX(aqi) as aqi_max,
                MIN(aqi) as aqi_min,
                COUNT(*) as reading_count
            FROM aqms.sensor_readings
            GROUP BY bucket, sensor_id
            WITH NO DATA;
            """
        )
    )

    # Add refresh policy for hourly aggregate (refresh every hour)
    op.execute(
        text(
            """
            SELECT add_continuous_aggregate_policy(
                'aqms.sensor_readings_hourly',
                start_offset => INTERVAL '3 hours',
                end_offset => INTERVAL '1 hour',
                schedule_interval => INTERVAL '1 hour',
                if_not_exists => TRUE
            );
            """
        )
    )

    # Create continuous aggregate for daily averages
    op.execute(
        text(
            """
            CREATE MATERIALIZED VIEW aqms.sensor_readings_daily
            WITH (timescaledb.continuous) AS
            SELECT
                time_bucket('1 day', timestamp) AS bucket,
                sensor_id,
                AVG(pm25) as pm25_avg,
                MAX(pm25) as pm25_max,
                MIN(pm25) as pm25_min,
                AVG(pm10) as pm10_avg,
                MAX(pm10) as pm10_max,
                MIN(pm10) as pm10_min,
                AVG(temperature) as temp_avg,
                AVG(humidity) as humidity_avg,
                AVG(co2) as co2_avg,
                AVG(aqi) as aqi_avg,
                MAX(aqi) as aqi_max,
                MIN(aqi) as aqi_min,
                COUNT(*) as reading_count
            FROM aqms.sensor_readings
            GROUP BY bucket, sensor_id
            WITH NO DATA;
            """
        )
    )

    # Add refresh policy for daily aggregate (refresh once per day)
    op.execute(
        text(
            """
            SELECT add_continuous_aggregate_policy(
                'aqms.sensor_readings_daily',
                start_offset => INTERVAL '3 days',
                end_offset => INTERVAL '1 day',
                schedule_interval => INTERVAL '1 day',
                if_not_exists => TRUE
            );
            """
        )
    )

    # Add data retention policy (keep raw data for 1 year)
    op.execute(
        text(
            """
            SELECT add_retention_policy(
                'aqms.sensor_readings',
                INTERVAL '365 days',
                if_not_exists => TRUE
            );
            """
        )
    )


def downgrade() -> None:
    """Remove all tables and TimescaleDB objects."""

    # Drop retention policy
    op.execute(text("SELECT remove_retention_policy('aqms.sensor_readings', if_exists => TRUE);"))

    # Drop continuous aggregate policies
    op.execute(text("SELECT remove_continuous_aggregate_policy('aqms.sensor_readings_hourly', if_exists => TRUE);"))
    op.execute(text("SELECT remove_continuous_aggregate_policy('aqms.sensor_readings_daily', if_exists => TRUE);"))

    # Drop continuous aggregates
    op.execute(text("DROP MATERIALIZED VIEW IF EXISTS aqms.sensor_readings_hourly CASCADE;"))
    op.execute(text("DROP MATERIALIZED VIEW IF EXISTS aqms.sensor_readings_daily CASCADE;"))

    # Drop compression policy
    op.execute(text("SELECT remove_compression_policy('aqms.sensor_readings', if_exists => TRUE);"))

    # Drop tables
    op.drop_index(op.f("idx_sensor_readings_sensor_time"), table_name="sensor_readings", schema="aqms")
    op.drop_index(op.f("ix_aqms_sensor_readings_aqi"), table_name="sensor_readings", schema="aqms")
    op.drop_index(op.f("ix_aqms_sensor_readings_sensor_id"), table_name="sensor_readings", schema="aqms")
    op.drop_table("sensor_readings", schema="aqms")

    op.drop_index(op.f("ix_aqms_sensors_is_active"), table_name="sensors", schema="aqms")
    op.drop_index(op.f("ix_aqms_sensors_mqtt_topic"), table_name="sensors", schema="aqms")
    op.drop_index(op.f("ix_aqms_sensors_location_id"), table_name="sensors", schema="aqms")
    op.drop_index(op.f("ix_aqms_sensors_device_id"), table_name="sensors", schema="aqms")
    op.drop_index(op.f("ix_aqms_sensors_id"), table_name="sensors", schema="aqms")
    op.drop_table("sensors", schema="aqms")

    op.drop_index(op.f("ix_aqms_locations_name"), table_name="locations", schema="aqms")
    op.drop_index(op.f("ix_aqms_locations_id"), table_name="locations", schema="aqms")
    op.drop_table("locations", schema="aqms")
