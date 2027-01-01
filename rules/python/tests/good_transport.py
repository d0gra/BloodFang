import ssl
import urllib.request

import paramiko
import requests

r = requests.get("https://api.example.com/items")
r3 = requests.get("http://localhost:8080/health")
ctx = ssl.create_default_context()
s = socket.socket()
s.bind(("127.0.0.1", 8080))
client = paramiko.SSHClient()
client.load_system_host_keys()
client.set_missing_host_key_policy(paramiko.RejectPolicy())
data = urllib.request.urlopen("https://example.com/feed").read()
