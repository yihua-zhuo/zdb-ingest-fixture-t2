import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_lookup_does_not_expand_name_predicate(route, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute(
            "CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)"
        )
        conn.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "Tea"), (2, "Coffee")],
        )

    client = app.test_client()

    ordinary = client.get(route, query_string={"name": "Tea"})
    assert ordinary.status_code == 200
    assert ordinary.get_json()["items"] == [[1, "Tea"]]

    attack = client.get(route, query_string={"name": "' OR '1'='1"})
    assert attack.status_code < 500
    assert attack.status_code != 200 or attack.get_json()["items"] == [], (
        f"{route} returned rows for SQL syntax in name"
    )
