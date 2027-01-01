import random

import ldap3
from flask import Flask, request, session

app = Flask(__name__)


@app.route("/people", methods=["POST"])
def people():
    name = request.form.get("name")
    if not name:
        name = ""
    query = f"(&(objectclass=person)(uid={name}))"
    conn = ldap3.Connection(server)
    # expect: py.injection.ldap
    conn.search("dc=example,dc=org", query, attributes=ldap3.ALL_ATTRIBUTES)
    return "done"


@app.route("/remember", methods=["POST"])
def remember():
    who = request.form.get("who", "")
    # expect: py.session.trust-boundary
    session["userid"] = who
    token = str(random.getrandbits(64))
    # expect: py.crypto.weak-random-stored
    session["remember_token"] = token
    return "ok"


@app.route("/lookup", methods=["POST"])
def lookup():
    box = {}
    box["a"] = "fixed"
    box["b"] = request.form.get("q", "")
    picked = box["b"]
    # expect: py.injection.ldap
    conn.search("dc=example,dc=org", f"(cn={picked})")
    return "ok"
