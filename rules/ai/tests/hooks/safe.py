import json
import os
import sys

try:
    data = json.load(sys.stdin)
except ValueError:
    sys.exit(2)
path = os.path.realpath(data["tool_input"]["file_path"])
