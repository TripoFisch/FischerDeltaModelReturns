// An outfall's flow against the channel's (#160): node --experimental-strip-types --test src/compute/outfall.test.ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { CHANNEL_STEP_S, CHANNEL_WINDOW_S, channelTimes, outfallFlows, outfallSaid } from "./outfall.ts";

test("the outfall's flow is its volume over its run, the channel's the mean of speed x depth x width either way", () => {
  // 36,000 m3 over 10 h: 1 m3/s. A tidal channel 100 m wide and 5 m deep, 0.5 m/s on the ebb and 0.3 on the flood.
  const o = outfallFlows(36_000, 36_000, [{ speed: 0.5, depth: 5 }, { speed: -0.3, depth: 5 }], 100)!;
  assert.equal(o.flow, 1);
  assert.equal(o.channel, 200); // (250 + 150) / 2
  assert.equal(outfallSaid(o), false); // 0.5 %
});

test("an outfall more than 5 % of the channel's flow is said; one at 5 % or less is not", () => {
  assert.equal(outfallSaid({ flow: 6, channel: 100 }), true);
  assert.equal(outfallSaid({ flow: 5, channel: 100 }), false);
  // A still channel (a dead end at slack): any outfall is more than a few percent of nothing.
  assert.equal(outfallSaid({ flow: 0.1, channel: 0 }), true);
  assert.equal(outfallSaid(null), false);
});

test("no flow is worked out without a run, a width, or a reading", () => {
  assert.equal(outfallFlows(1000, 0, [{ speed: 1, depth: 1 }], 10), null); // all at once
  assert.equal(outfallFlows(1000, 3600, [{ speed: 1, depth: 1 }], null), null); // no width published
  assert.equal(outfallFlows(1000, 3600, [{ speed: NaN, depth: 2 }], 10), null);
  // Readings not known are left out of the mean.
  assert.equal(outfallFlows(3600, 3600, [{ speed: NaN, depth: 2 }, { speed: 1, depth: 2 }], 10)!.channel, 20);
});

test("the channel is read over the outfall's run, a tidal day at most", () => {
  assert.deepEqual(channelTimes(0, 3600), [0, 900, 1800, 2700, 3600]);
  assert.deepEqual(channelTimes(0, 600), [0]); // no more than its start is known
  const long = channelTimes(0, 14 * 86_400);
  assert.equal(long.at(-1), CHANNEL_WINDOW_S);
  assert.equal(long.length, CHANNEL_WINDOW_S / CHANNEL_STEP_S + 1);
});
