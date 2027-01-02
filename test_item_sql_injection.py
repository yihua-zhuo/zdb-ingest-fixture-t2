import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_lookup_does_not_return_unrelated_rows_for_sql_injection(
    tmp_path, monkeypatch, route
):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER, name TEXT)")
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "Widget"), (2, "Gadget")],
        )

    client = app.test_client()

    ordinary_response = client.get(route, query_string={"name": "Widget"})
    assert ordinary_response.json["items"] == [[1, "Widget"]]

    attack_response = client.get(route, query_string={"name": "' OR 1=1 -- "})
    assert attack_response.json["items"] == [], (
        "injected name must not return unrelated item rows"
    )
