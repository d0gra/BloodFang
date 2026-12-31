import hashlib
import os
import pickle
import sqlite3
import subprocess
import tempfile

import requests
import yaml
from flask import Flask, redirect, render_template_string, request, send_file

app = Flask(__name__)


@app.route("/ping")
def ping():
    host = request.args.get("host")
    # expect: py.injection.os-command
    return subprocess.check_output("ping -c 1 " + host, shell=True)


@app.route("/lookup", methods=["POST"])
def lookup():
    name = request.form["name"]
    # expect: py.injection.os-command
    os.system("nslookup " + name)
    return "ok"


@app.route("/user")
def user():
    uid = request.args.get("id")
    cur = sqlite3.connect("db.sqlite").cursor()
    # expect: py.injection.sql
    # expect: py.injection.sql-string-format
    cur.execute("SELECT * FROM users WHERE id = '%s'" % uid)
    return str(cur.fetchall())


@app.route("/search")
def search():
    term = request.args.get("q")
    cur = sqlite3.connect("db.sqlite").cursor()
    # expect: py.injection.sql
    # expect: py.injection.sql-string-format
    cur.execute(f"SELECT * FROM items WHERE name LIKE '%{term}%'")
    return str(cur.fetchall())


@app.route("/calc")
def calc():
    expr = request.args.get("expr")
    # expect: py.injection.code
    return str(eval(expr))


@app.route("/hello")
def hello():
    name = request.args.get("name", "")
    # expect: py.injection.code
    return render_template_string("Hello " + name)


@app.route("/load", methods=["POST"])
def load():
    data = request.get_data()
    # expect: py.deserialization.untrusted
    return str(pickle.loads(data))


def read_config(path):
    with open(path) as fh:
        # expect: py.deserialization.yaml-load
        return yaml.load(fh)


@app.route("/file")
def read_file():
    name = request.args.get("name")
    # expect: py.path-traversal
    return send_file(os.path.join("/srv/files", name))


@app.route("/fetch")
def fetch():
    url = request.args.get("url")
    # expect: py.ssrf
    return requests.get(url, timeout=5).text


@app.route("/go")
def go():
    target = request.args.get("next")
    # expect: py.open-redirect
    return redirect(target)


def fingerprint(data):
    # expect: py.crypto.weak-hash
    return hashlib.md5(data).hexdigest()


def insecure_call():
    # expect: py.tls.verify-disabled
    return requests.get("https://example.internal", verify=False)


def scratch_name():
    # expect: py.tempfile.mktemp
    return tempfile.mktemp()


if __name__ == "__main__":
    # expect: py.flask.debug-enabled
    app.run(debug=True)
