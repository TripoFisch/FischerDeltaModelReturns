// Sample both parent rays and the shared wind sea before their stresses
// are combined. Energy flux is proportional to group speed times Hs².
import {readFileSync} from 'node:fs';
if(process.argv.at(-1)==='--ocean') process.argv.pop();
const {beams}=await import('../twelfth/radiation.mjs');
const {solve}=await import('../ninth/momentum.mjs');
const cfg=JSON.parse(readFileSync(0,'utf8'));
const {samples}=cfg;
const rows=samples && Array.from({length:cfg.sea.length-1},()=>[null,null,null]);
function observer(sign){
  return (i,offshore,flux)=>{
    if(!offshore && sign===1) return;
    const j=offshore ? (sign<0?0:1):2;
    rows[i][j]=samples.map(k=>Math.round(flux[k]*1e6));
  };
}
const field=beams(cfg, samples ? observer : null);
const r=solve(cfg,null,field.update);
r.waves=field.checks;
if(samples)r.irradiance=rows;
process.stdout.write(JSON.stringify(r));
