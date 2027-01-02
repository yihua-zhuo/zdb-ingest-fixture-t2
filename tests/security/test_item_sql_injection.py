import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("endpoint", ["/item", "/item2"])
def test_item_lookup_does_not_return_rows_for_injected_name(tmp_path, monkeypatch, endpoint):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("widget",), ("gadget",)],
        )

    client = app.test_client()

    ordinary_response = client.get(endpoint, query_string={"name": "widget"})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json()["items"] == [[1, "widget"]]

    attack_response = client.get(endpoint, query_string={"name": "' OR 1=1 --"})
    safely_rejected = 400 <= attack_response.status_code < 500
    safely_filtered = (
        attack_response.status_code == 200
        and attack_response.get_json()["items"] == []
    )
    assert safely_rejected or safely_filtered, (
        "injected name returned unrelated item rows"
    )
