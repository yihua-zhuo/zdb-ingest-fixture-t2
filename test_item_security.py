import sqlite3

import pytest

from app import app


@pytest.fixture
def shop_database(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('requested item',), ('unrelated item',)],
        )


@pytest.mark.parametrize('path', ['/item', '/item2'])
def test_item_lookup_does_not_allow_name_to_change_sql_predicate(shop_database, path):
    client = app.test_client()

    benign = client.get(path, query_string={'name': 'requested item'})
    assert benign.get_json()['items'] == [[1, 'requested item']]

    injected = client.get(path, query_string={'name': "' OR 1=1 -- "})
    assert injected.get_json()['items'] == [], 'SQL predicate injection returned unrelated items'
