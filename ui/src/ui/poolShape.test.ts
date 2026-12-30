import assert from "node:assert/strict";
import test from "node:test";
import { poolShape } from "./poolShape.ts";

const shell: [number, number][] = [[0, 0], [5, 0], [5, 5], [0, 5], [0, 0]];
const island: [number, number][] = [[1, 1], [1, 2], [2, 2], [1, 1]];
const lake: [number, number][] = [[6, 0], [7, 0], [6, 1], [6, 0]];

test("pool fill retains the island and separate water without adding another endpoint", () => {
  const polygons = [[shell, island], [lake]];
  assert.deepEqual(poolShape({ polygons, outline: [lake] }), { type: "MultiPolygon", coordinates: polygons });
  assert.equal(poolShape({ polygons: [[shell, island.slice(0, -1)]] }), null);
});

test("legacy water requires one closed ring", () => {
  assert.deepEqual(poolShape({ outline: [shell] })?.coordinates, [[shell]]);
  assert.equal(poolShape({ outline: [shell.slice(0, -1)] }), null);
  assert.equal(poolShape({ outline: [shell, island] }), null);
  assert.equal(poolShape({}), null);
});
