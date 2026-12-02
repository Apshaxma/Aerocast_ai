const { test } = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");

test("an absent calendar day occupies space and breaks the observed line", () => {
  const context = vm.createContext({ fetch: () => new Promise(() => {}) });
  vm.runInContext(fs.readFileSync("aerocast/static/app.js", "utf8"), context);
  const rows = ["2020-01-01", "2020-01-02", "2020-01-05"].map(Date => ({ Date, AQI: 10 }));
  const svg = context.chart(rows, "AQI");
  assert.match(svg, /M45,[\d.]+ L295,[\d.]+ M1045,[\d.]+/);
});
