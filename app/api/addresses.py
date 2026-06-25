"""
API routes for the Address Book.
"""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.logging_config import get_logger
from app.db.session import get_db
from app.schemas.address import (
    AddressCreate,
    AddressRead,
    AddressUpdate,
    AddressWithDistance,
)
from app.schemas.common import Message
from app.services import address_service

log = get_logger(__name__)
settings = get_settings()

router = APIRouter(prefix="/addresses", tags=["Addresses"])


@router.post(
    "",
    response_model=AddressRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new address",
)
def create_address(payload: AddressCreate, db: Session = Depends(get_db)) -> AddressRead:
    """Create a new address record with validated coordinates."""
    address = address_service.create_address(db, payload)
    return address


@router.get(
    "",
    response_model=list[AddressRead],
    summary="List all addresses",
)
def list_addresses(
    skip: int = Query(0, ge=0, description="Number of records to skip."),
    limit: int = Query(100, ge=1, le=500, description="Max records to return."),
    db: Session = Depends(get_db),
) -> list[AddressRead]:
    """Return a paginated list of addresses."""
    return address_service.list_addresses(db, skip=skip, limit=limit)


@router.get(
    "/search",
    response_model=list[AddressWithDistance],
    summary="Find addresses near a given location",
)
def search_addresses_nearby(
    latitude: float = Query(..., ge=-90, le=90, description="Search center latitude."),
    longitude: float = Query(..., ge=-180, le=180, description="Search center longitude."),
    radius_km: float = Query(
        5.0,
        description="Search radius in kilometers.",
    ),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[AddressWithDistance]:
    """
    Return addresses within `radius_km` kilometers of (latitude, longitude),
    sorted by ascending distance.
    """
    matches = address_service.find_addresses_near(
        db, latitude=latitude, longitude=longitude, radius_km=radius_km, skip=skip, limit=limit
    )

    return [
        AddressWithDistance(**AddressRead.model_validate(addr).model_dump(), distance_km=round(dist, 3))
        for addr, dist in matches
    ]


@router.get(
    "/{address_id}",
    response_model=AddressRead,
    responses={404: {"model": Message, "description": "Address not found"}},
    summary="Get an address by ID",
)
def get_address(address_id: int, db: Session = Depends(get_db)) -> AddressRead:
    """Retrieve an address by its ID."""
    return address_service.get_address(db, address_id)


@router.put(
    "/{address_id}",
    response_model=AddressRead,
    responses={404: {"model": Message, "description": "Address not found"}},
    summary="Update an existing address",
)
def update_address(
    address_id: int, payload: AddressUpdate, db: Session = Depends(get_db)
) -> AddressRead:
    """Apply a partial update to an existing address."""
    return address_service.update_address(db, address_id, payload)


@router.delete(
    "/{address_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": Message, "description": "Address not found"}},
    summary="Delete an address",
)
def delete_address(address_id: int, db: Session = Depends(get_db)) -> None:
    """Delete an address by ID."""
    address_service.delete_address(db, address_id)
