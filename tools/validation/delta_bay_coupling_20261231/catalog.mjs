// Validate the actual UI chooser, administration comparison and public Sturgeon-only guard.
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import path from "node:path";
import {pathToFileURL} from "node:url";
const [code, cycle] = process.argv.slice(2);
const {chooseVersion,versionFolder,ownLayers,kindVersion,mapFolder,forecastKind,requireSolver,solverOnly} =
    await import(pathToFileURL(code));
const region="sf-bay-delta";
const read=p=>JSON.parse(readFileSync(path.join(p,"index.json")));
const root=read(cycle);
const ours=read(path.join(cycle,"versions/ours"));
assert.deepEqual(root.versions,ours.versions);
const choices=root.versions;
assert.equal(root.version,"dsm2");
assert.equal(ours.version,"ours");
assert(solverOnly(region));
assert.equal(mapFolder(region),"current/versions/ours");
assert.equal(forecastKind(region),"live:ours");
assert.throws(()=>requireSolver(region,root));
requireSolver(region,ours);
for(const [id,key,folder] of [["dsm2","live",cycle],["ours","live:ours",path.join(cycle,"versions/ours")]]) {
    const selected=chooseVersion(choices,id,id==="ours"?"dsm2":"ours");
    assert.equal(selected.missing,null);
    assert.equal(selected.entry.id,id);
    assert.equal(versionFolder(cycle,selected.entry),folder);
    assert.equal(read(folder).version,id);
    assert.equal(kindVersion(choices,key).id,id);
    for(const r of ["bay","coast"]) {
        assert.deepEqual(selected.entry.layers[r],["u","v"]);
        assert(ownLayers(selected.entry).includes(r+": u, v"));
    }
}
assert.equal(chooseVersion(choices,"absent",null).missing,"absent");
assert.equal(chooseVersion(choices,null,"ours").entry.id,"ours");
console.log("Catalogue and public solver safeguards passed");
