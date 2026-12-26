import { test } from "node:test";
import assert from "node:assert/strict";
import { frameTransfers } from "./frameTransfers.ts";
import type { Frame } from "../compute-interface/messages";

test("moving a speed frame transfers its shared value buffer once", () => {
  const speed = new Float32Array([0.5, 1.5]);
  const source = {
    particleX: new Float64Array([1]), particleLateral: new Float64Array([2]), particleSpeed: new Float64Array([3]),
    parcelX: new Float64Array([4]), parcelConcentration: new Float64Array([5]),
    lines: [], networks: [],
    meshes: [{
      particleTriangle: new Uint32Array([1, 2]), particleWeights: new Float32Array(4),
      particleSpeed: speed, particleValue: speed, parcelTriangle: new Uint32Array(0),
      parcelWeights: new Float32Array(0), parcelConcentration: new Float64Array(0),
    }],
    flood: { categories: new Int8Array([1]), land: new Float32Array([2]) },
  } as unknown as Frame;
  const transfer = frameTransfers(source);
  assert.equal(transfer.length, 13);
  const received = structuredClone(source, { transfer });
  assert.equal(speed.byteLength, 0);
  assert.equal(source.flood!.categories.byteLength, 0);
  assert.equal(received.meshes[0].particleValue, received.meshes[0].particleSpeed);
  assert.deepEqual([...received.meshes[0].particleSpeed], [0.5, 1.5]);
});
