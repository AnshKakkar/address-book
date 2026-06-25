"""
Service layer for Address logic.

Keeping this separate from the API layer
"""
from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.core.exceptions import AddressNotFoundError
from app.core.logging_config import get_logger
from app.models.address import Address
from app.schemas.address import AddressCreate, AddressUpdate
from app.services.geo import bounding_box, haversine_distance_km

log = get_logger(__name__)


def create_address(db: Session, payload: AddressCreate) -> Address:
    """Create a new address."""
    address = Address(**payload.model_dump())
    db.add(address)
    db.commit()
    db.refresh(address)
    log.info("Created address id=%s in %s", address.id, address.city)
    return address


def get_address(db: Session, address_id: int) -> Address:
    """Fetch an address by ID"""
    address = db.get(Address, address_id)
    if address is None:
        log.warning("Address id=%s not found", address_id)
        raise AddressNotFoundError(address_id)
    return address


def list_addresses(db: Session, skip: int = 0, limit: int = 100) -> list[Address]:
    """Return a list of all addresses, ordered by id."""
    return (
        db.query(Address)
        .order_by(Address.id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_address(db: Session, address_id: int, payload: AddressUpdate) -> Address:
    """Apply a partial update to an existing address."""
    address = get_address(db, address_id)

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(address, field, value)

    db.commit()
    db.refresh(address)
    log.info("Updated address id=%s (fields=%s)", address_id, list(update_data))
    return address


def delete_address(db: Session, address_id: int) -> None:
    """Delete an address by ID."""
    address = get_address(db, address_id)
    db.delete(address)
    db.commit()
    log.info("Deleted address id=%s", address_id)


def find_addresses_near(
    db: Session,
    latitude: float,
    longitude: float,
    radius_km: float,
    skip: int = 0,
    limit: int = 100,
) -> list[tuple[Address, float]]:
    """
    Find addresses within `radius_km` of the given coordinates.

    Strategy:
      1. Use a bounding-box range filter (cheap, can use a DB index) to
         narrow the candidate set.
      2. Apply the exact Haversine formula in Python to that smaller set,
         filter to the true circular radius, and sort by distance.

    This avoids both correctness pitfalls (bounding boxes are NOT circles)
    and performance pitfalls (running trig functions over the entire table).

    Returns:
        A list of (Address, distance_km) tuples sorted by distance ascending.
    """
    min_lat, max_lat, min_lon, max_lon = bounding_box(latitude, longitude, radius_km)

    addresses = (
        db.query(Address)
        .filter(
            and_(
                Address.latitude >= min_lat,
                Address.latitude <= max_lat,
                Address.longitude >= min_lon,
                Address.longitude <= max_lon,
            )
        )
        .all()
    )

    results: list[tuple[Address, float]] = []
    for address in addresses:
        distance = haversine_distance_km(
            latitude, longitude, address.latitude, address.longitude
        )
        if distance <= radius_km:
            results.append((address, distance))

    results.sort(key=lambda pair: pair[1])

    log.info(
        "Geo search at (%.5f, %.5f) radius=%.2fkm matched %d/%d candidates",
        latitude,
        longitude,
        radius_km,
        len(results),
        len(addresses),
    )

    return results[skip : skip + limit]
