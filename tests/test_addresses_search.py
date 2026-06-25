"""Tests for the proximity search endpoint and the underlying geo math."""
from app.services.geo import haversine_distance_km

BANGALORE = {
    "city": "Bangalore",
    "latitude": 12.9716,
    "longitude": 77.5946,
}

LUCKNOW = {
    "city": "Lucknow",
    "latitude": 26.8467,
    "longitude": 80.9462,
}

# Paris - roughly 340km from London.
MUMBAI = {
    "city": "Mumbai",
    "latitude": 18.9582,
    "longitude": 72.8320,
}


def test_haversine_distance_known_value():
    distance = haversine_distance_km(26.8467, 80.9462, 18.9582, 72.8320)
    assert 1450 <= distance <= 1600


def test_haversine_distance_zero_for_same_point():
    distance = haversine_distance_km(12.9716, 77.5946, 51.5237, 77.5946)
    assert distance == 0


def test_search_finds_nearby_address(client):
    client.post("/api/v1/addresses", json=BANGALORE)
    client.post("/api/v1/addresses", json=LUCKNOW)
    client.post("/api/v1/addresses", json=MUMBAI)

    response = client.get(
        "/api/v1/addresses/search",
        params={"latitude": 12.9716, "longitude": 77.5946, "radius_km": 1000},
    )
    assert response.status_code == 200
    results = response.json()

    cities = [r["city"] for r in results]
    assert "Mumbai" in cities
    assert "Lucknow" not in cities
    # Results should be sorted ascending by distance.
    distances = [r["distance_km"] for r in results]
    assert distances == sorted(distances)


def test_search_with_large_radius_includes_far_address(client):
    client.post("/api/v1/addresses", json=LUCKNOW)
    client.post("/api/v1/addresses", json=MUMBAI)

    response = client.get(
        "/api/v1/addresses/search",
        params={"latitude": 12.9716, "longitude": 77.5946, "radius_km": 2000},
    )
    assert response.status_code == 200
    cities = [r["city"] for r in response.json()]
    assert "Lucknow" in cities
    assert "Mumbai" in cities


def test_search_invalid_coordinates_rejected(client):
    response = client.get(
        "/api/v1/addresses/search",
        params={"latitude": 999, "longitude": -0.1585, "radius_km": 1000},
    )
    assert response.status_code == 422


def test_search_requires_positive_radius(client):
    response = client.get(
        "/api/v1/addresses/search",
        params={"latitude": 12.9716, "longitude": 0.1285, "radius_km": 0},
    )
    assert response.status_code == 422
