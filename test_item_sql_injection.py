import sqlite3

from app import app


def test_item_name_is_treated_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
        conn.execute('INSERT INTO items (name) VALUES (?)', ('marker',))

    client = app.test_client()

    benign_response = client.get('/item', query_string={'name': 'marker'})
    assert benign_response.status_code == 200
    assert benign_response.json['items'] == [[1, 'marker']]

    attack_response = client.get(
        '/item', query_string={'name': "absent' OR name='marker"}
    )
    assert (
        attack_response.status_code >= 400
        or attack_response.json['items'] == []
    ), 'SQL input returned a row outside exact-name lookup'
