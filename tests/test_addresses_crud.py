"""Tests for address CRUD endpoints."""

VALID_ADDRESS = {
    "city": "Bangalore",
    "latitude": 12.9716,
    "longitude": 77.5946,
}


def test_create_address(client):
    response = client.post("/api/v1/addresses", json=VALID_ADDRESS)
    assert response.status_code == 201
    data = response.json()
    assert data["city"] == "Bangalore"
    assert data["id"] is not None
    assert "created_at" in data


def test_create_address_invalid_latitude(client):
    payload = {**VALID_ADDRESS, "latitude": 200}
    response = client.post("/api/v1/addresses", json=payload)
    assert response.status_code == 422


def test_create_address_missing_required_field(client):
    payload = {**VALID_ADDRESS}
    del payload["street"]
    response = client.post("/api/v1/addresses", json=payload)
    assert response.status_code == 422


def test_get_address(client):
    created = client.post("/api/v1/addresses", json=VALID_ADDRESS).json()
    response = client.get(f"/api/v1/addresses/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_get_address_not_found(client):
    response = client.get("/api/v1/addresses/9999")
    assert response.status_code == 404


def test_list_addresses(client):
    client.post("/api/v1/addresses", json=VALID_ADDRESS)
    client.post("/api/v1/addresses", json={**VALID_ADDRESS, "city": "Manchester"})
    response = client.get("/api/v1/addresses")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_update_address(client):
    created = client.post("/api/v1/addresses", json=VALID_ADDRESS).json()
    response = client.put(
        f"/api/v1/addresses/{created['id']}", json={"city": "Mumbai"}
    )
    assert response.status_code == 200
    assert response.json()["city"] == "Mumbai"
    # Unchanged fields should remain intact.
    assert response.json()["street"] == VALID_ADDRESS["street"]


def test_update_address_not_found(client):
    response = client.put("/api/v1/addresses/9999", json={"city": "Lucknow"})
    assert response.status_code == 404


def test_delete_address(client):
    created = client.post("/api/v1/addresses", json=VALID_ADDRESS).json()
    response = client.delete(f"/api/v1/addresses/{created['id']}")
    assert response.status_code == 204

    follow_up = client.get(f"/api/v1/addresses/{created['id']}")
    assert follow_up.status_code == 404


def test_delete_address_not_found(client):
    response = client.delete("/api/v1/addresses/9999")
    assert response.status_code == 404
