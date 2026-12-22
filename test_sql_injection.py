import sqlite3

import pytest

from app import app


@pytest.fixture
def shop_database(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER, name TEXT)")
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "requested item"), (2, "another item")],
        )


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_lookup_does_not_return_rows_for_injected_name(route, shop_database):
    client = app.test_client()
    attack_name = "' OR '1'='1"

    benign_response = client.get(route, query_string={"name": "requested item"})
    assert benign_response.status_code == 200
    assert benign_response.get_json()["items"] == [[1, "requested item"]]

    response = client.get(route, query_string={"name": attack_name})

    assert response.status_code == 200
    assert response.get_json()["items"] == [], (
        f"{route} returned rows for unmatched name: "
        f"{response.get_json()['items']}"
    )
