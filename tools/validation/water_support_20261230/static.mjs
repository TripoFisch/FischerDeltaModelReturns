// Static support at interleaved centre positions and representative cell interiors.
// Only the ambient layer is tested. No filtering by zoom, gate or particle count.
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const [root,cache,output]=process.argv.slice(2);
const read=path=>JSON.parse(readFileSync(path));
const {DisplayWater}=await import(pathToFileURL(resolve(root,'ui/src/ui/displayWater.ts')));
const {pointOnLine,cumulative}=await import(pathToFileURL(resolve(root,'ui/src/ui/reach.ts')));
const inputs=read(new URL('./inputs.json',import.meta.url));
const results={};
for(const [name, fields] of Object.entries(inputs)){
    const file=read(resolve(root,'regions',name,'display_water.json'));
    if(!process.argv.includes("--marsh")) file.geojson.features=file.geojson.features.filter(f=>f.properties?.study!=="marsh-water-20261230");
    const water=new DisplayWater(file);
    const [w,s,e,n]=water.file.coverage_bbox;
    const blank=()=>({tested:0,water:0,stream:0,unsupported:0,outside:0});
    results[name]={};
    for(const reach of Object.keys(fields.geometry)){
        const body=read(resolve(cache,'data',name,reach+'.json'));
        const r={diagnostic:blank(),check:blank(),poolSeeds:blank()};
        if(body.lines) r.byChannel={};
        function check(p,hit,stream){
            hit.tested++;
            if(p[0]<w||p[0]>e||p[1]<s||p[1]>n)hit.outside++;
            else if(water.contains(p))hit.water++;
            else if(stream?.())hit.stream++;
            else hit.unsupported++;
        }
        for (const [k,line] of (body.lines??[]).entries()){
            const g=body.elements[k], half=(g.ambient_width_m??g.display_width_m??g.width_m??50)/2;
            const seen=r.diagnostic.unsupported+r.check.unsupported;
            const cumulativeDistances=cumulative(line);
            for(let j=0;j<100;j++){
                const step=(j+0.5)/100;
                const p=pointOnLine(line,cumulativeDistances,step);
                const hit=j%2===0?r.diagnostic:r.check;
                const left=()=>pointOnLine(line,cumulativeDistances,step,-1,half);
                const right=()=>pointOnLine(line,cumulativeDistances,step,1,half);
                check(p,hit,()=>water.onStream(p)||((!body.network||process.argv[5]==="networks")&&water.streamCrossing(p,left(),right())));
            }
            const missed=r.diagnostic.unsupported+r.check.unsupported-seen;
            if(missed)r.byChannel[g.name??g.id??k]=missed;
        }
        for (const p of body.pools??[])for(const point of p.points??[])check(point,r.poolSeeds);
        for (const tri of body.triangles??[]){
            for (const [k,weights] of [[1/3,1/3,1/3],[.1,.2,.7],[.7,.1,.2],[.2,.7,.1]].entries()){
                const xy=['lon','lat'].map(a=>tri.reduce((v,i,j)=>v+body[a][i]*weights[j],0));
                check(xy,k%2===0?r.diagnostic:r.check);
            }
        }
        results[name][reach]=r;
        console.log(name,reach,r.diagnostic.unsupported+r.check.unsupported,r.diagnostic.outside+r.check.outside,r.diagnostic.tested*2,r.poolSeeds.unsupported);
    }
}
writeFileSync(output,JSON.stringify(results,null,2)+'\n');
