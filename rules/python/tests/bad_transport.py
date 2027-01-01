import ftplib
import socket
import ssl
import urllib.request

import paramiko
import requests
from distributed.security import Security

# expect: py.transport.cleartext-http
r = requests.get("http://api.example.com/items")
# expect: py.transport.cleartext-auth
r2 = requests.post("http://api.example.com/login", auth=("u", p))
# expect: py.transport.cleartext-protocol
f = ftplib.FTP("files.example.com")
# expect: py.tls.weak-version
ctx = ssl.SSLContext(ssl.PROTOCOL_TLSv1)
# expect: py.tls.custom-ciphers
ctx.set_ciphers("ALL")
s = socket.socket()
# expect: py.network.bind-all-interfaces
s.bind(("0.0.0.0", 8080))
client = paramiko.SSHClient()
# expect: py.ssh.auto-add-host-key
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
# expect: py.network.unencrypted-cluster
sec = Security(require_encryption=False)
# expect: py.network.http-in-dynamic-urllib
data = urllib.request.urlopen(url).read()
