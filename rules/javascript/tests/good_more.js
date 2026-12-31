const express = require("express");
const app = express();

app.post("/login", async (req, res) => {
  const user = await User.findOne({ name: String(req.body.name) });
  res.json(user);
});

function showSearch() {
  const q = new URLSearchParams(location.search).get("q");
  $("#results").text("You searched " + q);
  document.getElementById("out").textContent = q;
}

app.get("/find", (req, res) => {
  const re = new RegExp(_.escapeRegExp(req.query.pattern));
  res.setHeader("Access-Control-Allow-Origin", "https://app.example.com");
  res.send("ok");
});

app.put("/profile", (req, res) => {
  currentUser.displayName = req.body.displayName;
});

app.get("/log", (req, res) => {
  console.log("%s from client", req.query.msg);
});
