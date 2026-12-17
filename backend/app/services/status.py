from fastapi import HTTPException
from app.models.parcel import ParcelStatus

NEXT_STATUS = {
    ParcelStatus.PENDING: ParcelStatus.PACKED,
    ParcelStatus.PACKED: ParcelStatus.SHIPPED,
    ParcelStatus.SHIPPED: ParcelStatus.DELIVERED,
}

def validate_transition(current: ParcelStatus, requested: ParcelStatus) -> None:
    if current in (ParcelStatus.DELIVERED, ParcelStatus.CANCELLED):
        raise HTTPException(status_code=409, detail=f"Parcel is already in final status: {current.value}")

    if requested == ParcelStatus.CANCELLED:
        if current not in (ParcelStatus.PENDING, ParcelStatus.PACKED):
            raise HTTPException(
                status_code=409,
                detail=f"Cannot cancel a parcel with status {current.value}",
            )
        return

    expected = NEXT_STATUS.get(current)
    if requested != expected:
        allowed = expected.value if expected else "none"
        raise HTTPException(
            status_code=409,
            detail=f"Invalid status transition: {current.value} -> {requested.value}. Expected: {allowed}"
        )
