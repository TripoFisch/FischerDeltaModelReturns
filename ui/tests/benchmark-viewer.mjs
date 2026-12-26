// Node >=22.13. No browser/FPS claim: this measures only drawing-data work.
// Save unmodified reach.ts/layers.ts/map.ts in BASELINE before editing, or obtain them
// from the recorded baseline Git revision. Both variants receive identical
// deterministic inputs; exact output equality is checked outside timing.
// node tests/benchmark-viewer.mjs --baseline-dir BASELINE --output results.json
// Optional --geometry published-network.json adds its real channel shapes.
import { readFile, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { stripTypeScriptTypes } from "node:module";
import { createHash } from "node:crypto";
import { performance } from "node:perf_hooks";
import { cpus } from "node:os";
import assert from "node:assert/strict";

const args = Object.fromEntries(Array.from({ length: (process.argv.length - 2) / 2 }, (_, i) => process.argv.slice(2 + i * 2, 4 + i * 2)));
if (!args["--baseline-dir"] || !args["--output"]) throw new Error("--baseline-dir and --output are required");
const sha = (s) => createHash("sha256").update(s).digest("hex");
const inputs = {};
async function moduleAt(path, key) {
  if (path instanceof URL) path = fileURLToPath(path);
  const source = await readFile(path, "utf8");
  inputs[key] = { path: resolve(path), sha256: sha(source) };
  return import(`data:text/javascript;base64,${Buffer.from(stripTypeScriptTypes(source)).toString("base64")}`);
}
const baseline = {
  reach: await moduleAt(resolve(args["--baseline-dir"], "reach.ts"), "baseline_reach"),
  layers: await moduleAt(resolve(args["--baseline-dir"], "layers.ts"), "baseline_layers"),
};
const candidate = {
  reach: await moduleAt(new URL("../src/ui/reach.ts", import.meta.url), "candidate_reach"),
  layers: await moduleAt(new URL("../src/ui/layers.ts", import.meta.url), "candidate_layers"),
};
const canvas = await moduleAt(new URL("../src/ui/particleCanvas.ts", import.meta.url), "particle_canvas");
async function frameDrawing(path, key, layers) {
  if (path instanceof URL) path = fileURLToPath(path);
  const source = await readFile(path, "utf8");
  inputs[key] = { path: resolve(path), sha256: sha(source) };
  // Exercise the actual drawFrame function, excluding browser-only module
  // setup. Source writes are captured below; this does not measure MapLibre.
  const start = source.indexOf("export function drawFrame(");
  assert.ok(start > 0);
  const body = stripTypeScriptTypes(source.slice(start)).replace("export function", "function");
  const paint = stripTypeScriptTypes(source.match(/function pollutantColour\([\s\S]*?\n}/)[0]);
  // The fallback still computes a shape before choosing its GeoJSON sink.
  return new Function("volumeShapeFor", "MIN_VISIBLE_LOG_MGL", "colour", "fade", "FLOOD_OVER", "FLOOD_WATER", "POLLUTANT_STOPS", `
    const MAX_DRAWN_PARCELS=4000, PX_PER_MESH_PARTICLE=64, RING='#ffcc00';
    let drawnCertainty=1, drawnRings=false;
    ${paint}\n${body}\nreturn drawFrame;
  `)(canvas.volumeShapeFor, canvas.MIN_VISIBLE_LOG_MGL, layers.colour, layers.fade, layers.FLOOD_OVER, layers.FLOOD_WATER, layers.POLLUTANT_STOPS);
}
baseline.draw = await frameDrawing(resolve(args["--baseline-dir"], "map.ts"), "baseline_map", baseline.layers);
candidate.draw = await frameDrawing(new URL("../src/ui/map.ts", import.meta.url), "candidate_map", candidate.layers);
const reports = [];
const quantile = (xs, q) => [...xs].sort((a, b) => a - b)[Math.floor((xs.length - 1) * q)];
let consumed = 0;
function compare(name, before, after, count) {
  assert.deepEqual(after(), before(), `${name}: all drawing outputs must match exactly`);
  for (let i = 0; i < 5; i++) { before(); after(); }
  const samples = [[], []];
  for (let i = 0; i < 30; i++) {
    // Alternate order to reduce thermal/JIT/order effects. Retain all samples.
    for (const k of i % 2 ? [1, 0] : [0, 1]) {
      const start = performance.now();
      const out = (k ? after : before)();
      samples[k].push(performance.now() - start);
      consumed += out.length;
    }
  }
  const [oldMedian, newMedian] = samples.map((s) => quantile(s, 0.5));
  reports.push({ name, count, exact_output_equal: true, baseline_ms: { median: oldMedian, p95: quantile(samples[0], 0.95), samples: samples[0] }, candidate_ms: { median: newMedian, p95: quantile(samples[1], 0.95), samples: samples[1] }, ratio_candidate_to_baseline: newMedian / oldMedian });
}

function placement(lines, count, name) {
  const cumulatives = lines.map(baseline.reach.cumulative);
  const run = (m) => () => Array.from({ length: count }, (_, i) => {
    const k = i % lines.length;
    return m.reach.pointOnLine(lines[k], cumulatives[k], ((i * 7919) % 100003) / 100003, (i % 13 - 6) / 6, 40);
  });
  compare(name, run(baseline), run(candidate), count);
}
for (const n of [4, 32, 305]) {
  const line = Array.from({ length: n }, (_, i) => [-122 + i * 0.0001, 38 + Math.sin(i * 0.15) * 0.001]);
  for (const count of [3000, 30000]) placement([line], count, `placement_${n}_vertices_${count}_particles`);
}
if (args["--geometry"]) {
  const data = await readFile(args["--geometry"], "utf8");
  inputs.geometry = { path: resolve(args["--geometry"]), sha256: sha(data) };
  const g = JSON.parse(data);
  for (const count of [3000, 30000]) placement(g.lines, count, `published_network_${count}_particles`);
}
for (const count of [3000, 30000]) {
  const names = Object.keys(baseline.layers.SCALES);
  const run = (m) => () => Array.from({ length: count }, (_, i) => {
    const name = names[i % names.length], v = ((i * 1471) % 10007) / 101, certainty = (i % 101) / 100;
    return m === baseline ? m.layers.fade(m.layers.colour(name, v), certainty) : m.layers.colour(name, v, certainty);
  });
  compare(`coloured_particles_${count}`, run(baseline), run(candidate), count);
}
for (const count of [3000, 30000]) {
  for (const layer of ["plain", "salinity"]) {
    const floats = (n, fn) => Float32Array.from({ length: n }, (_, i) => fn(i));
    const line = Array.from({ length: 305 }, (_, i) => [-122 + i * 0.0001, 38 + Math.sin(i * 0.15) * 0.001]);
    const geometry = { elements: [{ start_m: 0, end_m: 10000, width_m: 80 }], lines: [line] };
    const frame = {
      layer, certainty: 0.73, lines: [], networks: [],
      particleX: floats(3000, (i) => i / 3000 * 10000), particleLateral: floats(3000, (i) => (i % 13 - 6) / 6),
      particleSpeed: floats(3000, (i) => i % 20 / 10), particleValue: floats(3000, (i) => i % 340 / 10),
      parcelX: new Float32Array(), parcelConcentration: new Float32Array(),
      meshes: [{ id: "test", certainty: 0.73, particleTriangle: new Uint32Array(count), particleWeights: floats(2 * count, (i) => (i % 1000) / 2000), particleSpeed: floats(count, (i) => (i % 20) / 10), particleValue: floats(count, (i) => i % 340 / 10), parcelTriangle: new Uint32Array(8000), parcelWeights: floats(16000, (i) => (i % 1000) / 2000), parcelConcentration: floats(8000, (i) => (i % 100) / 10000) }],
    };
    const mesh = { id: "test", area: () => ({ m2: 1e9, lat: 38 }), place: (_, a, b) => [-122.5 + a * 0.3, 37.7 + b * 0.3] };
    const run = (m) => {
      const reach = new m.reach.Reach(geometry);
      return () => {
        const output = [];
        const map = { getSource: () => ({ setData: (data) => output.push(JSON.stringify(data)) }), getZoom: () => 12, setPaintProperty: () => {} };
        m.draw(map, reach, frame, [], [mesh]);
        return output;
      };
    };
    compare(`frame_geojson_and_serialization_${layer}_${count}_mesh_particles`, run(baseline), run(candidate), count + 3000 + 4000);
  }
}
// Boundary, absent-field and non-finite display cases are checked too, outside
// timing. The ordinary output comparison covers every generated particle.
for (const name of ["plain", "contaminant", ...Object.keys(baseline.layers.SCALES)]) {
  for (const value of [NaN, -Infinity, Infinity, -1, 0, 0.005, 0.5, 1, 2, 13.3, 18, 20, 30, 34, 1000]) {
    for (const certainty of [NaN, -1, 0, 0.3, 1, 2]) {
      const old = baseline.layers.fade(baseline.layers.colour(name, value), certainty);
      assert.equal(candidate.layers.colour(name, value, certainty), old);
    }
  }
  assert.deepEqual(candidate.layers.legend(name), baseline.layers.legend(name));
}
await writeFile(args["--output"], JSON.stringify({ created_utc: new Date().toISOString(), node: process.version, platform: process.platform, cpu: cpus()[0].model, method: "Exact-output comparison then 5 warmups and 30 alternating-order samples. Allocation and GC included. Main-thread data-construction microbenchmark only, not rendering, solver, network, or FPS.", inputs, reports, consumed }, null, 2) + "\n");
console.log(JSON.stringify(reports.map(({ name, baseline_ms, candidate_ms, ratio_candidate_to_baseline }) => ({ name, baseline_ms: baseline_ms.median, candidate_ms: candidate_ms.median, ratio_candidate_to_baseline })), null, 2));
