import sqlite3

from app import app


def test_item_name_query_does_not_return_unrequested_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER, name TEXT)")
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "requested-item"), (2, "unrequested-marker")],
        )

    with app.test_client() as client:
        benign_response = client.get("/item", query_string={"name": "requested-item"})
        assert benign_response.status_code == 200
        assert benign_response.get_json()["items"] == [[1, "requested-item"]]

        attack_response = client.get("/item", query_string={"name": "' OR 1=1 -- "})

    assert "unrequested-marker" not in attack_response.get_data(as_text=True), (
        "query parameter exposed an unrequested item"
    )
