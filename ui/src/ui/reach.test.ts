import { test } from "node:test";
import assert from "node:assert/strict";
import { linePart, cumulative } from "./reach.ts";

test("flood guides preserve every bend instead of joining seven offset samples", () => {
  const river: [number, number][] = Array.from({ length: 31 }, (_, i) => [-121.7 + i * 0.001, 38 + Math.sin(i) * 0.003]);
  assert.deepEqual(linePart(river), river);
});

test("a clipped handoff keeps interior vertices and stops exactly at the join", () => {
  const river: [number, number][] = [[0, 0], [0, 0.01], [0.01, 0.01], [0.01, 0.02]];
  const c = cumulative(river);
  const clipped = linePart(river, c[1] / 2, (c[2] + 1) / 2)!;
  assert.deepEqual(clipped.slice(1, -1), river.slice(1, -1));
  assert.deepEqual(clipped[0], [0, 0.005]);
  assert.ok(Math.abs(clipped.at(-1)![1] - 0.015) < 1e-12);
});

test("empty, invalid and zero-length channel parts draw no invented lines", () => {
  assert.equal(linePart([]), null);
  assert.equal(linePart([[1, 2]]), null);
  assert.equal(linePart([[1, 2], [1, 2]]), null);
  assert.equal(linePart([[1, 2], [NaN, 3]]), null);
  assert.equal(linePart([[1, 2], [2, 3]], 0.5, 0.5), null);
});
