import json
import sys

# expect: ai.hook-unchecked-json
data = json.load(sys.stdin)
# expect: ai.hook-unchecked-path-python
content = open(data["file_path"]).read()
