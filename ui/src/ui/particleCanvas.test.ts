import { test } from "node:test";
import assert from "node:assert/strict";
import {
  MIN_VISIBLE_LOG_MGL,
  lerpClamped,
  mercatorX,
  mercatorY,
  pollutantAlphaAt,
  pollutantHexAt,
  volumeShapeFor,
} from "./particleCanvas.ts";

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

test("pollutant alpha hides sub-detection trace floor and ramps smoothly toward core", () => {
  assert.equal(pollutantAlphaAt(MIN_VISIBLE_LOG_MGL - 0.1), 0);
  assert.equal(pollutantAlphaAt(NaN), 0);
  const aEdge = pollutantAlphaAt(MIN_VISIBLE_LOG_MGL);
  const aMid = pollutantAlphaAt(-2.0);
  const aCore = pollutantAlphaAt(0.0);
  assert.ok(aEdge > 0 && aEdge <= 0.08);
  assert.ok(aMid > aEdge && aMid < aCore);
  assert.ok(aCore > 0.85 && aCore <= 0.92);
});

test("volumeShapeFor assigns circle, triangle, and square markers by water-volume tier", () => {
  assert.equal(volumeShapeFor("line", 120), 0);
  assert.equal(volumeShapeFor("channel", 90), 0);
  assert.equal(volumeShapeFor("channel", 320), 1);
  assert.equal(volumeShapeFor("pool", 0), 1);
  assert.equal(volumeShapeFor("mesh", 3.5), 1);
  assert.equal(volumeShapeFor("mesh", 18.0), 2);
});
