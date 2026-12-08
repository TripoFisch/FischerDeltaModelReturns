import { test } from "node:test";
import assert from "node:assert/strict";
import { lerpClamped, mercatorX, mercatorY, pollutantHexAt } from "./particleCanvas.ts";

test("Web Mercator closed-form pixel offsets match standard tile coordinates", () => {
  const world = 512 * 2 ** 10;
  assert.equal(mercatorX(0, world), world / 2);
  assert.equal(mercatorX(-180, world), 0);
  assert.equal(mercatorX(180, world), world);
  assert.ok(Math.abs(mercatorY(0, world) - world / 2) < 1e-9);
  // Higher northern latitude maps to smaller screen Y (north is up).
  assert.ok(mercatorY(38.0, world) < mercatorY(37.5, world));
});

test("zoom radius interpolation clamps outside [6, 12] and scales linearly within", () => {
  assert.equal(lerpClamped(4, 6, 12, 0.8, 2.5), 0.8);
  assert.equal(lerpClamped(6, 6, 12, 0.8, 2.5), 0.8);
  assert.ok(Math.abs(lerpClamped(9, 6, 12, 0.8, 2.5) - 1.65) < 1e-12);
  assert.equal(lerpClamped(14, 6, 12, 0.8, 2.5), 2.5);
});

test("pollutant concentration ramp fades toward neutral as certainty drops", () => {
  assert.equal(pollutantHexAt(-6, 1).toLowerCase(), "#5b2a86");
  assert.equal(pollutantHexAt(0, 1).toLowerCase(), "#fde74c");
  assert.equal(pollutantHexAt(-3, 0).toLowerCase(), "#9aa7b4");
});
