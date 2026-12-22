import sqlite3

from app import app


def test_item_name_with_apostrophe_does_not_break_or_widen_query(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.execute('INSERT INTO items (name) VALUES (?)', ("O'Reilly",))
        conn.execute('INSERT INTO items (name) VALUES (?)', ('unrelated-marker',))

    response = app.test_client().get('/item', query_string={'name': "O'Reilly"})

    assert response.status_code in (200, 400, 401, 403)
    if response.status_code == 200:
        assert response.get_json()['items'] == [[1, "O'Reilly"]]
