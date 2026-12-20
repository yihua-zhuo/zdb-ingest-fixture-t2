import os
import sqlite3
import subprocess
from urllib.parse import urlsplit

from flask import Flask, abort, redirect, request

app = Flask(__name__)


@app.route('/ping')
def ping():
    host = request.args.get('host', '')
    result = subprocess.run(["ping", "-c", "1", "--", host], capture_output=True, text=True)
    return result.stdout


@app.route('/item')
def item():
    name = request.args.get('name', '')
    conn = sqlite3.connect('shop.db')
    rows = conn.execute("SELECT id, name FROM items WHERE name = ?", (name,)).fetchall()
    return {'items': rows}


@app.route('/file')
def read_file():
    name = request.args.get('name', '')
    docs_dir = os.path.realpath('docs')
    path = os.path.realpath(os.path.join(docs_dir, name))
    if os.path.commonpath([docs_dir, path]) != docs_dir:
        abort(403)
    with open(path) as fh:
        return fh.read()


@app.route('/calc')
def calc():
    expr = request.args.get('expr', '0')
    return str(eval(expr))


@app.route('/item2')
def item2():
    name = request.args.get('name', '')
    conn = sqlite3.connect('shop.db')
    rows = conn.execute("SELECT id, name FROM items WHERE name = ?", (name,)).fetchall()
    return {'items': rows}


@app.route('/go')
def go():
    target = request.args.get('next', '/')
    parsed_target = urlsplit(target)
    if (
        parsed_target.scheme
        or parsed_target.netloc
        or not parsed_target.path.startswith('/')
        or parsed_target.path.startswith('//')
        or '\\' in parsed_target.path
    ):
        target = '/'
    return redirect(target)
