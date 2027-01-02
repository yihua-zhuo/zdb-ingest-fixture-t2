import sqlite3

from app import app


def test_stock_shelf_value_cannot_expand_lookup(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE stock (id INTEGER, count INTEGER, shelf TEXT)')
        conn.executemany(
            'INSERT INTO stock (id, count, shelf) VALUES (?, ?, ?)',
            [(1, 5, 'A'), (2, 99, 'B')],
        )

    client = app.test_client()

    ordinary = client.get('/stock', query_string={'shelf': 'A'})
    assert ordinary.status_code == 200
    assert ordinary.get_json()['stock'] == [[1, 5]]

    attack = client.get('/stock', query_string={'shelf': "A' OR '1'='1"})
    assert attack.status_code == 200 or 400 <= attack.status_code < 500
    if attack.status_code == 200:
        assert attack.get_json()['stock'] == [], (
            'injected shelf returned rows from other shelves'
        )
