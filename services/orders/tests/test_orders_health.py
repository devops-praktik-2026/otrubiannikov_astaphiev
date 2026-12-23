"""Единственный тест, который проходит с самого начала.

Он нужен, чтобы на первом занятии вы увидели зелёную проверку и убедились,
что окружение собрано правильно.
"""

from fastapi.testclient import TestClient

from orders import __version__
from orders.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "orders", "version": "0.3.0"}
    assert app.version == __version__ == "0.3.0"
