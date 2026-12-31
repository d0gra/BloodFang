const express = require("express");
const { exec } = require("child_process");
const crypto = require("crypto");
const fs = require("fs");
const axios = require("axios");
const https = require("https");

const app = express();

app.get("/ping", (req, res) => {
  const host = req.query.host;
  // expect: js.injection.os-command
  exec("ping -c 1 " + host, (err, out) => res.send(out));
});

app.get("/calc", (req, res) => {
  // expect: js.injection.code
  const result = eval(req.query.expr);
  res.json({ result });
});

app.get("/user", (req, res) => {
  const id = req.params.id;
  // expect: js.injection.sql
  db.query(`SELECT * FROM users WHERE id = ${id}`, (err, rows) => res.json(rows));
});

app.get("/hello", (req, res) => {
  const name = req.query.name;
  // expect: js.xss.reflected
  res.send("<h1>Hello " + name + "</h1>");
});

app.get("/file", (req, res) => {
  const name = req.query.name;
  // expect: js.path-traversal
  res.sendFile("/srv/files/" + name);
});

app.get("/go", (req, res) => {
  // expect: js.open-redirect
  res.redirect(req.query.next);
});

app.get("/fetch", async (req, res) => {
  // expect: js.ssrf
  const r = await axios.get(req.query.url);
  res.json(r.data);
});

function showGreeting() {
  const who = location.hash.slice(1);
  // expect: js.xss.dom
  document.getElementById("greeting").innerHTML = "Hi " + who;
}

function fingerprint(data) {
  // expect: js.crypto.weak-hash
  return crypto.createHash("md5").update(data).digest("hex");
}

const agent = new https.Agent({
  // expect: js.tls.verify-disabled
  rejectUnauthorized: false,
});

app.listen(3000);
