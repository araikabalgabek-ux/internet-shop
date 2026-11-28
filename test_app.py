import pytest
from app import app, init_db


@pytest.fixture
def client(tmp_path):
    test_db = str(tmp_path / "test_shop.db")
    init_db(test_db, reset=True)
    app.config["TESTING"] = True
    app.config["DB_PATH"] = test_db
    with app.test_client() as client:
        yield client


def test_get_products(client):
    response = client.get("/api/products")
    assert response.status_code == 200
    assert len(response.json) >= 3
    names = [item["name"] for item in response.json]
    assert "MacBook Air" in names
    assert "iPhone 15" in names


def test_get_product_by_id(client):
    response = client.get("/api/products/1")
    assert response.status_code == 200
    assert response.json["name"] == "MacBook Air"
    assert float(response.json["price"]) == 50000.0


def test_product_not_found(client):
    response = client.get("/api/products/999")
    assert response.status_code == 404


def test_add_product(client):
    payload = {
        "name": "iPad Air",
        "description": "Apple планшеті",
        "price": 310000.0,
        "stock": 7,
        "category_id": 2,
    }
    response = client.post("/api/products", json=payload)
    assert response.status_code == 201
    assert response.json["name"] == "iPad Air"
    assert float(response.json["price"]) == 310000.0


def test_add_invalid_product(client):
    response = client.post("/api/products", json={})
    assert response.status_code == 400


def test_delete_product(client):
    response = client.delete("/api/products/1")
    assert response.status_code == 200
    check = client.get("/api/products/1")
    assert check.status_code == 404