import importlib
import logging
import logging.config
import os
import pickle
import pty
import re
import subprocess
import xml.etree.ElementTree as ET

import boto3
import docker
import jwt
from pyramid.authentication import AuthTktAuthenticationPolicy

log = logging.getLogger(__name__)

# expect: py.pyramid.csrf-disabled
config.set_default_csrf_options(require_csrf=False)
# expect: py.pyramid.insecure-auth-cookie
policy = AuthTktAuthenticationPolicy("s3cr3t-value")
# expect: py.jwt.none-algorithm
claims = jwt.decode(token, key, algorithms=["HS256", "none"])
# expect: py.jwt.unverified
claims2 = jwt.decode(token, options={"verify_signature": False})
# expect: py.jwt.hardcoded-secret
tok = jwt.encode({"sub": uid}, "super-secret", algorithm="HS256")
# expect: py.jwt.sensitive-payload
tok2 = jwt.encode({"user": u, "password": pw}, key)
tree = ET.fromstring(body)
sax_parser = xml.sax.make_parser()
# expect: py.xml.unsafe-parser
sax_parser.setFeature(xml.sax.handler.feature_external_ges, True)
# expect: py.file.world-writable
os.chmod("/srv/app/data.db", 0o777)
# expect: py.logging.listen
t = logging.config.listen(9999)
# expect: py.logging.secret
log.info("login ok for %s with password %s", user, password)
# expect: py.import.non-literal
mod = importlib.import_module(plugin_name)
# expect: py.exec.dynamic
result = eval(expression)
# expect: py.exec.dangerous-globals
fn = globals()[action]
# expect: py.process.shell-true
subprocess.run("convert " + src + " out.png", shell=True)
# expect: py.process.joined-args
subprocess.call(" ".join(args), shell=True)
# expect: py.process.wildcard
os.system("tar czf backup.tgz *")
# expect: py.process.reverse-shell
pty.spawn("/bin/sh")
# expect: py.deserialization.any
obj = pickle.loads(blob)


# expect: py.hardcoded.password-default
def connect(host, user="admin", password="hunter22"):
    pass


# expect: py.hardcoded.cloud-credentials
s3 = boto3.client("s3", aws_access_key_id="AKIAEXAMPLEEXAMPLE", aws_secret_access_key=secret)
client = docker.from_env()
# expect: py.docker.privileged-or-arbitrary
client.containers.run(image_name, privileged=True)
# expect: py.redos
pat = re.compile(r"^(a+)+$")


def sax_entities(data):
    from xml.sax import make_parser
    from xml.sax.handler import feature_external_ges
    parser = make_parser()
    # expect: py.xml.unsafe-parser
    parser.setFeature(feature_external_ges, True)
    return parser

import re


def check_mail(email):
    # expect: py.redos
    return re.search(
        r"^([0-9a-z]([-.\w]*[0-9a-z])*@([0-9a-z][-\w]*[0-9a-z]\.)+[a-z]{2,9})$", email)
