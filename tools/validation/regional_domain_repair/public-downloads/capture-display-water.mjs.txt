import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const root=path.resolve(process.argv[2]), out=path.resolve(process.argv[3]);
const {PMTiles}=await import(pathToFileURL(path.join(root,'ui/node_modules/pmtiles/dist/esm/index.js')));
const {VectorTile}=await import(pathToFileURL(path.join(root,'ui/node_modules/@mapbox/vector-tile/index.js')));
const {PbfReader}=await import(pathToFileURL(path.join(root,'ui/node_modules/pbf/index.js')));
const z=12, digest=b=>createHash('sha256').update(b).digest('hex');
const tilexy=(lon,lat)=>[Math.floor((lon+180)/360*2**z),Math.floor((1-Math.asinh(Math.tan(lat*Math.PI/180))/Math.PI)/2*2**z)];
for(const region of ['rhine-meuse','columbia']){
 const reaches=region==='rhine-meuse'?['tidal','sea']:['tidal'];
 const box=[Infinity,Infinity,-Infinity,-Infinity], geometryHashes={};
 for(const reach of reaches){
  const raw=await fs.readFile(path.join(out,`${region}-geometry-${reach}.json`));geometryHashes[reach]=digest(raw);
  const g=JSON.parse(raw), points=g.lon?g.lon.map((x,i)=>[x,g.lat[i]]):g.lines.flat();
  const half=g.elements?Math.max(...g.elements.map(e=>e.width_m||0))/2:0;
  for(const [x,y] of points){const px=half/(111195*Math.cos(y*Math.PI/180)),py=half/111195;
   box[0]=Math.min(box[0],x-px);box[1]=Math.min(box[1],y-py);box[2]=Math.max(box[2],x+px);box[3]=Math.max(box[3],y+py);}
 }
 // Round outwards: all original geometry and its declared display width lie inside.
 const bbox=box.map((v,i)=>(i<2?Math.floor(v*1e6):Math.ceil(v*1e6))/1e6);
 const url=`https://tripofisch.com/sturgeon/${region}/basemap/${region}.pmtiles`,archive=new PMTiles(url);
 const header=await archive.getHeader(),metadata=await archive.getMetadata(),features=[],receipts=[];
 const [x0,y1]=tilexy(bbox[0],bbox[1]),[x1,y0]=tilexy(bbox[2],bbox[3]);
 const jobs=[];for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)jobs.push([x,y]);
 const folder=path.join(out,'water-tiles',region);await fs.mkdir(folder,{recursive:true});
 let cursor=0;
 await Promise.all(Array.from({length:4},async()=>{while(cursor<jobs.length){
  const [x,y]=jobs[cursor++],key=`${z}-${x}-${y}`,file=path.join(folder,key+'.mvt');
  let raw;try{raw=new Uint8Array(await fs.readFile(file));}catch(e){if(e.code!=='ENOENT')throw e;const response=await archive.getZxy(z,x,y);if(!response)throw Error(`Missing basemap tile ${region}/${key}`);raw=new Uint8Array(response.data);await fs.writeFile(file,raw,{flag:'wx'});}
  receipts.push({tile:[z,x,y],sha256:digest(raw),bytes:raw.length});
  const water=new VectorTile(new PbfReader(raw)).layers.water;
  if(water)for(let i=0;i<water.length;i++){const f=water.feature(i);if(f.type!==3)continue;const geo=f.toGeoJSON(x,y,z);geo.properties={kind:f.properties.kind,source_tile:key};features.push(geo);}
 }}));
 receipts.sort((a,b)=>a.tile[1]-b.tile[1]||a.tile[2]-b.tile[2]);
 features.sort((a,b)=>a.properties.source_tile.localeCompare(b.properties.source_tile));
 await fs.writeFile(path.join(out,`${region}-display-water-raw.geojson`),JSON.stringify({type:'FeatureCollection',features}),{flag:'wx'});
 await fs.writeFile(path.join(out,`${region}-display-water-source.json`),JSON.stringify({schema:1,region,reaches,coverage_bbox:bbox,url,z,header,metadata,geometryHashes,tiles:receipts},null,2),{flag:'wx'});
 console.log(JSON.stringify({region,coverage_bbox:bbox,tiles:jobs.length,features:features.length}));
}
