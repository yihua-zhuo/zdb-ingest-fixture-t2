import sqlite3

from app import app


def test_item_name_cannot_return_unmatched_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute(
            "CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)"
        )
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "Widget"), (2, "Private Marker Item")],
        )

    client = app.test_client()

    benign_response = client.get("/item", query_string={"name": "Widget"})
    assert benign_response.status_code == 200
    assert benign_response.get_json()["items"] == [[1, "Widget"]]

    injected_response = client.get(
        "/item", query_string={"name": "' OR 'a'='a"}
    )
    assert injected_response.status_code == 200
    assert injected_response.get_json()["items"] == [], (
        "SQL injection returned rows for a non-matching item name"
    )
