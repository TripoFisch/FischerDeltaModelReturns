// Use the actual TypeScript bank checks and the candidate Rust collision guard.
import {readFileSync,writeFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const root=process.argv[2], cache=process.argv[3];
const load=(path)=>JSON.parse(readFileSync(path));
const {DisplayWater}=await import(pathToFileURL(resolve(root,'ui/src/ui/displayWater.ts')));
const inputs=load(new URL('./inputs.json',import.meta.url));
const blank=()=>({dryStarts:0,starts:0,steps:0,controlMoves:0,guardedMoves:0,controlDry:0,guardedDry:0,
    controlCrossings:0,rejectedCrossings:0,wetToWetAcrossBank:0,controlFinalDry:0,guardedFinalDry:0,controlStuck:0,guardedStuck:0});
const results={};
for(const [name, fields] of Object.entries(inputs)){
    const file=load(resolve(root,'regions',name,'display_water.json'));
    if(!process.argv.includes('--marsh')&&!process.argv.includes('--hull')) file.geojson.features=file.geojson.features.filter(f=>f.properties?.study!=="marsh-water-20261230");
    const water=new DisplayWater(file);
    const edges=water.poolBankSegments(), pools=[];
    for(const reach of Object.keys(fields.geometry)){
        const body=load(resolve(cache,'data',name,reach+'.json'));
        pools.push(...(body.pools??[]).map(p=>p.points??[]).filter(p=>p.length));
    }
    const xyz=[edges.length/4,...pools.map(p=>[p.length,...p.flat()])];
    const packet=Buffer.concat([new Float64Array([xyz[0]]),edges,...xyz.slice(1).map(v=>new Float64Array(v))].map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength)));
    const child=spawnSync(resolve(cache,'probe'),[],{input:packet,maxBuffer:100*1024**2});
    assert.equal(child.status,0,String(child.stderr));
    const output=child.stdout;
    let offset=0;
    const stats=[blank(),blank()];
    for(const pool of pools) for(const [i,start] of pool.entries()){
        const r=stats[i%2];
        if(!water.contains(start)){r.dryStarts++; offset+=33*60; continue}
        r.starts++;
        let wetA=true,wetB=true,movesA=0,movesB=0;
        for(let j=0;j<60;j++){
            const oldA=wetA;
            wetA=water.contains([output.readDoubleLE(offset),output.readDoubleLE(offset+8)]);
            wetB=water.contains([output.readDoubleLE(offset+16),output.readDoubleLE(offset+24)]);
            const status=output[offset+32]; offset+=33;
            r.steps++;movesA+=status&1;movesB+=(status>>1)&1;
            if(!wetA)r.controlDry++;
            if(!wetB)r.guardedDry++;
            if(status&4){r.controlCrossings++; if(oldA&&wetA)r.wetToWetAcrossBank++}
            if(status&8)r.rejectedCrossings++;
        }
        r.controlMoves+=movesA;r.guardedMoves+=movesB;
        if(!wetA)r.controlFinalDry++;
        if(!wetB)r.guardedFinalDry++;
        if(!movesA)r.controlStuck++;
        if(!movesB)r.guardedStuck++;
    }
    assert.equal(output.length,offset);
    console.log(name,stats.map(r=>[r.starts,r.dryStarts,r.controlDry,r.guardedDry,r.guardedMoves/r.controlMoves,r.guardedStuck]));
    results[name]={pools:pools.length,edges:edges.length/4,diagnostic:stats[0],check:stats[1]};
}
writeFileSync(new URL(process.argv.includes('--hull')?'./pool-hull.json':process.argv.includes('--marsh')?'./pool-marsh.json':'./pool-results.json',import.meta.url),JSON.stringify(results,null,2)+'\n');
