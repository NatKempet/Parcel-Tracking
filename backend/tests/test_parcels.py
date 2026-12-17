def create_parcel(client, tracking="TRK-001"):
    return client.post("/parcels", json={
        "tracking_number": tracking,
        "sender_name": "Sender",
        "receiver_name": "Receiver",
        "destination": "Chiang Mai",
    })

def test_create_parcel_starts_pending(client):
    response = create_parcel(client)
    assert response.status_code == 201
    assert response.json()["status"] == "PENDING"

def test_tracking_number_must_be_unique(client):
    assert create_parcel(client, "DUP-1").status_code == 201
    response = create_parcel(client, "DUP-1")
    assert response.status_code == 409

def test_reject_blank_fields(client):
    response = client.post("/parcels", json={
        "tracking_number": "   ",
        "sender_name": "Sender",
        "receiver_name": "Receiver",
        "destination": "Somewhere",
    })
    assert response.status_code == 422

def test_status_must_not_skip_step(client):
    parcel = create_parcel(client).json()
    response = client.patch(f"/parcels/{parcel['id']}/status", json={"status": "SHIPPED"})
    assert response.status_code == 409

def test_valid_status_progression(client):
    parcel = create_parcel(client).json()
    parcel_id = parcel["id"]
    for status in ("PACKED", "SHIPPED", "DELIVERED"):
        response = client.patch(f"/parcels/{parcel_id}/status", json={"status": status})
        assert response.status_code == 200
        assert response.json()["status"] == status

def test_cancel_allowed_from_pending(client):
    parcel = create_parcel(client).json()
    response = client.patch(f"/parcels/{parcel['id']}/status", json={"status": "CANCELLED"})
    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"

def test_final_status_cannot_be_changed(client):
    parcel = create_parcel(client).json()
    parcel_id = parcel["id"]
    client.patch(f"/parcels/{parcel_id}/status", json={"status": "CANCELLED"})
    response = client.patch(f"/parcels/{parcel_id}/status", json={"status": "PACKED"})
    assert response.status_code == 409

def test_list_pagination_and_status_filter(client):
    create_parcel(client, "PAGE-1")
    create_parcel(client, "PAGE-2")
    client.patch("/parcels/1/status", json={"status": "PACKED"})
    response = client.get("/parcels?page=1&limit=1&status=PENDING")
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert len(response.json()["items"]) == 1
