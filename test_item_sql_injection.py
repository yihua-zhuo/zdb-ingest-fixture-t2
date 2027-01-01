import sqlite3

from app import app


def test_item_name_cannot_change_lookup_query(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("garden shovel",), ("private marker",)],
        )

    client = app.test_client()

    ordinary_response = client.get("/item", query_string={"name": "garden shovel"})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json()["items"] == [[1, "garden shovel"]]

    attack_response = client.get(
        "/item", query_string={"name": "' OR '1'='1"}
    )
    assert attack_response.status_code in (200, 400, 422)
    if attack_response.status_code == 200:
        assert attack_response.get_json()["items"] == [], (
            "injected name returned unrelated item rows"
        )
