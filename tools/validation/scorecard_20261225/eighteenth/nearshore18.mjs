import {readFileSync} from 'node:fs';
import {beams} from '../twelfth/radiation.mjs';
import {solve} from '../ninth/momentum.mjs';

const cfg=JSON.parse(readFileSync(0,'utf8'));
function boundary(sign) {
  return (i,k,offshore)=>{
    const flux=cfg.flux[i][offshore ? (sign<0?0:1) : 2];
    if(!flux) throw Error('Parent did not supply a required wave component');
    return cfg.weights[k].reduce((s,[j,p])=>s+p*flux[j],0)/1e6;
  };
}
// Hold the hydrodynamic grid and incident spectrum fixed. Only the depth
// passed into the local wave calculation uses subcell wetting.
import {moments, breakingDepth} from './surf18.mjs';
const depth=cfg.depth.slice();
const field=beams({...cfg,depth},null,boundary);
const adjust=['surf','wet','both','combined'].includes(cfg.mode);
const cells=adjust && cfg.terrain.map(z=>z && moments(z));
function update(i,eta,...rest) {
  if(adjust) {
    for(let k=0;k<depth.length;k++) if(cells[k]) {
      depth[k]=breakingDepth(cells[k],eta[k],cfg.mode==='wet')-eta[k];
    }
  }
  return field.update(i,eta,...rest);
}
const r=solve(cfg,null,update);
if(field)r.waves=field.checks;
process.stdout.write(JSON.stringify(r));
