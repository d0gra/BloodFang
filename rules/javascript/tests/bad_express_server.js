const express = require("express");
// expect: js.express.x-powered-by
const app = express();
app.get("/", (req, res) => res.send("hi"));
app.listen(8080);
