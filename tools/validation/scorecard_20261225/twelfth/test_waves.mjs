import {test} from 'node:test';
import assert from 'node:assert/strict';
import {coastal} from '../eleventh/radiation.mjs';
import {beams} from './radiation.mjs';

function setup(spread) {
  const cfg={nx:4,ny:1,dx:300,dy:300,depth:[6,1,2,6],open:[3],probes:[0,1,2,3],
    active:[1,1,1,1],waves:{local:true,offshore:true,gamma:.6,wind:[[0,0]],
    height:[3],period:[9],bearing:[Math.PI/2],spread:[spread],fallback:0,gaps:0}};
  const args=[0,[0,0,0,0],[0,1,2],[1,2,3],[0,0,0],[-5,-5,-5].map(z=>({n:1,z:[z]}))];
  return {cfg,args};
}

test("zero angular spread recovers the single direction model",()=>{
  const {cfg,args}=setup(0);
  const a=coastal(cfg), b=beams(cfg);
  assert.deepEqual(a.update(...args),b.update(...args));
  assert.deepEqual(a.checks.probes,b.checks.probes);
});
test("equal weights preserve incident height and limit breaking in each direction",()=>{
  const {cfg,args}=setup(Math.PI/4);
  const field=beams(cfg);
  const v=field.update(...args);
  assert.ok(v.every(Number.isFinite));
  assert.equal(field.checks.probes[3][0],3);
  assert.ok(field.checks.maximumRatio<=0.600000001);
  assert.ok(field.checks.probes[0][0]<field.checks.probes[1][0]);
});
