// Diagnostic only. Use the real placement helper and reject contact with any bank.
import {readFileSync,writeFileSync} from 'node:fs';
import {DisplayWater} from '../../../ui/src/ui/displayWater.ts';
import {pointOnLine,cumulative,metres} from '../../../ui/src/ui/reach.ts';
const read=p=>JSON.parse(readFileSync(p));
const results={};
const side=(a,b,c)=>Math.sign((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]));
for(const name of ['columbia','ny-harbor','rhine-meuse','venice-lagoon']){
  const body=read(process.argv[2]+'/data/'+name+'/tidal.json');
  const water=new DisplayWater(read('regions/'+name+'/display_water.json'));
  const clear=(a,b)=>{
    if(!water.contains(a)||!water.contains(b))return false;
    const box=[Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.max(a[0],b[0]),Math.max(a[1],b[1])];
    return !water.edges.query(box).some(({a:p,b:q})=>side(a,b,p)*side(a,b,q)<=0&&side(p,q,a)*side(p,q,b)<=0);
  };
  const blank=()=>({gate:0,open:0,ambiguous:0,found:0});
  const stats=[blank(),blank()],hits=[];
  for(const [k,line] of body.lines.entries()){
    const g=body.elements[k],cum=cumulative(line);
    const half=(g.ambient_width_m??g.display_width_m??g.width_m??50)/2;
    const length=line.slice(1).reduce((s,p,j)=>s+metres(p,line[j]),0);
    const offset=20/length;
    for(let i=0;i<100;i++){
      const step=(i+.5)/100, pos=(u,side=0,width=0)=>pointOnLine(line,cum,u,side,width);
      const c=pos(step),r=stats[i%2];
      if(water.contains(c)||water.onStream(c)||water.streamCrossing(c,pos(step,-1,half),pos(step,1,half)))continue;
      if(g.name.startsWith('gate:')){ r.gate++;continue }
      r.open++;
      if(step<=offset||step+offset>=1||half<=5) continue;
      const choices=[-1,1].filter(sign=>{
        const pt=pos(step,sign,5);
        return clear(pos(step-offset),pt)&&clear(pt,pos(step+offset));
      });
      if(choices.length===1){r.found++; hits.push({name:g.name,step,side:choices[0]})}
      if(choices.length>1)r.ambiguous++;
    }
  }
  console.log(name,stats);
  results[name]={diagnostic:stats[0],check:stats[1],hits};
}
writeFileSync(new URL('./bend-results.json',import.meta.url),JSON.stringify(results,null,2)+'\n');
