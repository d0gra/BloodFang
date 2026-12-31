const vm = require("vm");
const cp = require("child_process");

async function render(page, userScript) {
  // expect: js.audit.param-to-code
  return page.evaluate(userScript);
}

async function shot(page, url) {
  // expect: js.audit.param-to-url
  await page.goto(url);
}

function convert(file) {
  // expect: js.audit.param-to-shell
  cp.exec("convert " + file + " out.png");
}

function find(db, name) {
  // expect: js.audit.param-to-sql
  return db.query("SELECT * FROM users WHERE name = '" + name + "'");
}
