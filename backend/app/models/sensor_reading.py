"""
SensorReading model for time-series air quality data.
This table will be converted to a TimescaleDB hypertable.
"""

from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, String, Index
from sqlalchemy.orm import relationship
from app.db.session import Base


class SensorReading(Base):
    """
    Time-series air quality sensor readings.

    This table stores raw sensor measurements and is converted to a
    TimescaleDB hypertable partitioned by time for efficient time-series queries.

    Attributes:
        timestamp: Measurement timestamp (partition key for hypertable)
        sensor_id: Foreign key to sensor
        pm25: PM2.5 concentration (μg/m³)
        pm10: PM10 concentration (μg/m³)
        temperature: Temperature (°C)
        humidity: Relative humidity (%)
        co2: CO2 concentration (ppm)
        voc: Volatile Organic Compounds (ppb)
        aqi: Calculated Air Quality Index
        aqi_category: AQI category (Good, Moderate, etc.)
        raw_data: Raw sensor data JSON (optional)
    """

    __tablename__ = "sensor_readings"
    __table_args__ = (
        # Composite index for efficient time-range queries per sensor
        Index("idx_sensor_readings_sensor_time", "sensor_id", "timestamp"),
        {"schema": "aqms"},
    )

    # Partition key for hypertable (must be part of primary key)
    timestamp = Column(DateTime(timezone=True), primary_key=True, nullable=False)

    # Sensor reference (part of primary key for uniqueness)
    sensor_id = Column(
        Integer,
        ForeignKey("aqms.sensors.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
        index=True,
    )

    # Air Quality Measurements
    # PM (Particulate Matter)
    pm25 = Column(Float)  # μg/m³
    pm10 = Column(Float)  # μg/m³
    pm1 = Column(Float)  # μg/m³

    # Environmental
    temperature = Column(Float)  # °C
    humidity = Column(Float)  # %
    pressure = Column(Float)  # hPa

    # Gases
    co2 = Column(Float)  # ppm (parts per million)
    co = Column(Float)  # ppm
    no2 = Column(Float)  # ppb (parts per billion)
    o3 = Column(Float)  # ppb
    so2 = Column(Float)  # ppb
    voc = Column(Float)  # ppb (total VOC)

    # Calculated AQI
    aqi = Column(Integer, index=True)  # Air Quality Index value
    aqi_category = Column(String(50))  # Good, Moderate, USG, Unhealthy, Very Unhealthy, Hazardous

    # Metadata
    battery_level = Column(Float)  # % (0-100)
    signal_strength = Column(Integer)  # dBm

    # Relationships
    sensor = relationship("Sensor", back_populates="readings")

    def __repr__(self) -> str:
        return f"<SensorReading(sensor_id={self.sensor_id}, timestamp={self.timestamp}, aqi={self.aqi})>"
