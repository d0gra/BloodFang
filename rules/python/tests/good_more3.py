import secrets

import ldap3
from ldap3.utils.conv import escape_filter_chars
from flask import Flask, request, session

app = Flask(__name__)


@app.route("/people", methods=["POST"])
def people():
    name = escape_filter_chars(request.form.get("name", ""))
    conn = ldap3.Connection(server)
    conn.search("dc=example,dc=org", f"(uid={name})")
    return "done"


@app.route("/remember", methods=["POST"])
def remember():
    session["remember_token"] = secrets.token_urlsafe(32)
    return "ok"


@app.route("/lookup", methods=["POST"])
def lookup():
    box = {}
    box["a"] = "fixed"
    box["b"] = request.form.get("q", "")
    picked = box["a"]
    conn.search("dc=example,dc=org", f"(cn={picked})")
    num = 86
    if 7 * 42 - num > 200:
        other = "always"
    else:
        other = request.form.get("q", "")
    conn.search("dc=example,dc=org", f"(cn={other})")
    value = "This should never happen"
    if "should" not in value:
        value = request.form.get("q", "")
    conn.search("dc=example,dc=org", f"(cn={value})")
    third = "ok" if num > 10 else request.form.get("q", "")
    conn.search("dc=example,dc=org", f"(cn={third})")
    return "ok"
