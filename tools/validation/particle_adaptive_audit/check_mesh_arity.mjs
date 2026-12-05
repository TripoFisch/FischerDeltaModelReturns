import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';

const [directory, output, expected] = process.argv.slice(2);
const modulePath = resolve(directory, 'fdmr_wasm.js');
const wasmPath = resolve(directory, 'fdmr_wasm_bg.wasm');
const { initSync, MeshEngine } = await import(pathToFileURL(modulePath));
initSync({ module: readFileSync(wasmPath) });
const cases = [
  ['valid', [0, 1, 2], [], [], []],
  ['triangle_tail', [0, 1, 2, 999], [], [], []],
  ['edge_tail', [0, 1, 2], [0], [], []],
  ['handoff_id_missing', [0, 1, 2], [], [0, 1], []],
];
const rows = cases.map(([name, triangles, open, handoff, ids]) => {
  try {
    const mesh = new MeshEngine(new Float64Array([0, 100, 0]), new Float64Array([0, 0, 100]),
      new Float64Array([10, 10, 10]), new Uint32Array(triangles), new Uint32Array(open),
      new Uint32Array(handoff), new Uint32Array(ids), 0, 1, 0);
    mesh.free();
    return { name, accepted: true };
  } catch (error) {
    return { name, accepted: false, error: String(error) };
  }
});
const hash = path => createHash('sha256').update(readFileSync(path)).digest('hex');
const receipt = { cases: rows, source_sha256: hash(process.argv[1]), js_sha256: hash(modulePath), wasm_sha256: hash(wasmPath) };
writeFileSync(output, JSON.stringify(receipt, null, 2) + '\n');
console.log(JSON.stringify(receipt));
if (!rows[0].accepted || rows.slice(1).some(row => row.accepted !== (expected === 'accepted'))) {
  throw new Error('Constructor arity behavior differs from the stated before/after expectation');
}
