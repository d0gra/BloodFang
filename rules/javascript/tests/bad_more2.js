const express = require("express");
const libxml = require("libxmljs");
const crypto = require("crypto");
const jwt = require("jsonwebtoken");
const app = express();

app.get("/login", (req, res) => {
  const name = req.query.name;
  // expect: js.log-injection
  console.log("login attempt for", name);
  res.send("ok");
});

app.post("/xml", (req, res) => {
  // expect: js.xxe.libxml2-noent
  const doc = libxml.parseXml(req.body.xml, { flags: libxml.XML_PARSE_NOENT });
  res.send(doc.toString());
});

app.get("/go", (req, res) => {
  const redirectUrl = req.query.url;
  // expect: js.redirect.substring-allowlist
  if (redirectUrl.includes(allowedHost)) {
    res.redirect(redirectUrl);
  }
});

app.get("/reset", (req, res) => {
  // expect: js.crypto.token-from-public-data
  if (req.query.token == md5(req.query.login)) {
    res.send("reset");
  }
});

app.get("/ldap", (req, res) => {
  // expect: js.injection.ldap-filter
  const filter = `(uid=${req.query.user})`;
  client.search("dc=example", { filter }, () => {});
});

// expect: js.jwt.none-in-options
const opts = { algorithms: ["HS256", "none"] };

app.get("/notes", (req, res) => {
  const f = req.query.f;
  // expect: js.injection.nosql-where
  db.collection("notes").find({ $where: "this.owner == '" + f + "'" });
});

app.listen(3000);
