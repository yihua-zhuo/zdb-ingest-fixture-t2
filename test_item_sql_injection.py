import sqlite3

from app import app


def test_item_name_is_treated_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute(
            'CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)'
        )
        conn.executemany(
            'INSERT INTO items (id, name) VALUES (?, ?)',
            [(1, 'blue mug'), (2, 'green kettle')],
        )

    client = app.test_client()

    ordinary_response = client.get('/item', query_string={'name': 'blue mug'})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json() == {'items': [[1, 'blue mug']]}

    attack_response = client.get(
        '/item', query_string={'name': "' OR '1'='1"}
    )
    assert attack_response.status_code < 500
    if attack_response.status_code == 200:
        assert attack_response.get_json()['items'] == [], (
            'SQL injection must not return unrelated item rows'
        )
