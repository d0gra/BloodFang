import csv
import os
import subprocess

from django.core.mail import send_mail
from django.http import HttpResponse
from flask import Flask, make_response, render_template_string, request

app = Flask(__name__)


@app.route("/hello")
def hello():
    name = request.args.get("name")
    # expect: py.ssti
    return render_template_string("Hello " + name)


@app.route("/page")
def page():
    who = request.args.get("who")
    # expect: py.xss.reflected
    return make_response("<h1>Hi " + who + "</h1>")


@app.route("/user/<uid>")
def user(uid):
    # expect: py.xss.reflected
    return f"<div>{uid}</div>"


def django_view(request):
    q = request.GET.get("q")
    # expect: py.xss.reflected
    return HttpResponse("<p>You searched " + q)


def lambda_handler(event, context):
    table = boto3.resource("dynamodb").Table("users")
    # expect: py.injection.nosql
    return table.scan(ScanFilter=event["filter"])


def search(request):
    q = request.json
    # expect: py.injection.nosql
    return db.users.find(q)


def export(request):
    w = csv.writer(open("out.csv", "w"))
    name = request.POST.get("name")
    # expect: py.injection.csv
    w.writerow([name, "x"])


def price(request):
    p = request.GET.get("price")
    # expect: py.injection.nan
    return float(p) < 10


def mail(request):
    body = request.POST.get("body")
    # expect: py.injection.email-html
    send_mail("hi", "text", "a@b.c", ["d@e.f"], html_message=body)


def twiml(request):
    msg = request.POST.get("msg")
    # expect: py.injection.xml-string
    return "<Response><Say>%s</Say></Response>" % msg


def save(request):
    note = request.POST.get("note")
    with open("notes.txt", "a") as fh:
        # expect: py.file.write-request-data
        fh.write(note)


def backup():
    target = os.environ.get("BACKUP_DIR")
    # expect: py.injection.os-command-env
    subprocess.call("tar czf /tmp/b.tgz " + target, shell=True)


def reset_link(request):
    # expect: py.injection.host-header
    return "https://" + request.get_host() + "/reset?t=1"


def signup(request):
    # expect: py.mass-assignment
    User.objects.create(**request.POST)


@app.route("/greet2", methods=["POST"])
def greet2():
    name = request.form.get("name", "")
    page = ""
    page += f"<p>Hello {name}</p>"
    # expect: py.xss.reflected
    return page
