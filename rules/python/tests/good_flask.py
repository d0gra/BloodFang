import os

import jinja2
from flask import Flask, render_template, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
CORS(app, origins=["https://app.example.com"])


@app.route("/download/<name>")
def download(name):
    return send_from_directory("/srv/files", name)


@app.route("/greet")
def greet(resp):
    resp.set_cookie("session", sid, secure=True, httponly=True, samesite="Lax")
    return render_template("greet.html")


env = jinja2.Environment(loader=loader, autoescape=jinja2.select_autoescape())

if __name__ == "__main__":
    app.run(host="127.0.0.1")
