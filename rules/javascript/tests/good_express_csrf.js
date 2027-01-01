const express = require("express");
const lusca = require("lusca");
const app = express();
app.use(express.urlencoded({ extended: false }));
app.use(lusca.csrf());
app.post("/transfer", (req, res) => res.send("ok"));
