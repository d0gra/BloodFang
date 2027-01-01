import cohere
co = cohere.ClientV2()
resp = co.chat(model="command-r", messages=msgs, safety_mode="CONTEXTUAL")
