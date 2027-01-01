import Anthropic from "@anthropic-ai/sdk";
import OpenAI from "openai";
import { execSync } from "child_process";

const anthropic = new Anthropic();
const openai = new OpenAI();

app.post("/chat", async (req, res) => {
  const persona = req.body.persona;
  const msg = await anthropic.messages.create({
    model: "claude-x",
    max_tokens: 512,
    // expect: ai.js.user-input-in-system-prompt
    system: persona,
    messages: [{ role: "user", content: "hi" }],
  });
  res.json(msg);
});

async function run() {
  const completion = await openai.chat.completions.create({ model: "m", messages: [] });
  const cmd = completion.choices[0].message.content;
  // expect: ai.js.llm-output-to-exec
  execSync(cmd);
}
