const cp = require("child_process");

async function render(page, data) {
  return page.evaluate((d) => d.title, data);
}

async function shot(page) {
  await page.goto("https://example.com");
}

function convert(file) {
  cp.execFile("convert", [file, "out.png"]);
}

function find(db, name) {
  return db.query("SELECT * FROM users WHERE name = ?", [name]);
}
