const cp = require("child_process");
const express = require("express");
const serveIndex = require("serve-index");
const cors = require("cors");
const app = express();

// expect: js.postmessage.wildcard-target
parent.postMessage({ token: t }, "*");
// expect: js.postmessage.no-origin-check
window.addEventListener("message", function (e) { run(e.data); });
// expect: js.exec.dynamic-code
const out = eval(userExpr);
// expect: js.process.non-literal-command
cp.exec("convert " + file + " out.png");
// expect: js.buffer.no-assert
const v = buf.readUInt32LE(off, true);

function setPath(obj, path, value) {
  const keys = path.split(".");
  // expect: js.prototype-pollution
  obj[keys[0]][keys[1]] = value;
}

app.post("/do", (req, res) => {
  // expect: js.dynamic-method-call
  handlers[req.body.action](req, res);
});
// expect: js.non-literal-regexp
const re = new RegExp(term);
// expect: js.redos
const email = /^([a-zA-Z0-9]+)*@example\.com$/;
// expect: js.non-literal-require
const plugin = require(pluginName);
// expect: js.incomplete-sanitization
const safe = input.replace("<", "&lt;");
// expect: js.manual-html-escaping
const esc = s.replaceAll("<", "&lt;");
// expect: js.html-in-template-string
el.innerHTML = `<li>${item.name}</li>`;
// expect: js.html-join
const row = ["<td>", cell, "</td>"].join("");
// expect: js.template.escape-disabled
Mustache.escape = function (t) { return t; };
// expect: js.react.token-in-localstorage
localStorage.setItem("authToken", token);
// expect: js.angular.sce-disabled
$sceProvider.enabled(false);
// expect: js.angular.bypass-security
const trusted = sanitizer.bypassSecurityTrustHtml(comment);
// expect: js.express.directory-listing
app.use(serveIndex("public"));
// expect: js.express.method-override-before-csrf
app.use(methodOverride()); app.use(csrf());
// expect: js.cors.permissive
app.use(cors());
// expect: js.cors.regex-unescaped-dot
const corsOrigin = /^https:\/\/app.example.com$/;
// expect: js.headers.xss-protection-off
res.setHeader("X-XSS-Protection", "0");
// expect: js.headless.devtools-exposed
const browser = await puppeteer.launch({ args: ["--remote-debugging-port=9222"] });
// expect: js.headless.non-literal-input
await page.goto("http://" + host + "/report");
// expect: js.xml.entity-expansion
const doc = libxml.parseXml(body, { noent: true });
// expect: js.misc.risky-options
const ajv = new Ajv({ allErrors: true });

function deepMerge(target, source) {
    for (let key in source) {
        if (typeof source[key] === 'object') {
            if (!target[key]) target[key] = {};
            deepMerge(target[key], source[key]);
        } else {
            // expect: js.prototype-pollution.recursive-merge
            target[key] = source[key];
        }
    }
    return target;
}
