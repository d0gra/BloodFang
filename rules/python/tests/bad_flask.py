import jinja2
from flask import Flask, Markup, render_template_string, send_file, url_for
from flask_cors import CORS

app = Flask(__name__)
# expect: py.flask.hardcoded-secret-key
app.config["SECRET_KEY"] = "dev-key-123"
# expect: py.flask.hardcoded-config
app.config["DEBUG"] = True
# expect: py.flask.csrf-disabled
app.config["WTF_CSRF_ENABLED"] = False
# expect: py.web.cors-wildcard
CORS(app, origins="*", supports_credentials=True)


@app.route("/download/<name>")
def download(name):
    # expect: py.flask.send-file-param
    return send_file("/srv/files/" + name)


@app.route("/greet")
def greet(resp, tpl):
    # expect: py.flask.url-for-external
    link = url_for("index", _external=True)
    # expect: py.web.insecure-cookie
    resp.set_cookie("session", sid)
    # expect: py.flask.render-template-string
    render_template_string(tpl)
    # expect: py.web.markup-unescape
    return Markup(user_bio)


# expect: py.jinja.autoescape-off
env = jinja2.Environment(loader=loader, autoescape=False)

if __name__ == "__main__":
    # expect: py.flask.run-exposed
    app.run(host="0.0.0.0", port=5000)
