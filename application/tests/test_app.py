import pytest

from fastapi.testclient import TestClient
from application.app import app, products


@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


@pytest.fixture(autouse=True)
def reset_products():
    original = products.copy()

    yield

    products.clear()
    products.extend(original)


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200


def test_get_products(client):
    response = client.get("/api/products")

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_get_product_by_id(client):
    response = client.get("/api/products/1")

    assert response.status_code == 200
    assert response.json()["name"] == "Laptop"


def test_product_not_found(client):
    response = client.get("/api/products/999")

    assert response.status_code == 404


def test_add_product(client):
    response = client.post(
        "/api/products",
        json={
            "name": "Mouse",
            "price": 800,
            "category": "Accessories"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Mouse"


def test_invalid_product(client):
    response = client.post(
        "/api/products",
        json={
            "name": "Mouse",
            "price": -100,
            "category": "Accessories"
        }
    )

    assert response.status_code == 422
