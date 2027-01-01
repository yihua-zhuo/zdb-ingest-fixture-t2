import sqlite3

from app import app


def test_item_returns_only_exact_name_matches(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('ordinary-item',), ('another-item',)],
        )

    with app.test_client() as client:
        ordinary = client.get('/item', query_string={'name': 'ordinary-item'})
        assert ordinary.status_code == 200
        assert ordinary.get_json()['items'] == [[1, 'ordinary-item']]

        attack = client.get('/item', query_string={'name': "' OR 1=1 --"})
        assert (
            400 <= attack.status_code < 500
            or (
                attack.status_code == 200
                and attack.get_json()['items'] == []
            )
        ), 'SQL injection returned rows for a non-matching exact name'
