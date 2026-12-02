// The emulator's quick answer, as the editor shows it (#193): node --experimental-strip-types --test src/ui/editor/quick.test.ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { summary, withheld } from "./quick.ts";

test("each station's and X2's largest change, the largest first", () => {
  const s = summary({
    days: ["2026-12-01", "2026-12-02", "2026-12-03"],
    stations: {
      A: { model: [1000, 1000, 1000], whatif: [1000, 900, 950] },
      B: { model: [5000, null, 5000], whatif: [4000, 4500, 4990] },
    },
    x2: { model: [80, 81, null], whatif: [80, 78.5, 77] },
  });
  assert.deepEqual(s.stations.map((r) => r.site), ["B", "A"]);
  assert.deepEqual(s.stations[0], { site: "B", day: "2026-12-01", model: 5000, whatif: 4000 });
  assert.deepEqual(s.x2, { day: "2026-12-02", model: 81, whatif: 78.5, change: "-2.5" });
});

test("the stations left to the full run, by name", () => {
  assert.equal(withheld({ low_skill: [{ site: "TRN", name: "Turner Cut", nse: -0.01 }, { site: "X", nse: null }] }), "Turner Cut, X");
  assert.equal(withheld({}), "");
});

test("nothing where nothing can be compared", () => {
  assert.deepEqual(summary({ days: [], stations: {} }), { x2: null, stations: [] });
});
