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

test("single-pass particle colours preserve the two separate rounding steps", () => {
  for (const layer of ["speed", "level", "salinity", "mixing", "depth", "temperature", "sediment", "plain", "contaminant"] as const) {
    for (const c of [-0.1, 0, 0.37, 0.5, 0.99, 1, 1.1]) {
      for (const v of [NaN, Infinity, -2, 0, 0.001, 0.0789, 0.47, 1.123, 13.3, 18, 54.2, 1000]) {
        assert.equal(colour(layer, v, c), fade(colour(layer, v), c));
      }
    }
  }
});
