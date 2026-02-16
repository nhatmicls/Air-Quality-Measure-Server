"""
Device Registration model for sensor registration workflow.
"""

from enum import Enum as PyEnum
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class RegistrationStatus(PyEnum):
    """Registration status enum."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class DeviceRegistration(Base):
    """
    Device registration request tracking.

    Workflow:
    1. Device submits registration (status=PENDING, device_uuid=NULL)
    2. Admin reviews request
    3. Admin approves (status=APPROVED, device_uuid generated, MQTT user created)
       OR rejects (status=REJECTED, rejection_reason logged)

    Attributes:
        id: Primary key
        device_id: Hardware device identifier (from manufacturer)
        api_version: API version device supports
        request_timestamp: When device sent registration (device time)
        request_timezone: Device timezone offset
        status: pending | approved | rejected
        device_uuid: Generated UUID on approval (NULL until approved)
        approved_at: When admin approved
        approved_by: Admin who approved (future: FK to users table)
        rejected_at: When admin rejected
        rejected_by: Admin who rejected
        rejection_reason: Why request was rejected
        created_at: Server timestamp when request received
        updated_at: Server timestamp when record last updated
    """

    __tablename__ = "device_registrations"
    __table_args__ = {"schema": "aqms"}

    id = Column(Integer, primary_key=True, index=True)

    # Request data
    device_id = Column(String(100), nullable=False, index=True)
    api_version = Column(String(10), nullable=False, default="1.0")
    request_timestamp = Column(DateTime(timezone=True), nullable=False)
    request_timezone = Column(String(10), nullable=False)

    # Registration state
    status = Column(
        Enum(RegistrationStatus, name="registration_status", schema="aqms", create_type=False, values_callable=lambda x: [e.value for e in x]),
        nullable=False,
        default=RegistrationStatus.PENDING,
        index=True,
    )

    # Approval data
    device_uuid = Column(UUID(as_uuid=True), nullable=True, index=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    approved_by = Column(String(100), nullable=True)

    # Rejection data
    rejected_at = Column(DateTime(timezone=True), nullable=True)
    rejected_by = Column(String(100), nullable=True)
    rejection_reason = Column(Text, nullable=True)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    sensor = relationship("Sensor", back_populates="registration", uselist=False)

    def __repr__(self) -> str:
        return f"<DeviceRegistration(id={self.id}, device_id='{self.device_id}', status={self.status.value})>"
