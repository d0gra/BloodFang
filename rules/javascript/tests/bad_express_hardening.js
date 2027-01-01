const express = require("express");
const session = require("express-session");
const path = require("path");
const pug = require("pug");
const app = express();

// expect: js.express.session-hardcoded-secret
app.use(session({ secret: "keyboard cat", resave: false, saveUninitialized: true }));

// expect: js.express.session-cookie-not-secure
app.use(session({
  secret: process.env.SESSION_SECRET,
  cookie: { httpOnly: true }
}));

app.get("/files/:name", (req, res) => {
  // expect: js.express.sendfile-variable
  res.sendFile(path.resolve("ftp/", req.params.name));
});

function render(subtitles) {
  const template = "div " + subtitles;
  // expect: js.template.compile-variable
  return pug.compile(template)();
}

module.exports = {
    // expect: js.config.hardcoded-signing-secret
    cookieSecret: "fake_cookie_sign_value",
};
