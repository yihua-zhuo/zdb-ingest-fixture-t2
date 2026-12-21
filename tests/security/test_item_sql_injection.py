import sqlite3

from app import app


def test_item_name_cannot_change_query_predicate(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("wanted",), ("private",)],
        )

    client = app.test_client()
    benign_response = client.get("/item", query_string={"name": "wanted"})
    assert benign_response.get_json()["items"] == [[1, "wanted"]]

    injected_response = client.get(
        "/item", query_string={"name": "' OR '1'='1"}
    )
    assert (
        injected_response.status_code >= 400
        or injected_response.get_json()["items"] == []
    ), (
        "caller-controlled name changed the item query predicate"
    )
