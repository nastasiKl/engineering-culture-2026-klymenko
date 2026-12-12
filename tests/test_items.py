from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_created_item_is_readable_back():
    storage.clear()

    created = client.post("/items", json={"title": "Перший запис"})
    assert created.status_code == 201
    item_id = created.json()["id"]

    assert client.get("/items").json() != []
    assert client.get(f"/items/{item_id}").json()["title"] == "Перший запис"


def test_deleted_item_is_removed_from_list_and_cannot_be_deleted_again():
    storage.clear()

    created = client.post("/items", json={"title": "Помилкова витрата"})
    item_id = created.json()["id"]

    deleted = client.delete(f"/items/{item_id}")

    assert deleted.status_code == 204
    assert all(item["id"] != item_id for item in client.get("/items").json())
    assert client.delete(f"/items/{item_id}").status_code == 404
