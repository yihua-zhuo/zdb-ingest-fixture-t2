import sqlite3

from app import app


def test_stock_lookup_keeps_shelf_input_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute(
            "CREATE TABLE stock "
            "(id INTEGER PRIMARY KEY, shelf TEXT NOT NULL, count INTEGER NOT NULL)"
        )
        conn.executemany(
            "INSERT INTO stock (shelf, count) VALUES (?, ?)",
            [("A", 5), ("B", 17)],
        )

    client = app.test_client()

    ordinary = client.get("/stock", query_string={"shelf": "A"})
    assert ordinary.status_code == 200
    assert ordinary.get_json()["stock"] == [[1, 5]]

    attack = client.get(
        "/stock", query_string={"shelf": "A' OR '1'='1' -- "}
    )
    if attack.status_code == 200:
        assert attack.get_json()["stock"] == [], (
            "attack shelf returned rows from other shelves"
        )
    else:
        assert 400 <= attack.status_code < 500, (
            "attack shelf was neither safely handled nor rejected"
        )
