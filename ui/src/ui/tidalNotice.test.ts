import assert from "node:assert/strict";
import { test } from "node:test";
import { availableAt, tidalWindow } from "../compute-interface/tidal.ts";
import { tidalInputs } from "./tidalNotice.ts";

const issue = Date.parse("2026-12-31T02:30Z") / 1000;
const net = {
  id: "tidal", network: true, kind: "1d-tidal-network",
  now: "2026-12-31T02:30Z",
  time: { start: "2026-12-17T00:00Z", step_s: 900, days: ["2026-12-17", "2027-01-04"] },
  certainty: new Array(1738).fill(0.2),
};

test("a short linked tidal reach ends at its last interval, independently of the regional river", () => {
  const w = tidalWindow(net)!;
  assert.equal(w.first, Date.parse("2026-12-17T00:15Z") / 1000);
  assert.equal(w.issue, issue);
  assert.equal(w.last, issue + 4 * 86400);
  assert.equal(availableAt(w, w.first - 1, true), false);
  assert.equal(availableAt(w, w.first, true), true);
  assert.equal(availableAt(w, w.last, true), true);
  assert.equal(availableAt(w, w.last + 1, true), false);
  assert.equal(availableAt(w, w.last, false), false);
  assert.equal(tidalWindow({...net,kind:"canal-network"}), null);
  assert.equal(availableAt(null,issue + 14 * 86400,false),true);
  assert.equal(availableAt(tidalWindow({...net, certainty:[]}),issue,true),false);
  assert.equal(availableAt(tidalWindow({...net, time:{...net.time,start:"2026-02-31T00:00Z"}}),issue,true),false);
});

test("the earliest fitted tide is displayed on the region clock, held inputs are qualified, raw diagnostics stay private", () => {
  const local = new Intl.DateTimeFormat("en-GB", {timeZone:"Europe/Amsterdam",hour:"2-digit",minute:"2-digit"});
  const assumptions = [
    {how:"private-site uses a tide fitted to earlier water levels after 2027-01-02T02:40Z."},
    {how:"other-site uses a tide fitted to earlier water levels after 2027-01-02T02:30Z."},
    {how:"private-site discharge: held at its last value (1 m3/s)"},
    {how:"other-site precipitation: catchment held at baseflow (0 m3/s)"},
    {how:"other-site holds the last forecast level through 2027-01-01T05:00Z."},
    {how:"malformed uses a tide fitted to earlier water levels after 2026-02-30T08:58Z."},
    {how:"private /tmp/error"},
  ];
  const note = tidalInputs({...net,assumptions},t=>local.format(t*1000));
  assert.match(note,/03:30/);
  assert.match(note,/storm surges/);
  assert.match(note,/stay fixed until 06:00/);
  assert.match(note,/river inflows/);
  assert.match(note,/runoff/);
  assert.doesNotMatch(note,/private|other-site|03:40/);
  assert.equal(tidalInputs(net,()=>""),"");
});
