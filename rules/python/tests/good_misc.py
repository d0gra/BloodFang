import ast
import json
import logging
import os
import subprocess

import boto3
import jwt
from defusedxml import ElementTree as DET

log = logging.getLogger(__name__)
config.set_default_csrf_options(require_csrf=True)
claims = jwt.decode(token, key, algorithms=["HS256"])
tok = jwt.encode({"sub": uid}, os.environ["JWT_KEY"], algorithm="HS256")
tree = DET.fromstring(body)
import xml.etree.ElementTree as ET
safe_tree = ET.fromstring(body)  # the standard library no longer resolves external entities
os.chmod("/srv/app/data.db", 0o600)
log.info("login ok for %s", user)
value = ast.literal_eval(text)
subprocess.run(["convert", src, "out.png"])
obj = json.loads(blob)


def connect(host, user, password):
    pass


s3 = boto3.client("s3")
