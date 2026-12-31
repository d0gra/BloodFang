import Anthropic from "@anthropic-ai/sdk";

const anthropic = new Anthropic();

app.post("/chat", async (req, res) => {
  const question = req.body.question;
  const msg = await anthropic.messages.create({
    model: "claude-x",
    max_tokens: 512,
    system: "You answer questions about our product.",
    messages: [{ role: "user", content: question }],
  });
  res.json({ answer: msg.content[0].text });
});
