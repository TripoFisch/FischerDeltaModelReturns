// Approximate the measured first circular moment by two equal-energy rays.
// Each ray runs the same breaking and shelter model. Average stresses, never
// water levels. Hence no duplicate local wind source in the mean momentum.
import {readFileSync} from 'node:fs';
import {solve} from '../ninth/momentum.mjs';
// The existing module also provides a command-line runner on --ocean.
const cli=process.argv.at(-1)==='--ocean';
if(cli) process.argv.pop();
const {coastal}=await import('../eleventh/radiation.mjs');

export function beams(cfg, observe = null, incomingFlux = null) {
  const w=cfg.waves;
  const pair=[-1,1].map(sign=>coastal({...cfg,waves:{...w,
    bearing:w.bearing.map((a,i)=>a+sign*w.spread[i])}},
    observe && observe(sign),incomingFlux && incomingFlux(sign)));
  const checks={gaps:w.gaps, fallback:w.fallback, maxHs:0, maximumRatio:0,
    spreadDegrees:w.spread.map(x=>x*180/Math.PI), probes:pair[0].checks.probes.map(()=>[])};
  function update(...args) {
    const [a,b]=pair.map(field=>field.update(...args));
    for(let e=0;e<a.length;e++) a[e]=(a[e]+b[e])/2;
    for(const {checks:c} of pair) {
      checks.maxHs=Math.max(checks.maxHs,c.maxHs);
      checks.maximumRatio=Math.max(checks.maximumRatio,c.maximumRatio);
    }
    for(let i=0;i<checks.probes.length;i++) {
      const [x,y]=pair.map(field=>field.checks.probes[i].at(-1));
      checks.probes[i].push(Math.sqrt((x*x+y*y)/2));
    }
    return a;
  }
  return {update,checks};
}
if(cli) {
  const cfg=JSON.parse(readFileSync(0,'utf8'));
  const field=beams(cfg);
  const r=solve(cfg,null,field.update);
  r.waves=field.checks;
  process.stdout.write(JSON.stringify(r));
}
