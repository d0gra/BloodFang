const express = require("express");
const serialize = require("node-serialize");
const libxmljs = require("libxmljs");
const app = express();

app.post("/login", async (req, res) => {
  // expect: js.injection.nosql
  const user = await User.findOne({ name: req.body.name, password: req.body.password });
  res.json(user);
});

function showSearch() {
  const q = new URLSearchParams(location.search).get("q");
  // expect: js.xss.dom-jquery
  $("#results").html("You searched " + q);
  // expect: js.xss.dom-sinks
  document.getElementById("f").setAttribute("src", q);
}

app.get("/find", (req, res) => {
  // expect: js.regex-injection
  const re = new RegExp(req.query.pattern);
  // expect: js.header-injection
  res.setHeader("Access-Control-Allow-Origin", req.headers.origin);
  res.send("ok");
});

app.put("/profile", (req, res) => {
  // expect: js.mass-assignment
  Object.assign(currentUser, req.body);
});

app.post("/restore", (req, res) => {
  // expect: js.deserialization
  const obj = serialize.unserialize(req.cookies.profile);
});

app.post("/xml", (req, res) => {
  // expect: js.xxe
  const doc = libxmljs.parseXml(req.body, { noent: true });
});

app.get("/log", (req, res) => {
  // expect: js.log-or-format-injection
  console.log(req.query.msg, "from client");
});
