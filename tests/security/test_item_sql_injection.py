import sqlite3

from app import app


def test_item_lookup_treats_name_as_literal(tmp_path, monkeypatch):
    database = tmp_path / 'shop.db'
    with sqlite3.connect(database) as connection:
        connection.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        connection.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('ordinary item',), ('another item',)],
        )

    monkeypatch.chdir(tmp_path)
    client = app.test_client()

    ordinary_response = client.get('/item', query_string={'name': 'ordinary item'})
    assert ordinary_response.get_json()['items'] == [[1, 'ordinary item']]

    attack_response = client.get('/item', query_string={'name': "' OR 1=1 -- "})
    assert attack_response.get_json()['items'] == [], (
        'SQL input must be treated as a literal item name'
    )
