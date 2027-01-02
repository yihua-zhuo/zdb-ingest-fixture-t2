import sqlite3

from app import app


def test_item_name_filter_does_not_execute_sql_syntax(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('apple',), ('banana',)],
        )

    client = app.test_client()

    ordinary_response = client.get('/item', query_string={'name': 'apple'})
    assert ordinary_response.get_json()['items'] == [[1, 'apple']]

    attack_response = client.get('/item', query_string={'name': "' OR 1=1 --"})
    assert attack_response.get_json()['items'] == [], (
        'SQL syntax in the name filter must not match unrelated items'
    )
