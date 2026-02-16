"""
Location model for physical sensor locations.
"""

from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class Location(Base):
    """
    Physical location where sensors are installed.

    Attributes:
        id: Unique location identifier
        name: Location name (e.g., "Building A - Floor 3")
        description: Optional description
        latitude: GPS latitude coordinate
        longitude: GPS longitude coordinate
        altitude: Altitude in meters
        floor_number: Building floor number
        room_number: Room identifier
        is_active: Whether location is currently active
        created_at: Timestamp when location was created
        updated_at: Timestamp when location was last updated
    """

    __tablename__ = "locations"
    __table_args__ = {"schema": "aqms"}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    description = Column(Text)

    # Geographic coordinates
    latitude = Column(Float)
    longitude = Column(Float)
    altitude = Column(Float)  # meters above sea level

    # Building/floor information
    floor_number = Column(Integer)
    room_number = Column(String(50))

    # Status
    is_active = Column(Boolean, default=True, nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    sensors = relationship("Sensor", back_populates="location", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Location(id={self.id}, name='{self.name}')>"
