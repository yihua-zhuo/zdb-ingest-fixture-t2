import sqlite3

from app import app


def test_item_name_is_treated_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('coffee',), ('tea',)],
        )

    with app.test_client() as client:
        ordinary_response = client.get('/item', query_string={'name': 'coffee'})
        assert ordinary_response.get_json()['items'] == [[1, 'coffee']]

        attack_response = client.get(
            '/item', query_string={'name': "' OR '1'='1"}
        )
        assert attack_response.get_json()['items'] == []
