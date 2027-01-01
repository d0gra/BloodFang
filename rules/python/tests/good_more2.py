import logging
import traceback
from aiohttp import web
from flask import Flask, request
from lxml import etree

app = Flask(__name__)
web_app = web.Application(middlewares=[csrf_middleware, auth_middleware])


@app.route("/user")
def user():
    uid = int(request.args.get("id"))
    tree = etree.parse("users.xml")
    rows = tree.xpath("//user[@id=$uid]", uid=uid)
    return str(len(rows))


@app.route("/boom")
def boom():
    try:
        run()
    except Exception:
        logging.error(traceback.format_exc())
        return "Something went wrong", 500
