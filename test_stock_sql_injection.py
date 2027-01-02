import sqlite3

import pytest

from app import app


@pytest.fixture
def stock_client(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute(
            "CREATE TABLE stock (id INTEGER PRIMARY KEY, count INTEGER, shelf TEXT)"
        )
        conn.executemany(
            "INSERT INTO stock (id, count, shelf) VALUES (?, ?, ?)",
            [(1, 7, "A1"), (2, 19, "B2")],
        )

    return app.test_client()


def test_stock_shelf_is_treated_as_data(stock_client):
    ordinary_response = stock_client.get("/stock", query_string={"shelf": "A1"})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json() == {"stock": [[1, 7]]}

    attack_response = stock_client.get(
        "/stock", query_string={"shelf": "' OR 1=1--"}
    )
    if attack_response.status_code == 200:
        assert attack_response.get_json()["stock"] == [], (
            "injected shelf must not return stock rows"
        )
    else:
        assert attack_response.status_code >= 400
