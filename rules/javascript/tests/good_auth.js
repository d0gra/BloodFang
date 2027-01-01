const jwt = require("jsonwebtoken");
const crypto = require("crypto");
const session = require("express-session");

jwt.verify(token, key, { algorithms: ["HS256"] });
const t = jwt.sign({ sub: id }, process.env.JWT_KEY);

function whoami(token) {
  const ok = jwt.verify(token, process.env.JWT_KEY, { algorithms: ["HS256"] });
  const claims = jwt.decode(token);
  return claims.sub;
}

app.use(expressjwt({ secret: process.env.KEY, algorithms: ["HS256"], isRevoked: checkRevoked }));
app.use(session({ secret: process.env.S, cookie: { secure: true, httpOnly: true, sameSite: "lax" } }));
const c1 = crypto.createCipheriv("aes-256-gcm", key, iv);
const d1 = crypto.createDecipheriv("aes-256-gcm", key, iv, { authTagLength: 16 });
const resetToken = crypto.randomBytes(32).toString("hex");
const shuffle = Math.random() - 0.5;
const agent = new https.Agent({ minVersion: "TLSv1.2" });
const ws = new WebSocket("wss://chat.example.com/socket");
