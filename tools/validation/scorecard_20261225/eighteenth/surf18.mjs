import {curve} from '../eighth/storage.mjs';

export function moments(beds) {
  const c=curve(beds);
  c.square=new Float64Array(c.n+1);
  for(let i=0;i<c.n;i++) c.square[i+1]=c.square[i]+c.z[i]**2;
  return c;
}

// Breaking height scales with depth. In surf mode, average squared
// depth over total area, assigning dry samples zero wave energy. In wet
// mode, use the hydraulic depth over just the flooded area.
export function breakingDepth(c,level,wetOnly=false) {
  let j=c.rank;
  while(j>0 && level<=c.z[j-1]) j--;
  while(j<c.n && level>c.z[j]) j++;
  c.rank=j;
  if(!j) return 0;
  if(wetOnly) return level-c.sum[j]/j;
  const second=j*level**2-2*level*c.sum[j]+c.square[j];
  return Math.sqrt(Math.max(0,second)/c.n);
}
