import shlex
import subprocess
from flask import Flask, request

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
