import { test } from "node:test";
import assert from "node:assert/strict";
import { colour, fade, MISSING, NEUTRAL } from "./layers.ts";

test("scientific colour thresholds and missing data stay distinct", () => {
  assert.equal(colour("speed", 0.01), "#0072B2");
  assert.equal(colour("temperature", 13.3).toLowerCase(), "#009e73");
  assert.equal(colour("salinity", 2).toLowerCase(), "#009e73");
  assert.equal(colour("salinity", 18).toLowerCase(), "#e69f00");
  assert.equal(colour("depth", 0), "#D55E00");
  for (const x of [NaN, Infinity, -Infinity]) assert.equal(colour("salinity", x), MISSING);
  assert.equal(colour("plain", NaN), NEUTRAL);
});

test("certainty fading retains channel rounding, clamps and endpoint colours", () => {
  assert.equal(fade("#0072B2", 0.5), "#4d8db3");
  assert.equal(fade("#0072B2", 0), "#9aa7b4");
  assert.equal(fade("#0072B2", -1), "#9aa7b4");
  assert.equal(fade("#0072B2", 1), "#0072b2");
  assert.equal(fade("#0072B2", 2), "#0072b2");
  assert.equal(fade(MISSING, 1), MISSING);
});
