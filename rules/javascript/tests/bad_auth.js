const jwt = require("jsonwebtoken");
const crypto = require("crypto");
const session = require("express-session");
const { expressjwt } = require("express-jwt");
const argon2 = require("argon2");

// expect: js.jwt.none-algorithm
jwt.verify(token, key, { algorithms: ["HS256", "none"] });
// expect: js.jwt.hardcoded-secret
const t = jwt.sign({ sub: id }, "my-secret-key");

function whoami(token) {
  // expect: js.jwt.decode-without-verify
  const claims = jwt.decode(token);
  return claims.sub;
}

// expect: js.jwt.sensitive-payload
const t2 = jwt.sign(user, process.env.KEY);
// expect: js.jwt.not-revoked
app.use(expressjwt({ secret: process.env.KEY, algorithms: ["HS256"] }));
// expect: js.session.insecure-cookie
app.use(session({ secret: process.env.S, resave: false }));
// expect: js.crypto.weak-cipher
const c1 = crypto.createCipheriv("des-ede3-cbc", key, iv);
// expect: js.crypto.cipher-without-iv
const c2 = crypto.createCipher("aes-256-cbc", password);
// expect: js.crypto.gcm-no-tag-length
const d1 = crypto.createDecipheriv("aes-256-gcm", key, iv);
// expect: js.crypto.insecure-random
const resetToken = Math.random().toString(36).slice(2);
// expect: js.crypto.md5-password
const h = crypto.createHash("md5").update(password).digest("hex");
// expect: js.crypto.argon2-weak-type
await argon2.hash(pw, { type: argon2.argon2i });
// expect: js.tls.insecure
const agent = new https.Agent({ minVersion: "TLSv1" });
// expect: js.transport.cleartext
const ws = new WebSocket("ws://chat.example.com/socket");
// expect: js.db.unencrypted-connection
const db = mysql.createConnection({ host: h, user: u, ssl: false });
