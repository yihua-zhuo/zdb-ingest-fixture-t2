import sqlite3

from app import app


def test_item_query_does_not_return_unrelated_rows_for_predicate_input(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('requested-item',), ('unrelated-row-marker',)],
        )

    client = app.test_client()

    benign_response = client.get('/item', query_string={'name': 'requested-item'})
    assert benign_response.status_code == 200
    assert benign_response.get_json() == {'items': [[1, 'requested-item']]}

    attack_response = client.get('/item', query_string={'name': "' OR '1'='1"})
    assert (
        attack_response.status_code != 200
        or 'unrelated-row-marker' not in attack_response.get_data(as_text=True)
    ), 'SQL-injected item query exposed an unrelated item'
