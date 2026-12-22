import sqlite3

from app import app


def test_item_lookups_do_not_disclose_catalog_for_predicate_input(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('catalog-item-alpha',), ('catalog-item-beta',)],
        )

    client = app.test_client()
    attack_input = "' OR 1=1 -- "
    catalog_names = ('catalog-item-alpha', 'catalog-item-beta')

    for route in ('/item', '/item2'):
        response = client.get(route, query_string={'name': attack_input})
        response_body = response.get_data(as_text=True)

        assert not any(name in response_body for name in catalog_names), (
            f'{route} exposed the warehouse catalog'
        )
