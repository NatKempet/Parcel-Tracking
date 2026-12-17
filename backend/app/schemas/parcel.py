from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator
from app.models.parcel import ParcelStatus

class ParcelCreate(BaseModel):
    tracking_number: str = Field(min_length=1, max_length=100)
    sender_name: str = Field(min_length=1, max_length=200)
    receiver_name: str = Field(min_length=1, max_length=200)
    destination: str = Field(min_length=1, max_length=500)

    @field_validator("tracking_number", "sender_name", "receiver_name", "destination")
    @classmethod
    def no_blank_strings(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value

class ParcelStatusUpdate(BaseModel):
    status: ParcelStatus

class ParcelRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tracking_number: str
    sender_name: str
    receiver_name: str
    destination: str
    status: ParcelStatus
    created_at: datetime
    updated_at: datetime

class ParcelList(BaseModel):
    items: list[ParcelRead]
    total: int
    page: int
    limit: int
    pages: int
