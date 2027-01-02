import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_lookup_does_not_treat_name_as_sql(route, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER, name TEXT)")
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "blue mug"), (2, "green mug"), (3, "red mug")],
        )

    client = app.test_client()

    ordinary_response = client.get(route, query_string={"name": "blue mug"})
    assert ordinary_response.get_json()["items"] == [[1, "blue mug"]]

    attack_response = client.get(route, query_string={"name": "' OR '1'='1"})
    assert attack_response.get_json()["items"] == [], (
        "injected name must not reveal unrelated catalog rows"
    )
