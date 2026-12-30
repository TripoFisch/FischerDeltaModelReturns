// Distinguish mixed mesh footprints from entirely unsupported interiors.
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const [root,cache,output]=process.argv.slice(2);
const read=p=>JSON.parse(readFileSync(p));
const {DisplayWater}=await import(pathToFileURL(resolve(root,'ui/src/ui/displayWater.ts')));
const {pointOnLine,cumulative}=await import(pathToFileURL(resolve(root,'ui/src/ui/reach.ts')));
const inputs=read(new URL('./inputs.json',import.meta.url));
const results={};
for(const [name, fields] of Object.entries(inputs)){
    const file=read(resolve(root,'regions',name,'display_water.json'));
    const water=new DisplayWater(file);
    for(const reach of Object.keys(fields.geometry)){
        const body=read(resolve(cache,'data',name,reach+'.json'));
        if(!body.triangles)continue;
        const mixed={total:0,allDry:0,allWet:0,mixed:0,dryInMixed:0,dryInAllDry:0};
        for (const tri of body.triangles){
            let count=0;
            for (const weights of [[1/3,1/3,1/3],[.1,.2,.7],[.7,.1,.2],[.2,.7,.1]]){
                const xy=['lon','lat'].map(a=>tri.reduce((v,i,j)=>v+body[a][i]*weights[j],0));
                count+=Number(water.contains(xy));
            }
            if(count===0){mixed.allDry++;mixed.dryInAllDry+=4}
            else if(count===4)mixed.allWet++;
            else {mixed.mixed++;mixed.dryInMixed+=4-count}
            mixed.total++;
        }
        results[name+' '+reach]=mixed;
    }
    if(name!=='sf-bay-delta')continue;
    const body=read(resolve(cache,'data',name,'delta.json'));
    const base=new DisplayWater({...file,geojson:{...file.geojson,features:file.geojson.features.filter(f=>f.properties?.study!=="marsh-water-20261230")}});
    const blocked=[];
    for(const [k,line] of body.lines.entries()){
        const el=body.elements[k];
        const half=(el.ambient_width_m??el.display_width_m??el.width_m??50)/2;
        const dist=cumulative(line);
        for(let i=0;i<100;i++){
            const step=(i+.5)/100;
            const c=pointOnLine(line,dist,step);
            if(water.contains(c)||water.onStream(c))continue;
            const a=pointOnLine(line,dist,step,-1,half),b=pointOnLine(line,dist,step,1,half);
            const former=base.streamCrossing(c,a,b);
            if(!former||water.streamCrossing(c,a,b))continue;
            blocked.push({id:el.id,step,centre:c,stream:former,marshEdgeBetween:true,
                waterOnLine:water.contains(former)});
        }
    }
    results.blocked=blocked;
}
console.log(results);
writeFileSync(output,JSON.stringify(results,null,2)+'\n');
