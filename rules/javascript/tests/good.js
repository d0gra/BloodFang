const express = require("express");
const { execFile } = require("child_process");
const crypto = require("crypto");
const path = require("path");
const axios = require("axios");

const app = express();

app.get("/ping", (req, res) => {
  const host = req.query.host;
  execFile("ping", ["-c", "1", host], (err, out) => res.send(String(out)));
});

app.get("/calc", (req, res) => {
  const n = Number(req.query.n);
  res.json({ result: n * 2 });
});

app.get("/user", (req, res) => {
  const id = req.params.id;
  db.query("SELECT * FROM users WHERE id = ?", [id], (err, rows) => res.json(rows));
});

app.get("/hello", (req, res) => {
  res.json({ greeting: "Hello " + req.query.name });
});

app.get("/file", (req, res) => {
  const name = path.basename(req.query.name);
  res.sendFile(name, { root: "/srv/files" });
});

app.get("/go", (req, res) => {
  res.redirect("/home");
});

app.get("/fetch", async (req, res) => {
  const r = await axios.get("https://api.example.com/status");
  res.json(r.data);
});

function showGreeting() {
  const who = location.hash.slice(1);
  document.getElementById("greeting").textContent = "Hi " + who;
}

function fingerprint(data) {
  return crypto.createHash("sha256").update(data).digest("hex");
}

app.listen(3000);
