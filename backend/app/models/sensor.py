"""
Sensor model for air quality monitoring devices.
"""

from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class Sensor(Base):
    """
    Air quality sensor device metadata.

    Attributes:
        id: Unique sensor identifier
        device_id: Hardware device ID (from manufacturer)
        name: User-friendly sensor name
        model: Sensor model (e.g., "SDS011", "PMS5003")
        manufacturer: Manufacturer name
        location_id: Foreign key to location
        mqtt_topic: MQTT topic for sensor data
        calibration_data: JSON calibration coefficients
        is_active: Whether sensor is currently active
        is_online: Whether sensor is currently online
        last_seen_at: Last time sensor sent data
        created_at: Timestamp when sensor was registered
        updated_at: Timestamp when sensor was last updated
    """

    __tablename__ = "sensors"
    __table_args__ = {"schema": "aqms"}

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(100), nullable=False, unique=True, index=True)
    name = Column(String(255), nullable=False)
    model = Column(String(100))
    manufacturer = Column(String(100))

    # Location relationship
    location_id = Column(Integer, ForeignKey("aqms.locations.id"), nullable=False, index=True)

    # Device registration
    device_uuid = Column(UUID(as_uuid=True), nullable=True, unique=True, index=True)
    registration_id = Column(Integer, ForeignKey("aqms.device_registrations.id", ondelete="SET NULL"), nullable=True, index=True)

    # MQTT configuration
    mqtt_topic = Column(String(255), nullable=False, index=True)

    # Calibration data (JSON: {pm25_offset: 0, pm10_offset: 0, ...})
    calibration_data = Column(JSON)

    # Status
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    is_online = Column(Boolean, default=False, nullable=False)

    # Metadata
    firmware_version = Column(String(50))
    hardware_version = Column(String(50))
    notes = Column(Text)

    # Timestamps
    last_seen_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    location = relationship("Location", back_populates="sensors")
    readings = relationship("SensorReading", back_populates="sensor", cascade="all, delete-orphan")
    registration = relationship("DeviceRegistration", back_populates="sensor")

    def __repr__(self) -> str:
        return f"<Sensor(id={self.id}, device_id='{self.device_id}', name='{self.name}')>"
