import sqlite3

from app import app


def test_item_name_cannot_expand_the_sql_predicate(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute(
            "CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)"
        )
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("ordinary-item",), ("unrelated-item",)],
        )

    client = app.test_client()

    ordinary_response = client.get("/item", query_string={"name": "ordinary-item"})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json() == {"items": [[1, "ordinary-item"]]}

    attack_response = client.get(
        "/item", query_string={"name": "missing-item' OR '1'='1"}
    )
    assert (
        attack_response.status_code != 200
        or attack_response.get_json()["items"] == []
    ), "SQL predicate input returned unrelated items"
