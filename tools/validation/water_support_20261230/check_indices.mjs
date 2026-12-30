import {readFileSync,writeFileSync} from 'node:fs';
import {DisplayWater} from '../../../ui/src/ui/displayWater.ts';
const H='tools/validation/water_support_20261230', G=process.argv[2];
const file=JSON.parse(readFileSync('regions/sf-bay-delta/display_water.json'));
const candidate=new DisplayWater(file);
file.geojson.features=file.geojson.features.filter(f=>!f.properties?.study);
const original=new DisplayWater(file);
const body=JSON.parse(readFileSync(G+'/data/sf-bay-delta/delta.json'));
const metric=JSON.parse(readFileSync(H+'/hull-results.json'));
const results={};
for(const p of body.pools){
  const name=p.id.split(':')[0], a=results[name]??={samples:0,before:0,after:0,disagree:0};
  const target=new Set(metric.areas[name]?.new_indices??[]);
  for(const [i,point] of (p.points??[]).entries()){
    const prior=original.contains(point), after=candidate.contains(point);
    a.samples++;
    if(!prior)a.before++;
    if(!after)a.after++;
    if((after&&!prior)!==target.has(i))a.disagree++;
  }
}
console.log(results);
writeFileSync(H+'/hull-indices.json',JSON.stringify(results,null,2)+'\n');
