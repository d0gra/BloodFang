import cohere
co = cohere.ClientV2()
# expect: ai.provider-safety-off
resp = co.chat(model="command-r", messages=msgs, safety_mode="OFF")
