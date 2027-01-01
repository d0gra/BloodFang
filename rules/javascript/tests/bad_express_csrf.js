const express = require("express");
// expect: js.express.no-csrf-middleware
const app = express();
app.use(express.urlencoded({ extended: false }));
// app.use(csrf());
app.post("/transfer", (req, res) => res.send("ok"));
