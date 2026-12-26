import assert from 'node:assert/strict';
import test from 'node:test';
import {moments,breakingDepth} from './surf18.mjs';

test('dry, wet and re-flooding cells retain the same depth moments',()=>{
  const beds=[0,-1,0.5,-2,3,5];
  const c=moments(beds);
  for(const z of [-4, -2, 0, 1, 6, 0.1, -2, 2, 0.5]) {
    const h=beds.map(x=>Math.max(z-x,0));
    const wet=h.filter(x=>x>0);
    const energy=h.reduce((a,b)=>a+b*b,0)/h.length;
    assert.ok(Math.abs(breakingDepth(c,z)**2-energy)<1e-10);
    const hydraulic=wet.reduce((a,b)=>a+b,0)/(wet.length||1);
    assert.ok(Math.abs(breakingDepth(c,z,true)-hydraulic)<1e-10);
  }
});
test('uniform bed gives the original depth',()=>{
  const c=moments([1,1,1]);
  for(const z of [-1,0,1,2,3]) assert.equal(breakingDepth(c,z),Math.max(0,z-1));
});
import {coastal} from '../eleventh/radiation.mjs';
test('separate wind and swell conserve variance up to the common breaking cap',()=>{
  function heights(height,wind,splitSeas=true) {
    const f=coastal({nx:3,ny:1,dx:250,dy:250,depth:[3,3,3],open:[2],probes:[0,1,2],
      active:[1,1,1],splitSeas,waves:{local:true,offshore:true,gamma:0.6,wind:[[wind,0]],
      height:[height],period:[9],bearing:[Math.PI/2],gaps:0}});
    f.update(0,[0,0,0],[0,1],[1,2],[0,0],[{n:1,z:[-2]},{n:1,z:[-2]}]);
    return f.checks.probes.flat();
  }
  const wind=heights(0,-12);
  const both=heights(1,-12);
  for(let k=0;k<3;k++) {
    assert.ok(Math.abs(both[k]**2-1-wind[k]**2)<1e-10);
    assert.ok(Math.abs(heights(1,-12,false)[k]-1)<1e-10);
    assert.ok(Math.abs(heights(2,-12)[k]-1.8)<1e-10);
  }
});
