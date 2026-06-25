"""
Geographic utility functions.

Implements the Haversine formula to compute great-circle distance
between two latitude/longitude points on Earth, in kilometers.
"""
import math

EARTH_RADIUS_KM = 6371.0088  # mean Earth radius


def haversine_distance_km(
    lat1: float, lon1: float, lat2: float, lon2: float
) -> float:
    """
    Compute the great-circle distance between two points on Earth.

    Args:
        lat1, lon1: Latitude/longitude of the first point, in decimal degrees.
        lat2, lon2: Latitude/longitude of the second point, in decimal degrees.

    Returns:
        Distance between the two points in kilometers.
    """
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return EARTH_RADIUS_KM * c


def bounding_box(
    lat: float, lon: float, radius_km: float
) -> tuple[float, float, float, float]:
    """
    Compute a latitude/longitude bounding box around a point for a given radius.

    Returns:
        (min_lat, max_lat, min_lon, max_lon)
    """
    # ~111.045 km per degree of latitude.
    lat_delta = radius_km / 111.045

    # Calculating the boundry box with the required formula
    cos_lat = max(math.cos(math.radians(lat)), 1e-6)
    lon_delta = radius_km / (111.045 * cos_lat)

    min_lat = max(lat - lat_delta, -90.0)
    max_lat = min(lat + lat_delta, 90.0)
    min_lon = max(lon - lon_delta, -180.0)
    max_lon = min(lon + lon_delta, 180.0)

    return min_lat, max_lat, min_lon, max_lon
