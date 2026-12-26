import { test } from "node:test";
import assert from "node:assert/strict";
import {coastal, stress, dispersion} from "./radiation.mjs";

test("Sxx approaches 3E/2 in shallow water and E/2 offshore",()=>{
  const [n,c]=dispersion(1,1000);
  assert.ok(Math.abs(c-Math.sqrt(9.81))<0.0001);
  assert.ok(Math.abs(stress(16/9.81,n,1,0)[0]-1.5)<1e-5);
  assert.deepEqual(stress(16/9.81,dispersion(200,2)[0],1,0),[0.5,0,0]);
  const a=stress(4,0.8,0.6,0.8),b=stress(4,0.8,-0.6,0.8);
  assert.equal(a[2],-b[2]); assert.ok(a[1]>a[0]);
});

function coast(depth,height,wind=[0,0],barrier=-5) {
  const f=coastal({nx:4,ny:1,dx:300,dy:300,depth,open:[3],probes:[0,1,2,3],
    active:[1,1,1,1],waves:{local:true,offshore:true,gamma:0.6,wind:[wind],
    height:[height],period:[9],bearing:[Math.PI/2],gaps:0}});
  const force=f.update(0,[0,0,0,0],[0,1,2],[1,2,3],[0,0,0],
    [-5,barrier,-5].map(z=>({n:1,z:[z]})));
  return {force,hs:f.checks.probes.flat()};
}

test("calm and uniform waves have zero stress divergence",()=>{
  for(const wave of [0,1]) {
    const {force,hs}=coast([6,6,6,6],wave);
    assert.ok(force.every(x=>Math.abs(x)<1e-12));
    assert.ok(hs.every(x=>Math.abs(x-wave)<1e-12));
  }
});

test("a ridge or dry shoal blocks incident waves",()=>{
  assert.deepEqual(coast([5,5,5,5],2,[0,0],1).hs,[0,0,2,2]);
  assert.deepEqual(coast([5,5,-1,5],2).hs,[0,0,0,2]);
});

test("breaking delivers shoreward force without recreating wave energy",()=>{
  const {force,hs}=coast([6,1,2,6],3);
  assert.ok(force[1]<0);
  assert.equal(hs[1],0.6);
  assert.equal(hs[2],1.2);
  assert.ok(hs[0]<hs[1]);
});

test("uniform depth gives linear Hs² growth with fetch in either direction",()=>{
  const a=coast([8,8,8,8],0,[-10,0]).hs;
  const b=coast([8,8,8,8],0,[10,0]).hs;
  assert.deepEqual(a,b.reverse());
  assert.ok(a[3]>0 && Math.abs(a[0]**2-4*a[3]**2)<1e-10);
});
