import { test } from "node:test";
import assert from "node:assert/strict";
import { groundCells, isGroundCell, wetCells } from "./floodplain.ts";

const lake = { id: "lake", nodes: [1], area_m2: 2500, lon: 1, lat: 2, bottom_m: -1, points: [[1, 2] as [number, number]] };
const legacy = { ...lake, id: "plain:77" };
const next = { ...lake, id: "cell", floodplain_cell: true, area_m2: 10000 };
const pools = [lake, legacy, next];
const cells = groundCells(pools);

test("ground metadata excludes ordinary pools and recognises legacy cells", () => {
  assert.equal(isGroundCell(lake), false);
  assert.equal(isGroundCell(legacy), true);
  assert.equal(isGroundCell({ ...legacy, lon: 3 }), false);
  assert.equal(isGroundCell({ ...legacy, floodplain_cell: false }), false);
  assert.equal(isGroundCell(undefined), false);
  assert.deepEqual(cells.map(c => c.pool), [1, 2]);
});

test("wetting is reversible and uses volume divided by the area of that cell", () => {
  for (const volumes of [[0, 0], [25, 0], [NaN, -1], [0, Infinity]]) {
    assert.equal(wetCells(cells, Float64Array.from([1e6, ...volumes]), 3, "depth").wetGround.length, 0);
  }
  const run = (v: number[]) => wetCells(cells, Float64Array.from(v), 3, "depth");
  const wet = run([1e6, 50, 2500]);
  assert.deepEqual([...wet.wetGround], [1, 2]);
  assert.deepEqual(wet.groundValue, Float32Array.from([.02, .25]));
  assert.deepEqual([...run([1e6, 0, 0]).wetGround], []);
  assert.deepEqual([...run([1e6, 0, 2500]).wetGround], [2]);
  assert.deepEqual([...run([]).wetGround], []);
  assert.deepEqual([...run([50, 2500]).wetGround], []);
});

test("water quality remains on the correct cell and unsupported layers have no fake speed", () => {
  const v = Float64Array.from([99, 0, 2500]);
  const salt = wetCells(cells, v, 3, "salinity", Float64Array.from([7, 8, 9]));
  assert.deepEqual([...salt.groundValue], [9]);
  assert.ok(Number.isNaN(wetCells(cells, v, 3, "speed").groundValue[0]));
});
