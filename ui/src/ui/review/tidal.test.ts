import { test } from "node:test";
import assert from "node:assert/strict";
import { gaugeGap, type TidalReport } from "./tidal.ts";
import { cells, rows, type Forecasts } from "./data.ts";
import { measuredRows, nextDay } from "./scorecard.ts";

test("a stopped radar shows its source timestamp without inventing a reading", () => {
  const station: TidalReport["stations"][number] = {
    name: "Istanbul", site: "ista", role: "independent", measure: "change",
    scores: { short: null, medium: null, long: null, next_day: null, recovered: null },
    provider_last: 86400
  };
  assert.match(gaugeGap(station, 10 * 86400)!, /1970-01-02 00:00 UTC/);
  assert.equal(gaugeGap(station, 2 * 86400), null);
  assert.equal(gaugeGap({...station, last_reading: 2 * 86400}, 10 * 86400), null);
  assert.equal(gaugeGap({...station, provider_last: undefined}, 10 * 86400), null);
});

test("the tidal matrix shows gauge error but cannot inflate river or baseline scores", () => {
  const report: Forecasts = {
    generated: 5 * 86400, window_days: 30, region: "humboldt-bay",
    points: [{ site:"9418767", name:"Sample gauge (boundary)", role:"boundary", source:"noaa-tides",
      reach:"tidal", parameter:"water_level_cm" }],
    columns:["point","kind","issue_day","target_day","lead_days","n","bias","rmse","persistence_n","skill_vs_persistence"],
    rows:[[0,"tidal","1970-01-01","1970-01-02",1,24,1.2,3.4,0,null]]
  };
  const matched = measuredRows(report, rows(report));
  const cell = cells(matched,"rmse").get("1970-01-01|1970-01-02")!;
  assert.equal(cell.pairs, 24);
  assert.equal(cell.value, 3.4);
  assert.equal(cell.persistence_rmse, null);
  assert.deepEqual(nextDay(report, matched), []);
});
