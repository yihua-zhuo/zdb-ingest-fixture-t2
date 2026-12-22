import sqlite3

from app import app


def test_item_name_cannot_return_unmatched_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as connection:
        connection.execute('CREATE TABLE items (id INTEGER, name TEXT)')
        connection.executemany(
            'INSERT INTO items (id, name) VALUES (?, ?)',
            [(1, 'listed-item'), (2, 'private-marker')],
        )

    response = app.test_client().get(
        '/item', query_string={'name': "missing' OR '1'='1"}
    )

    assert response.status_code == 200
    assert response.get_json()['items'] == [], (
        'injected item name returned rows beyond its exact match'
    )
