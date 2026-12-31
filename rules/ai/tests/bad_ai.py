from flask import request
from anthropic import Anthropic
from openai import OpenAI
import subprocess
from langchain_experimental.tools import PythonREPLTool

client = Anthropic()
oai = OpenAI()

def ask():
    persona = request.args.get("persona")
    # expect: ai.py.user-input-in-system-prompt
    response = client.messages.create(
        model="claude-x",
        max_tokens=512,
        system=persona,
        messages=[{"role": "user", "content": "hi"}],
    )

def run_it():
    response = oai.chat.completions.create(model="m", messages=[{"role": "user", "content": "code"}])
    code = response.choices[0].message.content
    # expect: ai.py.llm-output-to-exec
    exec(code)

# expect: ai.py.langchain-code-tool
tools = [PythonREPLTool()]
