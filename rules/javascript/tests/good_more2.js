const express = require("express");
const helmet = require("helmet");
const app = express();
app.use(helmet());
const re = /^(\d{4})-(\d{2})$/;
app.get("/p", (req, res) => {
  const period = req.query.p;
  const m = re.exec(period);
  const n = /^[a-z]+$/.test(period);
  console.log("report requested");
  const opts = { algorithms: ["HS256"] };
  if (req.query.url === allowedHost) { res.redirect("/home"); }
  window.location.href = "/home";
  res.json({ ok: !!m && n });
});
app.listen(3000);
