import traceback
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from flask import Flask, request
from lxml import etree

app = Flask(__name__)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        params = parse_qs(urlparse(self.path).query)
        target = params.get("next", [""])[0]
        # expect: py.header-injection, py.open-redirect
        self.send_header("Location", target)
        self.end_headers()


@app.route("/user")
def user():
    name = request.args.get("name")
    tree = etree.parse("users.xml")
    # expect: py.injection.xpath
    rows = tree.xpath("//user[name='" + name + "']")
    return str(len(rows))


@app.route("/boom")
def boom():
    try:
        run()
    except Exception:
        # expect: py.info.traceback-in-response
        return traceback.format_exc(), 500
