import { strict as assert } from "node:assert";
import { createHash } from "node:crypto";
import test from "node:test";
import { exposedBanks } from "./bankEdits.ts";

const digest = (a: Float64Array) => createHash("sha256").update(a).digest("hex");
const frame = [0,0,0,1, 0,1,1,1, 1,1,1,0, 1,0,0,0];
const raw = Float64Array.from([...frame, 0,0.25,1,0.25, 0,0.5,1,0.5, 0,0.75,1,0.75]);
const expected = Float64Array.from([...frame, 0,0.5,1,0.5, 0,0.1,1,0.1]);
const edit = { source: digest(raw), target: digest(expected), remove: [4,5,6,7], insert: [0,0.1,1,0.1] };

test("only a verified bank edit may replace complete segments and never the coverage frame", async () => {
  const before = raw.slice();
  assert.deepEqual(await exposedBanks(raw, async () => edit), expected);
  assert.deepEqual(raw, before);
  for (const remove of [[0,1], [3,4], [4,5,4,6], [4,5.5], [5], [4,8], [6,5]]) {
    assert.equal(await exposedBanks(raw, async () => ({ ...edit, remove })), raw);
  }
});

test("retain original banks for a stale cycle, invalid result, network error or absent edit", async () => {
  const changed = raw.slice();
  changed[17] += 0.000001;
  assert.equal(await exposedBanks(changed, async () => edit), changed);
  assert.equal(await exposedBanks(raw, async () => ({ ...edit, insert: [0,0,1,1] })), raw);
  assert.equal(await exposedBanks(raw, async () => ({ ...edit, insert: [0,0,Infinity,1] })), raw);
  assert.equal(await exposedBanks(raw, async () => undefined), raw);
  assert.equal(await exposedBanks(raw, async () => { throw Error("offline"); }), raw);
});
