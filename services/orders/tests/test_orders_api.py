"""Тесты запросов к сервису заказов."""

from collections.abc import Iterator

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from orders.db import Base, get_session
from orders.main import app


@pytest.fixture()
def client() -> Iterator[TestClient]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    test_session = sessionmaker(bind=engine, expire_on_commit=False)
    Base.metadata.create_all(engine)

    def override_get_session() -> Iterator[Session]:
        with test_session() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_session)
        engine.dispose()


@pytest.fixture()
def order_payload() -> dict:
    return {"account_id": 1, "item": "Кофемолка", "quantity": 2}


@pytest.fixture(autouse=True)
def account_exists(monkeypatch: pytest.MonkeyPatch) -> None:
    def successful_response(url: str, timeout: float) -> httpx.Response:
        request = httpx.Request("GET", url)
        return httpx.Response(status_code=200, request=request)

    monkeypatch.setattr("orders.accounts_client.httpx.get", successful_response)


def test_read_created_order_returns_200_and_card(client: TestClient, order_payload: dict):
    created_response = client.request(method="POST", url="/orders", json=order_payload)
    assert created_response.status_code == 201
    created_order = created_response.json()

    response = client.request(method="GET", url=f"/orders/{created_order['id']}")

    assert response.status_code == 200
    assert response.json() == created_order


def test_read_nonexistent_order_returns_404(client: TestClient):
    response = client.request(method="GET", url="/orders/999999")

    assert response.status_code == 404
    assert str(999999) in response.json()["detail"]


@pytest.mark.parametrize(("params", "expected_count"), [({}, 2), ({"limit": 1}, 1)])
def test_list_orders_filters_by_account_and_applies_limit(
    client: TestClient, order_payload: dict, params: dict, expected_count: int
):
    account_id = order_payload["account_id"]
    other_order = client.post("/orders", json={**order_payload, "account_id": account_id + 1})
    first_order = client.post("/orders", json=order_payload)
    second_order = client.post("/orders", json={**order_payload, "item": "Чайник"})
    assert first_order.status_code == other_order.status_code == second_order.status_code == 201

    response = client.get("/orders", params={"account_id": account_id, **params})

    assert response.status_code == 200
    assert response.json() == [first_order.json(), second_order.json()][:expected_count]


def test_list_orders_returns_empty_list_for_account_without_orders(client: TestClient):
    response = client.get("/orders", params={"account_id": 1})

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize(
    ("params", "field"),
    [
        ({}, "account_id"),
        ({"account_id": "invalid"}, "account_id"),
        ({"account_id": 0}, "account_id"),
        ({"account_id": 1, "limit": 0}, "limit"),
        ({"account_id": 1, "limit": "invalid"}, "limit"),
    ],
)
def test_list_orders_rejects_invalid_query(client: TestClient, params: dict, field: str):
    response = client.get("/orders", params=params)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", field]


def test_create_order_for_nonexistent_account_returns_404(
    client: TestClient,
    order_payload: dict,
    monkeypatch: pytest.MonkeyPatch,
):
    def not_found_response(url: str, timeout: float) -> httpx.Response:
        request = httpx.Request("GET", url)
        return httpx.Response(status_code=404, request=request)

    monkeypatch.setattr("orders.accounts_client.httpx.get", not_found_response)

    response = client.post("/orders", json=order_payload)

    assert response.status_code == 404
    assert response.json()["detail"] == "account 1 not found"


def test_created_order_gets_server_timestamp(client: TestClient, order_payload: dict):
    response = client.post(
        "/orders",
        json={**order_payload, "created_at": "2000-01-01T00:00:00Z"},
    )

    assert response.status_code == 201
    created_at = response.json()["created_at"]
    assert created_at is not None
    assert not created_at.startswith("2000-01-01")
