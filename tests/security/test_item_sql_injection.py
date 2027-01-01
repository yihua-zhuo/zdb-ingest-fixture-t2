import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_lookup_does_not_return_unrequested_records(route, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "Widget"), (2, "UnrequestedItem")],
        )

    client = app.test_client()

    ordinary = client.get(route, query_string={"name": "Widget"})
    assert ordinary.get_json() == {"items": [[1, "Widget"]]}

    attack = client.get(route, query_string={"name": "' OR '1'='1"})
    assert "UnrequestedItem" not in attack.get_data(as_text=True)
