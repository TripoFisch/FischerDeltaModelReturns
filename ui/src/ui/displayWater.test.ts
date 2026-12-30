import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import { DisplayWater, type DisplayWaterFile } from "./displayWater.ts";
import { cumulative, nearestOnLine, pointOnLine } from "./reach.ts";

type Point = [number, number];
test("releases can land between vertices but never past a handoff cut", () => {
  const line: Point[] = [[4, 52], [4.1, 52], [4.1, 52], [4.2, 52]];
  const c = cumulative(line);
  assert.ok(Math.abs(nearestOnLine(line, c, 4.05, 52).fraction - 0.25) < 1e-9);
  assert.equal(nearestOnLine(line, c, 4.05, 52, 0.4, 1).fraction, 0.4);
  assert.equal(nearestOnLine(line, c, 4.18, 52, 0, 0.6).fraction, 0.6);
});

const rect = (w: number, s: number, e: number, n: number): Point[] => [[w, s], [e, s], [e, n], [w, n], [w, s]];
function water(polygons: Point[][][], bounds: [number, number, number, number] = [-2, -2, 2, 2]) {
  const file: DisplayWaterFile = { schema: 1, scope: "display-only", reaches: ["tidal", "sea"], coverage_bbox: bounds, provenance: {},
    geojson: { type: "FeatureCollection", features: polygons.map((coordinates) => ({ type: "Feature", geometry: { type: "Polygon", coordinates } })) } };
  return new DisplayWater(file);
}

test("islands, disconnected water, coverage and unrecognised schema are not silently treated as supported", () => {
  const mask = water([[rect(-1, -1, 1, 1), rect(-0.2, -0.2, 0.2, 0.2)]], [-0.8, -0.8, 0.8, 0.8]);
  assert.equal(mask.contains([0, 0]), false);
  assert.equal(mask.contains([0.5, 0]), true);
  assert.equal(mask.contains([0.9, 0]), false);
  assert.equal(mask.channel([0, 0], [-1, 0], [1, 0], 0), null);
  assert.throws(() => new DisplayWater({ ...mask.file, schema: 2 } as unknown as DisplayWaterFile));
});

test("a mapped stream supports only its line and grants no width to adjacent water or pools", () => {
  const file = water([[rect(0.5, 0.5, 1, 1)]]).file;
  const mask = new DisplayWater({ ...file, waterway_lines: [[[-1, 0], [0, 0]]] });
  assert.equal(mask.onStream([-0.4, 0.00001]), true);
  assert.equal(mask.onStream([-0.4, 0.00003]), false);
  assert.equal(mask.onStream([0.01, 0]), false);
  assert.equal(mask.contains([-0.4, 0]), false);
});

test("lateral ranks span only the centreline's connected wet interval without bank pile-ups", () => {
  const mask = water([[rect(-1, -0.2, 1, 0.4)], [rect(-1, 0.6, 1, 0.9)]]);
  const ys = Array.from({ length: 101 }, (_, i) => mask.channel([0, 0], [0, -1], [0, 1], i / 50 - 1)![1]);
  assert.ok(ys[0] > -0.2 && ys.at(-1)! < 0.4);
  assert.equal(new Set(ys).size, 101);
  for (let i = 1; i < ys.length; i++) assert.ok(Math.abs(ys[i] - ys[i - 1] - 0.006) < 1e-9);
});

test("overlapping tiled water is a union, and island holes stop lateral placement", () => {
  const union = water([[rect(-1, -1, 1, 0.2)], [rect(-1, -0.2, 1, 1)]]);
  assert.ok(union.channel([0, 0], [0, -1], [0, 1], 0.8)![1] > 0.79);
  const island = water([[rect(-1, -1, 1, 1), rect(-0.1, 0.2, 0.1, 0.4)]]);
  assert.ok(island.channel([0, 0], [0, -1], [0, 1], 1)![1] < 0.2);
});

test("northern-latitude projections are symmetric, metre-scaled, and keep longitudinal fraction", () => {
  for (const [lon, lat, width] of [[3.9, 51.6, 1600], [-123.45, 46.26, 4360.8]]) {
    const line: Point[] = [[lon - 0.02, lat], [lon + 0.02, lat]];
    const c = cumulative(line), f = 0.37;
    const centre = pointOnLine(line, c, f), left = pointOnLine(line, c, f, -1, width / 2), right = pointOnLine(line, c, f, 1, width / 2);
    assert.ok(Math.abs((right[1] - centre[1]) * 111195 - width / 2) < 1e-6);
    assert.ok(Math.abs(left[1] + right[1] - 2 * centre[1]) < 1e-12);
    const mask = water([[rect(lon - 0.03, lat - 0.001, lon + 0.03, lat + 0.002)]], [lon - 0.04, lat - 0.04, lon + 0.04, lat + 0.04]);
    for (const rank of [-1, -0.3, 0, 0.7, 1]) {
      const p = mask.channel(centre, left, right, rank)!;
      assert.ok(mask.contains(p));
      assert.equal(p[0], centre[0]);
    }
  }
});

// Exercise the production drawing function with a fake map sink. No browser,
// WebGL, screenshot or physics claim is made by this data-level regression.
function drawFunction() {
  const source = readFileSync(new URL("./map.ts", import.meta.url), "utf8");
  const body = stripTypeScriptTypes(source.slice(source.indexOf("export function drawFrame("))).replace("export function", "function");
  return new Function(`const MAX_DRAWN_PARCELS=4000, PX_PER_MESH_PARTICLE=64, FLOOD_OVER=1, FLOOD_WATER='', RING='', MIN_VISIBLE_LOG_MGL=-4;
    let drawnCertainty=1, drawnRings=true; const fade=(c)=>c, colour=()=>undefined, pollutantColour=()=>'', volumeShapeFor=()=>0;
    ${body}; return drawFrame;`)();
}

test("unsupported mesh ambient symbols are omitted while actual tracer positions and frame arrays remain unchanged", () => {
  const draw = drawFunction(), output: Record<string, any> = {};
  const map = { getSource: (id: string) => ({ setData: (v: unknown) => { output[id] = v; } }), getZoom: () => 18, setPaintProperty: () => {} };
  const empty = { particleX: [], particleLateral: [], particleSpeed: [], parcelX: [], parcelConcentration: [] };
  const mesh = { id: "sea", area: () => ({ m2: 1e8, lat: 51.6 }), place: (_: number, x: number, y: number): Point => [x, y] };
  const frame = { ...empty, layer: "plain", certainty: 1, lines: [], networks: [], meshes: [{ id: "sea", certainty: 1,
    particleTriangle: [0, 0], particleWeights: [0, 0, 0.8, 0.8], particleSpeed: [1, 2],
    parcelTriangle: [0, 0], parcelWeights: [0, 0, 0.8, 0.8], parcelConcentration: [0.1, 0.2] }] };
  const before = structuredClone(frame), mask = water([[rect(-0.2, -0.2, 0.2, 0.2)]]);
  assert.deepEqual(draw(map, {}, frame, [], [mesh], new Map(), mask), { omitted: 1, unmatchedParcels: 1 });
  assert.equal(output.flow.features.length, 1);
  assert.deepEqual(output.pollutant.features.map((x: any) => x.geometry.coordinates), [[0, 0], [0.8, 0.8]]);
  assert.deepEqual(frame, before);
  draw(map, {}, frame, [], [mesh]);
  assert.equal(output.flow.features.length, 2); // older assets without a mask keep their established behaviour
  draw(map, {}, frame, [], [mesh], new Map(), undefined, true);
  assert.equal(output.flow.features.length, 0);
  assert.equal(output.pollutant.features.length, 2);
});

test("network bank placement preserves particle counts, fractions and concentration; unsupported centres do not teleport", () => {
  const draw = drawFunction(), output: Record<string, any> = {};
  const map = { getSource: (id: string) => ({ setData: (v: unknown) => { output[id] = v; } }), getZoom: () => 18, setPaintProperty: () => {} };
  const net = { id: "tidal", channels: 1, geometry: { elements: [{ ambient_width_m: 1 }] }, hidden: new Set(), halfWidth: () => 0.05,
    place: (_: number, f: number, lateral = 0, hw = 0): Point => [f, lateral * hw] };
  const n = { id: "tidal", particleElement: [0, 0, 0], particleFraction: [0.1, 0.2, 0.8], particlePool: [NaN, NaN, NaN, NaN, NaN, NaN], velocity: [1],
    parcelElement: [0, 0], parcelFraction: [0.1, 0.8], parcelConcentration: [0.03, 0.07] };
  const frame = { layer: "plain", certainty: 1, lines: [], meshes: [], networks: [n], particleX: [], parcelX: [] };
  const before = structuredClone(frame), mask = water([[rect(0, -0.1, 0.5, 0.2)]]);
  assert.deepEqual(draw(map, {}, frame, [net], [], new Map(), mask), { omitted: 1, unmatchedParcels: 1 });
  assert.deepEqual(output.flow.features.map((x: any) => x.geometry.coordinates[0]), [0.1, 0.2]);
  assert.ok(Math.abs(output.flow.features[0].geometry.coordinates[1] + 0.1) < 1e-8);
  assert.ok(Math.abs(output.pollutant.features[0].geometry.coordinates[1] + 0.05) < 1e-8);
  assert.deepEqual(output.pollutant.features.map((x: any) => x.geometry.coordinates[0]), [0.1, 0.8]);
  assert.equal(output.pollutant.features[1].properties.c, Math.log10(70));
  const m = 1 / 111195;
  const parcels = structuredClone(output.pollutant.features);
  const line = new DisplayWater({ ...mask.file, waterway_lines: [[[0.79, 8 * m], [0.81, 8 * m]]] });
  assert.deepEqual(draw(map, {}, frame, [net], [], new Map(), line), { omitted: 0, unmatchedParcels: 1 });
  assert.ok(Math.abs(output.flow.features[2].geometry.coordinates[1] / m - 8) < 1e-8);
  assert.deepEqual(output.pollutant.features, parcels);
  assert.deepEqual(frame, before);
});

test("river dots respect the connected bank, missing support and tracer chainage", () => {
  const draw = drawFunction();
  const river = { geometry: { reach: "river" }, halfWidth: () => 1,
    place: (x: number, y = 0, width = 0) => [x, width * y] };
  const mask = water([[rect(0, -0.1, 0.5, 0.1)], [rect(0, 0.4, 0.5, 0.9)]]);
  mask.reaches.add("river");
  const f = { particleX: [0.1, 0.7], particleLateral: [0.8, 0.2], particleSpeed: [1, 1],
    parcelX: [0.7], parcelConcentration: [0.01], certainty: 1, layer: "plain", networks: [], lines: [], meshes: [] };
  const before = structuredClone(f), points: Point[] = [], tracers: Point[] = [];
  const sink = { beginFrame() {}, endFrame() {},
    pushFlow(x: number, y: number) { points.push([x, y]); },
    pushParcel(x: number, y: number) { tracers.push([x, y]); } };
  assert.deepEqual(draw({}, river, f, [], [], new Map(), mask, false, sink), { omitted: 1, unmatchedParcels: 1 });
  assert.equal(points.length, 1);
  assert.ok(Math.abs(points[0][1] - 0.08) < 1e-8);
  assert.deepEqual(tracers, [[0.7, -1]]);
  assert.equal(draw({}, river, f, [], [], new Map(), undefined, true, sink).omitted, 2);
  assert.equal(points.length, 1);
  assert.deepEqual(tracers[1], tracers[0]);
  assert.deepEqual(f, before);
});

test("a stream crossing needs a single continuous nearby course and no intervening bank", () => {
  const m = 1 / 111195;
  const check = (streams: Point[][], barrier = false) => {
    const polygons = [[rect(1, 1, 1.5, 1.5)]];
    if (barrier) polygons.push([rect(-10*m, 3*m, 10*m, 5*m)]);
    const mask = new DisplayWater({ ...water(polygons).file, waterway_lines: streams });
    return mask.streamCrossing([0,0], [0,-40*m], [0,40*m]);
  };
  const near: Point[] = [[-15*m, 11*m], [15*m, 11*m]];
  assert.ok(Math.abs(check([near])![1] / m - 11) < 1e-8);
  const detailed: Point[] = [[-15*m, 10*m], [-1*m, 11*m], [1*m, 11*m], [15*m, 12*m]];
  assert.ok(Math.abs(check([detailed])![1] / m - 11) < 1e-8);
  assert.equal(check([detailed], true), null);
  assert.equal(check([detailed.slice(1)]), null); // short fragment
  assert.equal(check([detailed.slice(0, 3), detailed.slice(2)]), null); // two ways
  assert.equal(check([[[-20*m,40*m],[-1*m,11*m],[20*m,11*m]]]), null); // sharp corner
  assert.equal(check([[[-1*m,11*m],[-3*m,11*m],[20*m,11*m]]]), null); // reversal
  assert.equal(check([near], true), null);
  assert.equal(check([near, [[-20*m,-15*m],[20*m,-15*m]]]), null);
  assert.equal(check([[[-20*m,30*m],[20*m,30*m]]]), null);
  assert.equal(check([[[-2*m,11*m],[20*m,11*m]]]), null);
  assert.equal(check([[[-9*m,-10*m],[9*m,30*m]]]), null);
});

test("pool packet keeps hole edges and the coverage boundary, without point segments", () => {
  const w = water([[rect(-1, -1, 1, 1), rect(-0.25, -0.25, 0.25, 0.25)]]);
  const packet = w.poolBankSegments();
  assert.equal(packet.length, 12 * 4);
  assert.deepEqual([...packet.slice(0, 4)], [-2, -2, -2, 2]);
  assert.deepEqual([...packet.slice(32, 36)], [-0.25, -0.25, 0.25, -0.25]);
  for (let i = 0; i < packet.length; i += 4)
    assert.notDeepEqual(packet.slice(i, i + 2), packet.slice(i + 2, i + 4));
});
