import { test } from "node:test";
import assert from "node:assert/strict";
import { ParticleCanvas } from "../src/ui/particleCanvas.ts";

test("both particle layers keep the six-pixel margin and respect camera projection", (t) => {
  const xs = [];
  const ctx = {
    setTransform() {}, clearRect() { xs.length = 0; }, beginPath() {},
    moveTo() {}, arc(x) { xs.push(x); }, fill() {},
  };
  const previous = globalThis.document;
  t.after(() => {
    if (previous === undefined) delete globalThis.document;
    else globalThis.document = previous;
  });
  globalThis.document = { createElement: () => ({ style: {}, getContext: () => ctx }) };
  let bearing = 0, pitch = 0;
  const layer = new ParticleCanvas({
    on() {}, getCanvasContainer: () => ({ appendChild() {} }),
    getContainer: () => ({ clientWidth: 500, clientHeight: 400 }),
    getCenter: () => ({ lng: 0, lat: 0 }), getZoom: () => 0,
    getBearing: () => bearing, getPitch: () => pitch,
    project: () => ({ x: 250, y: 200 }),
  }, "#fff");
  layer.beginFrame(1, false);
  for (const lon of [-181, -180, 0, 180, 181]) {
    layer.pushFlow(lon, 0, 1, undefined);
    layer.pushParcel(lon, 0, -2);
  }
  layer.endFrame();
  assert.deepEqual(xs, [-6, 250, 506, -6, 250, 506]);
  bearing = 45;
  layer.paint();
  assert.deepEqual(xs, Array(10).fill(250));
  bearing = 0;
  pitch = 30;
  layer.paint();
  assert.deepEqual(xs, Array(10).fill(250));
});
