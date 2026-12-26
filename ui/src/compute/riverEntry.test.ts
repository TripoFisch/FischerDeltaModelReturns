import { test } from "node:test";
import assert from "node:assert/strict";
import { riverEntry } from "./riverEntry.ts";

const channels = [{ up: 10, down: 12, end_m: 300 }, { up: 12, down: 14, end_m: 6415.1 }];

test("a terminal junction enters at the downstream end of the last channel", () => {
  assert.deepEqual(riverEntry(channels, 14), { channel: 1, at_m: 6415.1 });
});

test("a through junction still prefers the outgoing branch", () => {
  assert.deepEqual(riverEntry(channels, 12), { channel: 1, at_m: 0 });
  assert.deepEqual(riverEntry(channels, 10), { channel: 0, at_m: 0 });
});

test("missing or ambiguous terminal junctions remain unavailable", () => {
  assert.equal(riverEntry(channels, 30), undefined);
  assert.equal(riverEntry([...channels, { up: 9, down: 14, end_m: 400 }], 14), undefined);
  assert.equal(riverEntry([{ up: 12, down: 14, end_m: NaN }], 14), undefined);
});
