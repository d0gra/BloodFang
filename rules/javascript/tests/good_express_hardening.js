const express = require("express");
const session = require("express-session");
const path = require("path");
const pug = require("pug");
const app = express();

app.use(session({
  secret: process.env.SESSION_SECRET,
  cookie: { secure: true, httpOnly: true, sameSite: "lax" }
}));

app.get("/", (req, res) => {
  res.sendFile(path.resolve("public/", "index.html"));
});

app.get("/files/:name", (req, res) => {
  res.sendFile(req.params.name, { root: "ftp" });
});

const page = pug.compile("div hello");

module.exports = {
    cookieSecret: process.env.COOKIE_SECRET,
    sessionKey: "${SESSION_KEY}",
};
