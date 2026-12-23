import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client(monkeypatch):
    # Каждая проверка работает со своей копией начального списка.
    monkeypatch.setattr(main, "rentals", main.rentals.copy())
    with TestClient(main.app) as api:
        yield api


example = {
    "clientId": 42,
    "clientName": "Алина",
    "dressId": 253027,
    "dressName": "Атласное платье",
    "size": 44,
    "startDate": "2027-08-20",
    "endDate": "2027-08-22",
}


@pytest.mark.parametrize("query, ids", [
    ("", [101, 102, 103, 104, 105]),
    ("?status=pending", [102, 104]),
    ("?limit=2", [101, 102]),
    ("?status=pending&limit=1", [102]),
    ("?status=unknown", []),
])
def test_list(client, query, ids):
    response = client.get("/rentals" + query)
    assert response.status_code == 200
    assert [r["id"] for r in response.json()] == ids


def test_get_by_id(client):
    response = client.get("/rentals/104")
    assert response.status_code == 200
    assert response.json()["dressId"] == 253027
    assert client.get("/rentals/999").status_code == 404


def test_create(client):
    for expected in [106, 107]:
        response = client.post("/rentals", json=example)
        assert response.status_code == 201
        created = response.json()
        assert created == {**example, "id": expected, "status": "pending"}
        assert client.get(f"/rentals/{expected}").json() == created
        assert created in client.get("/rentals").json()


@pytest.mark.parametrize("changes", [
    {"clientName": " "}, {"clientName": "Я" * 61},
    {"dressName": "А"}, {"dressName": "А" * 101},
    {"size": -1}, {"size": "44"}, {"clientId": 0}, {"dressId": -1},
    {"endDate": "2027-08-19"}, {"startDate": "2027-02-30"},
    {"id": 101}, {"status": "confirmed"},
])
def test_invalid_create(client, changes):
    response = client.post("/rentals", json={**example, **changes})
    assert response.status_code == 422
    assert len(client.get("/rentals").json()) == 5


def test_invalid_limit(client):
    assert client.get("/rentals?limit=0").status_code == 422
