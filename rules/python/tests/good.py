import hashlib
import os
import shlex
import sqlite3
import subprocess
import tempfile

import requests
import yaml
from flask import Flask, redirect, render_template, request, send_file
from werkzeug.utils import secure_filename

app = Flask(__name__)


@app.route("/ping")
def ping():
    host = request.args.get("host")
    return subprocess.check_output(["ping", "-c", "1", host])


@app.route("/ping-quoted")
def ping_quoted():
    host = shlex.quote(request.args.get("host"))
    return subprocess.check_output("ping -c 1 " + host, shell=True)


def uptime():
    return subprocess.check_output("uptime", shell=True)


@app.route("/user")
def user():
    uid = request.args.get("id")
    cur = sqlite3.connect("db.sqlite").cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (uid,))
    return str(cur.fetchall())


@app.route("/page")
def page():
    n = int(request.args.get("n", "1"))
    cur = sqlite3.connect("db.sqlite").cursor()
    cur.execute("SELECT * FROM items LIMIT 10 OFFSET ?", (n * 10,))
    return str(cur.fetchall())


@app.route("/hello")
def hello():
    return render_template("hello.html", name=request.args.get("name"))


def read_config(path):
    with open(path) as fh:
        return yaml.safe_load(fh)


def read_config_explicit(path):
    with open(path) as fh:
        return yaml.load(fh, Loader=yaml.SafeLoader)


@app.route("/file")
def read_file():
    name = secure_filename(request.args.get("name"))
    return send_file(os.path.join("/srv/files", name))


@app.route("/fetch")
def fetch():
    return requests.get("https://api.example.com/status", timeout=5).text


@app.route("/go")
def go():
    return redirect("/home")


def fingerprint(data):
    return hashlib.sha256(data).hexdigest()


def cache_key(data):
    return hashlib.md5(data, usedforsecurity=False).hexdigest()


def scratch_file():
    return tempfile.NamedTemporaryFile(delete=False)


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
