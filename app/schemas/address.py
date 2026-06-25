"""
Pydantic schemas for Address request/response validation.
"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AddressBase(BaseModel):
    """Shared fields between create/update payloads."""

    city: str = Field(..., min_length=1, max_length=100, examples=["Bangalore"])
    latitude: float = Field(
        ...,
        ge=-90,
        le=90,
        description="Latitude in decimal degrees, range -90 to 90.",
        examples=[12.9716],
    )
    longitude: float = Field(
        ...,
        ge=-180,
        le=180,
        description="Longitude in decimal degrees, range -180 to 180.",
        examples=[77.5946],
    )


class AddressCreate(AddressBase):
    """Payload for creating a new address. All fields required except optional ones above."""


class AddressUpdate(BaseModel):
    """
    Payload for updating an address.

    All fields are optional so callers can perform partial (PATCH-style)
    updates; at least one field should be provided, which is enforced in
    the endpoint/service layer.
    """
    city: str | None = Field(default=None, min_length=1, max_length=100)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)


class AddressRead(AddressBase):
    """Representation of an address returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class AddressWithDistance(AddressRead):
    """Address representation enriched with computed distance from a query point."""

    distance_km: float = Field(..., description="Distance from the query point, in kilometers.")
