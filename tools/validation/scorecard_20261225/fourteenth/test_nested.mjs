import {test} from 'node:test';
import assert from 'node:assert/strict';
import {coastal} from '../eleventh/radiation.mjs';

function run(bearing) {
  const cfg={nx:3, ny:1, dx:50,dy:50,depth:[4,4,4],active:[true,true,true],
     open:[],probes:[0,1,2], waves:{gamma:.6,offshore:true,local:false,
       period:[8],height:[1],wind:[[0,0]],bearing:[bearing]}};
  const positions=[];
  let seen;
  const f=coastal(cfg,(i,offshore,flux)=>{assert.ok(offshore); seen=Array.from(flux);},
     (i,k,offshore)=>{assert.equal(i,0);assert.ok(offshore);positions.push(k);return 1;});
  f.update(0,[0,0,0],[0,1],[1,2],[false,false],[{z:[-4],n:1},{z:[-4],n:1}]);
  return {positions,seen};
}
test('energy enters from the upwind edge and travels across a flat apron',()=>{
  for(const [bearing,source] of [[Math.PI/2,2],[-Math.PI/2,0]]){
    const {positions,seen}=run(bearing);
    assert.deepEqual(positions,[source]);
    for(const v of seen)assert.ok(Math.abs(v-1)<1e-9);
  }
});
