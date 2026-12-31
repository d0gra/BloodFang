import os
import pickle
import sqlite3
import subprocess
from flask import Flask, request

app = Flask(__name__)


@app.route("/ping")
def ping():
    host = request.args.get("host")
    return subprocess.check_output("ping -c 1 " + host, shell=True)


@app.route("/user")
def user():
    uid = request.args.get("id")
    conn = sqlite3.connect("db.sqlite")
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = '%s'" % uid)
    return str(cur.fetchall())


@app.route("/load")
def load():
    data = request.get_data()
    return str(pickle.loads(data))


@app.route("/file")
def read_file():
    name = request.args.get("name")
    with open(os.path.join("/srv/files", name)) as fh:
        return fh.read()


if __name__ == "__main__":
    app.run(debug=True)
