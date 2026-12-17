from math import ceil
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.parcel import Parcel, ParcelStatus
from app.schemas.parcel import ParcelCreate, ParcelList, ParcelRead, ParcelStatusUpdate
from app.services.status import validate_transition
from app.services.cache import cache_get, cache_set, cache_delete
from fastapi import Response


router = APIRouter(prefix="/parcels", tags=["Parcels"])

@router.post("", response_model=ParcelRead, status_code=201)
def create_parcel(payload: ParcelCreate, db: Session = Depends(get_db)):
    parcel = Parcel(
        **payload.model_dump(),
        status=ParcelStatus.PENDING
    )
    db.add(parcel)
    try:
        db.commit()
        db.refresh(parcel)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Tracking number already exists. Please use a different tracking number."
        )
    return parcel

@router.get("", response_model=ParcelList)
def list_parcels(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    status: ParcelStatus | None = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Parcel)
    if status:
        query = query.filter(Parcel.status == status)
    total = query.count()
    items = query.order_by(Parcel.created_at.desc(), Parcel.id.desc()).offset((page - 1) * limit).limit(limit).all()
    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": ceil(total / limit) if total else 0,
    }

@router.get("/{parcel_id}", response_model=ParcelRead)
def get_parcel(parcel_id: int, db: Session = Depends(get_db)):
    cached = cache_get(parcel_id)
    if cached:
        return cached
    parcel = db.query(Parcel).filter(Parcel.id == parcel_id).first()
    if not parcel:
        raise HTTPException(status_code=404, detail="Parcel not found")
    result = ParcelRead.model_validate(parcel).model_dump(mode="json")
    cache_set(parcel_id, result)
    return result

@router.patch("/{parcel_id}/status", response_model=ParcelRead)
def update_parcel_status(
    parcel_id: int,
    payload: ParcelStatusUpdate,
    db: Session = Depends(get_db),
):
    parcel = db.query(Parcel).filter(Parcel.id == parcel_id).with_for_update().first()
    if not parcel:
        raise HTTPException(status_code=404, detail="Parcel not found")
    validate_transition(parcel.status, payload.status)
    parcel.status = payload.status
    db.commit()
    db.refresh(parcel)
    cache_delete(parcel_id)
    return parcel


@router.delete("/{parcel_id}", status_code=204)
def delete_parcel(
    parcel_id: int,
    db: Session = Depends(get_db),
):
    parcel = db.query(Parcel).filter(
        Parcel.id == parcel_id
    ).first()

    if not parcel:
        raise HTTPException(
            status_code=404,
            detail="Parcel not found"
        )

    db.delete(parcel)
    db.commit()

    # Remove cached parcel details
    cache_delete(parcel_id)

    return Response(status_code=204)