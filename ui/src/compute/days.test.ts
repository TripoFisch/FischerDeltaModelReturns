// The window of days held (#182): node --experimental-strip-types --test src/compute/days.test.ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { BEHIND_S, DAY, DayFiles, WINDOW_S, dayStart, held } from "./days.ts";

// Ten days published; a file is its day's name, as bytes.
const names = Array.from({ length: 10 }, (_, i) => `2026-11-${String(16 + i).padStart(2, "0")}`);
const t0 = dayStart(names[0]);

function files() {
  const fetched: string[] = [];
  const loaded: string[] = [];
  const s = new DayFiles(
    names,
    (d) => d,
    (b) => loaded.push(new TextDecoder().decode(b)),
    false,
    true,
    async (url) => (fetched.push(url), new TextEncoder().encode(url)),
  );
  return { s, fetched, loaded };
}

test("the days held are a window either side of the time shown", async () => {
  const { s, loaded } = files();
  await s.wantAll();
  assert.equal(loaded.length, 10, "each day goes to the engine as it comes");
  // Midday on the sixth day, no release.
  const t = t0 + 5.5 * DAY;
  s.keep(...held(t, t));
  // From t - 3 days (the third day's middle) to t + 3 days (the ninth day's middle).
  assert.equal(WINDOW_S, 3 * DAY);
  assert.deepEqual(s.days(), names.slice(2, 9));
  assert.equal(s.all().length, 7);
});

test("a release keeps its days back to its start until it is cleared", async () => {
  const { s, fetched } = files();
  await s.wantAll();
  // A release at 06:00 on the second day; the time shown is the ninth day's middle.
  const release = t0 + 1.25 * DAY;
  const t = t0 + 8.5 * DAY;
  s.keep(...held(t, release));
  assert.deepEqual(s.days(), names.slice(1), "from the release's day to the end");
  // Just before a day's start, the day before stays too: BEHIND_S before the release.
  const atMidnight = t0 + 2 * DAY + BEHIND_S / 2;
  s.keep(...held(t, atMidnight));
  assert.deepEqual(s.days(), names.slice(1));
  // Cleared: the release's days go.
  s.keep(...held(t, t));
  assert.deepEqual(s.days(), names.slice(5));
  // Scrubbed back to them, they are fetched again.
  const before = fetched.length;
  await s.want(t0, t0 + DAY / 2);
  assert.deepEqual(fetched.slice(before), [names[0]]);
  assert.deepEqual(s.days(), [names[0], ...names.slice(5)]);
});

test("the day before is held for fresh engines, not given to the one running", async () => {
  const { s, loaded } = files();
  const t = t0 + 5.5 * DAY;
  await s.want(t - BEHIND_S, t + DAY);
  assert.deepEqual(loaded, names.slice(5, 7));
  await s.want(t - BEHIND_S - DAY, t - BEHIND_S - DAY, false);
  assert.deepEqual(loaded, names.slice(5, 7), "not given");
  assert.deepEqual(s.days(), names.slice(4, 7), "but held");
  assert.equal(s.all(t - BEHIND_S).length, 2, "a fresh engine at t is given the days from just before it");
  assert.equal(s.all().length, 3);
});

test("playing waits where a day let go of is not fetched again yet", async () => {
  const { s } = files();
  await s.wantAll();
  const t = t0 + 5.5 * DAY;
  s.keep(...held(t, t));
  assert.equal(s.heldFrom(t), t0 + 9 * DAY, "held from the sixth day to the ninth");
  assert.equal(s.heldFrom(t0 + DAY), t0 + DAY, "the second day is not held");
});

test("a day listed but unavailable does not extend a field or trigger extra unlisted requests", async () => {
  const requests: string[] = [];
  const d = new DayFiles(["2027-01-03","2027-01-04"], name => name, () => {}, true, true, async name => {
    requests.push(name);
    return name === "2027-01-03" ? new Uint8Array([1]) : null;
  });
  const t = Date.parse("2027-01-04T00:00Z") / 1000;
  await d.want(t - 1, t + 86400);
  assert.deepEqual(requests,["2027-01-03","2027-01-04"]);
  assert.equal(d.hasAt(t - 1), true);
  assert.equal(d.hasAt(t), false);
  assert.equal(d.hasAt(t + 86400), false);
  d.keep(t,t + 86400);
  assert.equal(d.hasAt(t - 1), false);
});
