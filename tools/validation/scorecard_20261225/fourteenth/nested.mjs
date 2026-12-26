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
const field=cfg.waves && beams(cfg,null,boundary);
const r=solve(cfg,null,field?.update);
if(field)r.waves=field.checks;
process.stdout.write(JSON.stringify(r));
