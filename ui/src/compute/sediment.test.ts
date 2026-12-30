import { test } from "node:test";
import assert from "node:assert/strict";
import { bedCoefficient, bindingReport } from "./sediment.ts";

const quality_fields = ["ssc", "bed_mud", "erosion"];
const reach = { quality_fields, sediment: { settling_velocity_m_s: 0.0001 } };

test("suspended sediment alone or one missing bed field leaves a release dissolved", () => {
  assert.equal(bedCoefficient({ quality_fields: ["ssc"] }, 10, 5000), null);
  for (const field of quality_fields) {
    const partial = { ...reach, quality_fields: quality_fields.filter((f) => f !== field) };
    assert.equal(bedCoefficient(partial, 10, 5000), null);
  }
  assert.equal(bedCoefficient(undefined, 10, 5000), null);
  assert.equal(bedCoefficient(reach, undefined, 5000), null);
});

test("a channel needs valid geometry, settling and a positive coefficient", () => {
  for (const bad of [0, -1, NaN, Infinity]) {
    assert.equal(bedCoefficient(reach, bad, 5000), null);
    assert.equal(bedCoefficient(reach, 10, bad), null);
    assert.equal(bedCoefficient({ ...reach, sediment: { settling_velocity_m_s: bad } }, 10, 5000), null);
  }
  assert.equal(bedCoefficient(reach, 10, null), null);
  assert.equal(bedCoefficient(reach, 10, 5000), 5000);
});

test("the explanation accounts for all locations and distinguishes a missing coefficient", () => {
  assert.deepEqual(bindingReport(null, [{}]), { kd: null, withoutBed: false });
  assert.deepEqual(bindingReport(30, [{ kd: null }]), { kd: null, withoutBed: true });
  assert.deepEqual(bindingReport(30, [{ kd: 30 }]), { kd: 30, withoutBed: false });
  for (const group of [[{ kd: 30 }, {}], [{}, { kd: 30 }]]) {
    assert.deepEqual(bindingReport(30, group), { kd: 30, withoutBed: true });
  }
});
