import sqlite3

from app import app


def test_item_search_does_not_treat_name_as_sql(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('widget',), ('gadget',)],
        )

    client = app.test_client()

    ordinary_response = client.get('/item', query_string={'name': 'widget'})
    assert ordinary_response.get_json() == {'items': [[1, 'widget']]}

    attack_response = client.get('/item', query_string={'name': "' OR '1'='1"})
    assert attack_response.get_json() == {'items': []}, (
        'SQL injection returned rows outside the exact name match'
    )
