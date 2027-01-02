import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_lookup_does_not_return_rows_from_injected_predicate(
    route, tmp_path, monkeypatch
):
    database = tmp_path / "shop.db"
    with sqlite3.connect(database) as connection:
        connection.execute("CREATE TABLE items (id INTEGER, name TEXT)")
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "ordinary"), (2, "unrelated-marker")],
        )

    monkeypatch.chdir(tmp_path)
    client = app.test_client()

    ordinary_response = client.get(route, query_string={"name": "ordinary"})
    assert ordinary_response.get_json() == {"items": [[1, "ordinary"]]}

    attack_input = "ordinary' OR '1'='1' -- "
    attack_response = client.get(route, query_string={"name": attack_input})
    assert [2, "unrelated-marker"] not in attack_response.get_json()["items"], (
        "injected name returned an unrelated item"
    )
