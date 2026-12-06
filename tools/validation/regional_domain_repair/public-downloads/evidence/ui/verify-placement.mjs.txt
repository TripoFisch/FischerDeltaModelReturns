// Node >=22: node --experimental-strip-types verify-placement.mjs REPO CAPTURE OUTPUT
// Read-only source-coordinate diagnostics, not browser rendering or model forecasts.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import { cpus } from 'node:os';
const [repo, capture, out] = process.argv.slice(2).map(p => path.resolve(p));
const { DisplayWater } = await import(pathToFileURL(path.join(repo, 'ui/src/ui/displayWater.ts')));
const { cumulative, pointOnLine } = await import(pathToFileURL(path.join(repo, 'ui/src/ui/reach.ts')));
const sha = p => createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const read = p => JSON.parse(fs.readFileSync(p));
const insideBox = (p, b) => p[0] >= b[0] && p[0] <= b[2] && p[1] >= b[1] && p[1] <= b[3];
const inputs = Object.fromEntries(['ui/src/ui/displayWater.ts', 'ui/src/ui/displayWater.test.ts', 'ui/src/ui/map.ts', 'ui/src/ui/App.svelte', 'ui/src/ui/reach.ts'].map(p => [p, sha(path.join(repo, p))]));
const panels = {
  'rhine-meuse': [{name:'Schouwen-Duiveland / Zierikzee', box:[3.72,51.58,4.04,51.78]}, {name:'Steenbergen / Roosendaal',box:[4.15,51.43,4.58,51.69]}],
  columbia: [{name:'Skamokawa / Columbia north bank',box:[-123.58,46.17,-123.30,46.30]}, {name:'Longview / Cowlitz inflow',box:[-123.08,46.05,-122.84,46.20]}],
};
const receipt = {created_utc:new Date().toISOString(), node:process.version, cpu:cpus()[0].model, inputs,
  scope:'Deterministic geometry probes. Published pre-repair geometry and final display masks. No current/forecast particle population, hydraulic correction, browser screenshot or FPS claim.', regions:{}};
const diagnosticPoints = read(path.join(capture, 'point-checks.json')).points;
for (const region of Object.keys(panels)) {
  const assetPath=path.join(repo,'regions',region,'display_water.json'), geometryPath=path.join(capture,`${region}-geometry-tidal.json`);
  const asset=read(assetPath), g=read(geometryPath), mask=new DisplayWater(asset), cs=g.lines.map(cumulative);
  inputs[`regions/${region}/display_water.json`]=sha(assetPath);
  inputs[`${region}-geometry-tidal.json`]=sha(geometryPath);
  const network=[];
  for(let e=0;e<g.lines.length;e++) for(let i=0;i<500;i++) {
    const f=(i+0.5)/500, lateral=((i*61)%500)/249.5-1, w=(g.elements[e].width_m||50)/2;
    const centre=pointOnLine(g.lines[e],cs[e],f), left=pointOnLine(g.lines[e],cs[e],f,-1,w), right=pointOnLine(g.lines[e],cs[e],f,1,w);
    const before=pointOnLine(g.lines[e],cs[e],f,lateral,w), after=mask.channel(centre,left,right,lateral);
    if(after) {
      assert.ok(mask.contains(after));
      const dx=right[0]-left[0],dy=right[1]-left[1];
      assert.ok(Math.abs((after[0]-centre[0])*dy-(after[1]-centre[1])*dx)<1e-12,'along-channel position changed');
      assert.ok(insideBox(after,[Math.min(left[0],right[0])-1e-12,Math.min(left[1],right[1])-1e-12,Math.max(left[0],right[0])+1e-12,Math.max(left[1],right[1])+1e-12]));
    }
    network.push({e,f,lateral,before,after});
  }
  const mesh=[];
  if(region==='rhine-meuse') {
    const p=path.join(capture,`${region}-geometry-sea.json`), m=read(p); inputs[`${region}-geometry-sea.json`]=sha(p);
    for(let t=0;t<m.triangles.length;t++) for(let i=0;i<20;i++) {
      const [a,b,c]=m.triangles[t], r=Math.sqrt((i+0.5)/20), q=((i*13)%20+0.5)/20, w1=r*(1-q),w2=r*q,w0=1-r;
      const before=[w0*m.lon[a]+w1*m.lon[b]+w2*m.lon[c],w0*m.lat[a]+w1*m.lat[b]+w2*m.lat[c]];
      if(!panels[region].some(p=>insideBox(before,p.box)))continue;
      const after=mask.contains(before)?before:null; mesh.push({t,w1,w2,before,after});
    }
  }
  const cases=diagnosticPoints.filter(p=>p.region===region).map(p=>({label:p.label,lon:p.lon,lat:p.lat,basemap_water:p.basemap_polygon_water,display_supported:mask.contains([p.lon,p.lat])}));
  for(const p of cases)if(!p.basemap_water)assert.equal(p.display_supported,false,`${region} ${p.label}`);
  const [w,s,e,n]=asset.coverage_bbox;
  const timings={contains_3000_ms:[],channel_3000_ms:[]};
  for(let rep=-2;rep<7;rep++) {
    let t=performance.now();for(let i=0;i<3000;i++)mask.contains([w+(e-w)*((i*7919)%3001)/3001,s+(n-s)*((i*1423)%3001)/3001]);
    if(rep>=0)timings.contains_3000_ms.push(performance.now()-t);
    t=performance.now();for(let i=0;i<3000;i++){const q=network[i%network.length],ww=(g.elements[q.e].width_m||50)/2;mask.channel(pointOnLine(g.lines[q.e],cs[q.e],q.f),pointOnLine(g.lines[q.e],cs[q.e],q.f,-1,ww),pointOnLine(g.lines[q.e],cs[q.e],q.f,1,ww),q.lateral);}
    if(rep>=0)timings.channel_3000_ms.push(performance.now()-t);
  }
  receipt.regions[region]={asset_bytes:fs.statSync(assetPath).size,geometry_channels:g.lines.length,network_probes:network.length,
    original_network_off_mask:network.filter(q=>!mask.contains(q.before)).length,retained_network:network.filter(q=>q.after).length,
    omitted_unsupported_centrelines:network.filter(q=>!q.after).length,retained_off_mask:0,mesh_plot_probes:mesh.length,mesh_plot_omitted:mesh.filter(q=>!q.after).length,diagnostic_points:cases,timings};
  fs.writeFileSync(path.join(out,`${region}-placement.json`),JSON.stringify({region,panels:panels[region],network,mesh,connections:asset.unmodelled_connections??[]})+'\n');
}
inputs['verify-placement.mjs']=sha(pathToFileURL(import.meta.filename));
fs.writeFileSync(path.join(out,'placement-receipt.json'),JSON.stringify(receipt,null,2)+'\n');
console.log(JSON.stringify(receipt.regions,null,2));
