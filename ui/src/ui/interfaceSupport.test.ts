import { test } from "node:test";
import assert from "node:assert/strict";
import { interfaceGaps } from "./interfaceSupport.ts";
import type { Handoff } from "../compute-interface/format.ts";

test("unsupported and partial interface declarations retain named missing channels without altering joins", () => {
  const handoffs: Handoff[] = [
    { from: "network", to: "sea", owned: [], cuts: [], junctions: [], support: "unsupported",
      unsupported: [{ channel: "mouth-a", name: "Main mouth", element: 0, reason: "no intersection" }, { channel: "mouth-b", element: 1, reason: "no intersection" }] },
    { from: "other-network", to: "bay", support: "partial", unsupported: [{ channel: "side-mouth", reason: "no intersection" }] },
  ];
  const original = structuredClone(handoffs);
  assert.deepEqual(interfaceGaps({ handoffs }), [
    { from: "network", to: "sea", channels: ["Main mouth", "mouth-b"] },
    { from: "other-network", to: "bay", channels: ["side-mouth"] },
  ]);
  assert.deepEqual(handoffs, original);
});

test("supported and legacy declarations do not invent missing connections", () => {
  assert.deepEqual(interfaceGaps({}), []);
  assert.deepEqual(interfaceGaps({ handoffs: [{ from: "a", to: "b", cuts: [], owned: [], junctions: [] }, { from: "c", to: "d", support: "supported", unsupported: [] }] }), []);
  assert.deepEqual(interfaceGaps({ handoffs: [{ from: "a", to: "b", support: "unsupported" }] }), [{ from: "a", to: "b", channels: [] }]);
});
