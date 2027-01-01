import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_lookup_does_not_return_other_names(route, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("Widget",), ("Hidden marker",)],
        )

    with app.test_client() as client:
        ordinary = client.get(route, query_string={"name": "Widget"})
        assert ordinary.get_json() == {"items": [[1, "Widget"]]}

        attack = client.get(route, query_string={"name": "' OR '1'='1"})
        assert "Hidden marker" not in attack.get_data(as_text=True)
