// Refresh the wave shadow and the hydraulic opening together at six-minute
// forcing intervals. The gate replaces part of one shared face, never storage.
import {readFileSync} from 'node:fs';
import {beams} from '../twelfth/radiation.mjs';
import {solve} from '../ninth/momentum.mjs';
import {curve} from '../eighth/storage.mjs';

export function advanceGate(open, level, mode) {
  if (mode==='free') return 1;
  if (mode==='shut') return 0;
  if (mode!=='stage') throw Error('Unknown gate rule');
  return level>0.8 ? Math.max(0,open-0.5) : Math.min(1,open+0.5);
}

export function run(cfg) {
  const gate=cfg.structure, positions=[];
  function boundary(sign) {
    return (i,k,offshore)=>{
      const flux=cfg.flux[i][offshore ? (sign<0?0:1) : 2];
      if(!flux) throw Error('No incident energy');
      return cfg.weights[k].reduce((s,[j,p])=>s+p*flux[j],0)/1e6;
    };
  }
  // Each opening has a fixed obstruction map. The signed discharge and
  // all water levels continue across changes in gate state.
  const fields=new Map(), hist=cfg.probes.map(()=>[]);
  let opening=1;
  function update(i,eta,from,to,vertical,faces) {
    if (gate) {
      const {face, outside, mode, profiles}=gate;
      if (from[face]!==outside || to[face]!==outside+1 || vertical[face]) throw Error('Bad gate face');
      opening=advanceGate(opening,eta[outside],mode);
      faces[face]=curve(profiles[opening*2]);
      positions.push(opening);
    }
    if(!fields.has(opening)) fields.set(opening,beams(cfg,null,boundary));
    const field=fields.get(opening);
    const a=field.update(i,eta,from,to,vertical,faces);
    for(let j=0;j<hist.length;j++) hist[j].push(field.checks.probes[j].at(-1));
    return a;
  }
  const result=solve(cfg,null,update);
  const checks=Array.from(fields.values(),v=>v.checks);
  result.waves={...checks[0],probes:hist,
    maxHs:Math.max(...checks.map(c=>c.maxHs)),
    maximumRatio:Math.max(...checks.map(c=>c.maximumRatio))};
  result.positions=positions;
  return result;
}
if (process.argv.at(-1)==='--nest') {
  process.stdout.write(JSON.stringify(run(JSON.parse(readFileSync(0,'utf8')))));
}
