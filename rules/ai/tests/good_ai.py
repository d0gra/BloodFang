from flask import request
from anthropic import Anthropic

client = Anthropic()

def ask():
    question = request.args.get("q")
    response = client.messages.create(
        model="claude-x",
        max_tokens=512,
        system="You answer questions about our product.",
        messages=[{"role": "user", "content": question}],
    )
    print(response.content[0].text)
