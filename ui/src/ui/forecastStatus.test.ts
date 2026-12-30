import { test } from "node:test";
import assert from "node:assert/strict";
import { forecastStatus } from "./forecastStatus.ts";

const sea = { id: "sea", now: "2026-12-29T22:00Z", certainty: [] };
const cycle = { status: "degraded", problems: [{ step: "linked reach sea", error: "private /scratch" }],
  now: "2026-12-30T11:00Z", reaches: [sea] };

test("a delayed linked sea retains its own time without exposing private details", () => {
  assert.equal(forecastStatus(cycle), "Offshore update delayed. Showing offshore data from 2026-12-29 22:00 UTC.");
  assert.equal(forecastStatus({ ...cycle, problems: [{ step: "sea" }], reaches: [{ ...sea, now: "2026-12-29T22:00:00Z" }] }), forecastStatus(cycle));
});

test("missing sea and invalid clocks never borrow the regional time", () => {
  assert.equal(forecastStatus({ ...cycle, reaches: [] }), "Offshore forecast unavailable for this update.");
  for (const now of [undefined, "2026-02-30T12:00Z", "2026-01-02T24:00Z", "private message"]) {
    assert.match(forecastStatus({ ...cycle, reaches: [{ ...sea, now }] }), /time is unavailable\.$/);
  }
});

test("healthy and legacy issues are quiet, other failures do not blame the sea", () => {
  assert.equal(forecastStatus({ ...cycle, status: "ok" }), "");
  assert.equal(forecastStatus({ reaches: [] }), "");
  assert.match(forecastStatus({ ...cycle, problems: [{ step: "sea floor" }] }), /^Some parts/);
});
