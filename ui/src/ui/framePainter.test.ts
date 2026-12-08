import { test } from "node:test";
import assert from "node:assert/strict";
import { FramePainter } from "./framePainter.ts";

function clock() {
  const callbacks = new Map<number, FrameRequestCallback>();
  let id = 0;
  return {
    request: (f: FrameRequestCallback) => { callbacks.set(++id, f); return id; },
    cancel: (i: number) => { callbacks.delete(i); },
    flush: () => { const pending = [...callbacks.values()]; callbacks.clear(); pending.forEach((f) => f(0)); },
    count: () => callbacks.size,
  };
}

test("paused zoom redraws the identical frame using the new view, without stepping the model", () => {
  const c = clock();
  let zoom = 8;
  const drawn: { frame: object; zoom: number }[] = [];
  const painter = new FramePainter<object>((frame) => drawn.push({ frame, zoom }), c.request, c.cancel);
  const frame = { t: 123, particles: Float32Array.of(0.1, 0.2) };
  painter.set(frame);
  zoom = 12;
  painter.refresh();
  painter.refresh(); // several view/geometry changes coalesce
  assert.equal(c.count(), 1);
  c.flush();
  assert.equal(drawn.length, 2);
  assert.equal(drawn[1].frame, frame);
  assert.equal(drawn[1].zoom, 12);
  assert.equal(frame.t, 123);
});

test("a newly received frame replaces a pending refresh instead of drawing twice", () => {
  const c = clock();
  const drawn: number[] = [];
  const painter = new FramePainter<number>((frame) => drawn.push(frame), c.request, c.cancel);
  painter.refresh();
  assert.equal(c.count(), 0);
  painter.set(1);
  painter.refresh();
  painter.set(2);
  c.flush();
  assert.deepEqual(drawn, [1, 2]);
  painter.refresh();
  painter.close();
  c.flush();
  assert.deepEqual(drawn, [1, 2]);
});

test("default browser animation callbacks are invoked with global receiver (no Illegal invocation)", () => {
  const prevRaf = globalThis.requestAnimationFrame;
  const prevCaf = globalThis.cancelAnimationFrame;
  const callbacks = new Map<number, FrameRequestCallback>();
  let nextId = 0;
  globalThis.requestAnimationFrame = function (this: unknown, cb: FrameRequestCallback): number {
    if (this !== undefined && this !== globalThis) throw new TypeError("Illegal invocation");
    callbacks.set(++nextId, cb);
    return nextId;
  };
  globalThis.cancelAnimationFrame = function (this: unknown, id: number): void {
    if (this !== undefined && this !== globalThis) throw new TypeError("Illegal invocation");
    callbacks.delete(id);
  };
  try {
    const drawn: number[] = [];
    const painter = new FramePainter<number>((f) => drawn.push(f));
    painter.set(10);
    painter.refresh();
    assert.equal(callbacks.size, 1);
    painter.set(20); // cancels pending via default cancelAnimationFrame
    assert.equal(callbacks.size, 0);
    painter.refresh();
    for (const cb of [...callbacks.values()]) cb(16);
    assert.deepEqual(drawn, [10, 20, 20]);
    painter.close();
  } finally {
    globalThis.requestAnimationFrame = prevRaf;
    globalThis.cancelAnimationFrame = prevCaf;
  }
});
