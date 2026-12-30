import { test } from "node:test";
import assert from "node:assert/strict";
import { cells, byLead, type Measure, type Row } from "./data.ts";

const station: Row = {
  kind: "live", point: 0, issue_day: "2001-01-01", target_day: "2001-01-02",
  lead_days: 1, n: 24, rmse: 2, bias: 0, source_n: 24, source_rmse: 4,
  skill_vs_source: 0.5, persistence_n: 24, persistence_rmse: 1,
  skill_vs_persistence: -1, crmse: null, correlation: null, nse: null, willmott: null,
};
const incomplete: Row = { ...station, point: 1, rmse: 100, source_n: 0, source_rmse: null,
  skill_vs_source: null, persistence_n: 0, persistence_rmse: null, skill_vs_persistence: null };

function read(measure: Measure, ...rows: Row[]) {
  const cell = cells(rows, measure).get("2001-01-01|2001-01-02")!;
  const [lead] = byLead(rows, measure);
  assert.equal(lead.value, cell.value);
  assert.equal(lead.model_rmse, cell.model_rmse);
  assert.equal(lead.baseline_rmse, cell.baseline_rmse);
  assert.equal(lead.days, cell.points > 0 ? 1 : 0);
  return [cell.value, cell.points, cell.pairs, cell.model_rmse, cell.baseline_rmse];
}

test("skill against the source and a held reading have different denominators", () => {
  assert.deepEqual(read("skill_vs_source", station), [0.5, 1, 24, 2, 4]);
  assert.deepEqual(read("skill_vs_persistence", station), [-1, 1, 24, 2, 1]);
});

test("an unmatched station has raw error but contributes no comparison pairs or bars", () => {
  assert.deepEqual(read("skill_vs_source", station, incomplete), [0.5, 1, 24, 2, 4]);
  assert.deepEqual(read("skill_vs_persistence", station, incomplete), [-1, 1, 24, 2, 1]);
  assert.deepEqual(read("rmse", station, incomplete), [51, 2, 48, 51, null]);
  assert.deepEqual(read("bias", station, incomplete), [0, 2, 48, 51, null]);
});

test("a skill on a subset cannot be explained with all-reading errors", () => {
  assert.deepEqual(read("skill_vs_source", { ...station, rmse: 20, source_n: 6 }),
    [0.5, 1, 6, null, null]);
  assert.deepEqual(read("skill_vs_persistence", station, { ...station, point: 1, persistence_n: 12 }),
    [-1, 2, 36, null, null]);
});

test("empty, perfect-baseline and tidal scores never invent a reference", () => {
  assert.deepEqual(read("skill_vs_source", incomplete), [null, 0, 0, null, null]);
  assert.deepEqual(read("skill_vs_source", { ...station, source_rmse: 0, skill_vs_source: null }),
    [null, 0, 0, null, null]);
  assert.deepEqual(read("rmse", { ...incomplete, kind: "tidal" }), [100, 1, 24, 100, null]);
});
