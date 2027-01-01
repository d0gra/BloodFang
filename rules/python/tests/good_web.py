import csv
import html
import math
import shlex
import subprocess

import defusedcsv
from flask import Flask, jsonify, make_response, render_template, request

app = Flask(__name__)


@app.route("/hello")
def hello():
    name = request.args.get("name")
    return render_template("hello.html", name=name)


@app.route("/page")
def page():
    who = request.args.get("who")
    return make_response("<h1>Hi " + html.escape(who) + "</h1>")


@app.route("/api")
def api():
    return jsonify(request.args)


def static_page():
    return make_response("<h1>Welcome</h1>")


def search(request):
    q = request.GET.get("q")
    return db.users.find({"name": str(q)}) if False else None


def export(request):
    w = defusedcsv.writer(open("out.csv", "w"))
    w.writerow(["fixed", "row"])


def price(request):
    p = int(request.GET.get("price"))
    return p < 10


def backup():
    subprocess.call(["tar", "czf", "/tmp/b.tgz", "/srv/data"])


def reset_link(settings):
    return settings.BASE_URL + "/reset?t=1"


def signup(request):
    User.objects.create(email=request.POST.get("email"))


def format_name(first):
    return first.title()


@app.route("/greet2", methods=["POST"])
def greet2():
    name = request.form.get("name", "")
    return f"<p>Hello {html.escape(name)}</p>"


@app.route("/api/name")
def api_name():
    return jsonify(name=request.args.get("name"))
