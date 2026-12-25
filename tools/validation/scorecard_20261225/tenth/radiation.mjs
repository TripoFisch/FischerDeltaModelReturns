// Normal transport per unit face length. An ocean head plus zero external
// velocity sets the incoming characteristic. Keep the outgoing wave free.
import { readFileSync } from 'node:fs';
import { solve } from '../ninth/momentum.mjs';

export function linear(left,right,h,width) {
  return width * Math.sqrt(9.81*h) * (left-right);
}

// Nonlinear simple wave with the same sill on both sides. Keep the
// interior invariant, recover velocity relative to resting offshore water.
export function invariant(left,right,h,width,side) {
  const a = Math.sqrt(Math.max(0,h + left - Math.max(left,right)));
  const b = Math.sqrt(Math.max(0,h + right - Math.max(left,right)));
  const inside=side>0?b:a;
  return 2*Math.sqrt(9.81)*(a-b)*inside**2*width;
}
if(process.argv.includes('--ocean')){
  const cfg=JSON.parse(readFileSync(0,'utf8'));
  const flux={linear,invariant,fixed:null};
  if(!Object.hasOwn(flux,cfg.edge)) throw Error('Unknown boundary');
  process.stdout.write(JSON.stringify(solve(cfg,flux[cfg.edge])));
}
