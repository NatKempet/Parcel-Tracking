import enum
from sqlalchemy import Column, DateTime, Enum, Integer, String, func
from app.database.session import Base

class ParcelStatus(str, enum.Enum):
    PENDING = "PENDING"
    PACKED = "PACKED"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"

class Parcel(Base):
    __tablename__ = "parcels"

    id = Column(Integer, primary_key=True, index=True)
    tracking_number = Column(String(100),unique=True,nullable=False,index=True)
    sender_name = Column(String(200), nullable=False)
    receiver_name = Column(String(200), nullable=False)
    destination = Column(String(500), nullable=False)
    status = Column(Enum(ParcelStatus, name="parcel_status"), nullable=False, default=ParcelStatus.PENDING)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
