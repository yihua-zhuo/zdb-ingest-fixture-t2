import sqlite3

from app import app


def test_item_name_matches_are_exact(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER, name TEXT)")
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "widget"), (2, "private-item-marker")],
        )

    client = app.test_client()

    ordinary_response = client.get("/item", query_string={"name": "widget"})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json() == {"items": [[1, "widget"]]}

    attack_response = client.get(
        "/item", query_string={"name": "' OR 1=1 -- "}
    )
    attack_body = attack_response.get_json(silent=True)
    disclosed_items = attack_body.get("items", []) if isinstance(attack_body, dict) else []
    assert not disclosed_items, f"unexpected rows were disclosed: {disclosed_items!r}"
