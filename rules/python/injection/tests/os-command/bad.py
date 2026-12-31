import os
import subprocess
from flask import Flask, request

app = Flask(__name__)


@app.route("/ping")
def ping():
    host = request.args.get("host")
    # expect: py.injection.os-command
    return subprocess.check_output("ping -c 1 " + host, shell=True)


@app.route("/lookup")
def lookup():
    name = request.form["name"]
    # expect: py.injection.os-command
    os.system("nslookup " + name)
    return "ok"
