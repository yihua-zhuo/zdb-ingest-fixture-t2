import sqlite3

from app import app


def test_item_name_filter_does_not_return_other_catalog_rows(tmp_path, monkeypatch):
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

    filtered_response = client.get(
        "/item", query_string={"name": "' OR 'a'='a"}
    )
    assert filtered_response.status_code == 200
    assert filtered_response.get_json()["items"] == [], (
        "SQL injection returned rows for a non-matching item name"
    )
