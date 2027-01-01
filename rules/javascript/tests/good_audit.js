const cp = require("child_process");
const express = require("express");
const cors = require("cors");
const app = express();

parent.postMessage({ ok: 1 }, "https://app.example.com");
window.addEventListener("message", function (e) {
  if (e.origin !== "https://app.example.com") return;
  run(e.data);
});
const out = JSON.parse(userExpr);
cp.execFile("convert", [file, "out.png"]);
const v = buf.readUInt32LE(off);

function setPath(obj, path, value) {
  const keys = path.split(".");
  if (keys[0] === "__proto__" || keys[0] === "constructor") return;
  obj[keys[0]][keys[1]] = value;
}

const re = new RegExp("^[a-z]+$");
const plugin = require("./plugins/default");
const safe = escapeHtml(input);
el.textContent = item.name;
localStorage.setItem("theme", "dark");
app.use(cors({ origin: ["https://app.example.com"] }));
const corsOrigin = /^https:\/\/app\.example\.com$/;
await page.goto("https://example.com/report");
const ajv = new Ajv();

function safeMerge(target, source) {
    for (let key in source) {
        if (key === '__proto__' || key === 'constructor') continue;
        if (typeof source[key] === 'object') {
            safeMerge(target[key], source[key]);
        } else {
            target[key] = source[key];
        }
    }
    return target;
}
