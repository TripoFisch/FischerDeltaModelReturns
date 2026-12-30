"""Check the worker's channel dispatch on generated inputs. Needs Node 22.17+."""
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
COMPUTE = ROOT / "ui/src/compute"
source = (COMPUTE / "worker.ts").read_text()


def between(start, end):
    a = source.index(start)
    return source[a:source.index(end, a)]


# Use the worker's real insertion and replay branches. The engine spy records
# the call boundary only. No wasm, remote data or gauge samples are needed.
code = """
import assert from 'node:assert/strict';
const places = {substances:{foc:0.1}};
const PARCELS_PER_RELEASE = 20000;
"""
if 'from "./sediment"' in source:
    code += (COMPUTE / "sediment.ts").read_text()
code += between("function kdOf(", "/** A library place")
code += """
const fields = ['ssc', 'erosion', 'bed_mud'];
const cases = {
  full: {}, suspended: {fields:['ssc'],speed:0}, noSpeed:{speed:0},
  negative:{speed:-1}, infinite:{speed:Infinity}, noWidth:{width:0},
  noBed:{fields:['ssc','erosion']}, noErosion:{fields:['ssc','bed_mud']},
  noSsc:{fields:['erosion','bed_mud']}, pool:{element:1}, none:{fields:[]}
};
const results = {};
for (const [key, spec] of Object.entries(cases)) {
  const index = {reaches:[{id:'river', quality_fields:spec.fields??fields,
    sediment:{settling_velocity_m_s:spec.speed??0.0001}}]};
  const T = {length:[250]};
  const net = {id:'river',quality:true,widths:[spec.width??50],releases:[]};
  const base = {duration:0,start:10,mass:10,substance:'test'};
  const outcomes = [];
  const call = (kind, args) => {
    assert.deepEqual(args.slice(0,8),[spec.element??0,0.5,spec.element?0:250,10,0,10,'test',20000]);
    if (kind === 'bind') assert.equal(args[8],10000);
    outcomes.push(kind);
  };
  const ne = {add_bound_release:(...args)=>call('bind',args),add_release:(...args)=>call('ordinary',args)};
  for (const [def,direct] of [[{kd_l_kg:1e4},null],[{koc_l_kg:1e5},null],[null,1e4],[null,null]]) {
    const r = {network:{id:net.id,element:spec.element??0,fraction:0.5},kd:direct};
"""
code += between("} else if (r.network && net) {", "} else {").split("{", 1)[1]
code += """
  }
  for (let build=0;build<2;build++) {
"""
code += between("for (const r of net.releases) {", "const { owned, cuts }")
code += """
  }
  assert.deepEqual(outcomes.slice(0,4),outcomes.slice(4));
  assert.equal(outcomes[3],'ordinary');
  results[key] = outcomes.slice(0,4);
}
console.log(JSON.stringify(results,null,2));
"""
with tempfile.TemporaryDirectory() as temp:
    f = Path(temp, 'dispatch.mts')
    f.write_text(code)
    subprocess.run(['node', '--experimental-strip-types', str(f)], check=True)
