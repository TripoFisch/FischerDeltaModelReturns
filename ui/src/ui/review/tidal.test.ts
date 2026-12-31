import { test } from "node:test";
import assert from "node:assert/strict";
import { descriptions, gaugeGap, gaugeRole, tidalRegions, validTidal, type TidalReport } from "./tidal.ts";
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
  assert.equal(cell.baseline_rmse, null);
  assert.deepEqual(nextDay(report, matched), []);
});

test("all eight regional tidal reports are enabled, with distinct section and proxy labels", () => {
  assert.equal(tidalRegions.size, 8);
  assert.equal(Object.values(descriptions).filter(r => r.sectionDatum).length, 4);
  const station: TidalReport["stations"][number] = {
    name: "Gauge", site: "g", role: "regional", measure: "level", section: 0, datum: "NAP",
    scores: { short: null, medium: null, long: null, next_day: null, recovered: null }
  };
  assert.match(gaugeRole(station), /no independent holdout/);
  assert.match(gaugeRole({ ...station, role: "independent" }), /Independent gauge section/);
  assert.equal(gaugeRole({ ...station, section: null, measure: "change" }), "Regional proxy");
  assert.equal(gaugeRole({ ...station, section: null, role: "boundary" }), "Model boundary");
  const report: TidalReport = {schema: 1, generated: 7200, region: "rhine-meuse", window_days: 30, stations: [station]};
  assert.ok(validTidal(report, report.region));
  assert.ok(!validTidal({...report, stations: [{...station, section: null}]}, report.region));
  assert.ok(!validTidal({...report, stations: [{...station, datum: "NAVD88"}]}, report.region));
  const latest = {target: 3600, published: 1, cycle: "example", forecast: 2, reading: 3, proof: "receipt" as const};
  station.scores.short = { n: 1, days: 1, versions: [], rmse: 1, latest };
  assert.ok(validTidal(report, report.region));
  station.scores.short.latest = { ...latest, proof: "current" };
  assert.ok(!validTidal(report, report.region));
  station.scores.short = null;
  station.scores.recovered = {n: 1, days: 1, versions: [], rmse: 1, latest: {...latest, proof: "recovered"}};
  assert.ok(!validTidal(report, report.region));
});
