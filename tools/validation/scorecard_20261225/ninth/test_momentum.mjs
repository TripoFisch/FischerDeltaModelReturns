import { strict as assert } from 'node:assert';
import { test } from 'node:test';
import {curve, level, volume} from '../eighth/storage.mjs';
import { acceleration, coriolis, solve } from './momentum.mjs';

test('partial inundation and repeated bank heights invert exactly', () => {
  const c=curve([2, -1, 0, 0]);
  assert.equal(volume(c,1),1);
  for (const stage of [2.3,0.5,-0.5,0,-1,2,-0.75,1.5]) {
    assert.ok(Math.abs(level(c,volume(c,stage))-stage)<1e-12);
  }
  assert.equal(volume(c,-8),0);
});
function fixture() {
  const zeros=Array(5).fill(0);
  return {depth:[2,1,0],nx:3,ny:1,dx:300,dy:300,dtout:120,dt:3,
          sea:zeros,tx:zeros,ty:zeros,discharge:zeros,river:1,
          probes:[1,2],open:[0],north:[],battery:zeros,active:[true,true,true],
          terrain:[[-2,-2],[-2,0],[-1,1]],ridges:[[-2,0],[0,1]],drag:0.0025};
}
test('a partially wetted lake at rest does not drift', () => {
  const r=solve({...fixture(),sea:Array(5).fill(0.5),vector:true});
  assert.deepEqual(r.result,Array(5).fill([0.5,0.5]));
  assert.equal(r.closure,0);
});
test('a dry barrier blocks exchange even when both pools contain water', () => {
  const c=fixture();
  c.ridges[1]=[2,2];
  const r=solve({...c,sea:[0,0.2,0.4,0.4,0.3]});
  assert.ok(r.result.at(-1)[0]>0);
  assert.ok(r.result.every(pair=>pair[1]===0));
  assert.ok(r.closure<1e-10);
});
test('an overtopped inlet fills storage and balances the external flux', () => {
  const r=solve({...fixture(),sea:[0,0.5,1,1,0.1]});
  assert.ok(r.result.at(-1)[1]>0);
  assert.ok(r.peakFlood>0);
  assert.ok(Math.abs(r.storage-r.exchange[0])<1e-6);
  assert.equal(r.lost,0);
  assert.ok(r.peakCourant<1);
});
test('Coriolis turns eastward flow south and does no work',()=>{
  const ax=acceleration(false,3,true,0),ay=acceleration(true,2,true,0);
  assert.equal(ay,-2*coriolis);
  assert.ok(ay<0 && Math.abs(2*ax+3*ay)<1e-12);
  assert.equal(acceleration(true,2,false,.08),.08);
});
test('upwind advection preserves a resting lake and balances a flood',()=>{
  const f={...fixture(),transport:true,rotation:true,velocity:true,vector:true};
  assert.deepEqual(solve({...f,sea:Array(5).fill(.5)}).result,Array(5).fill([.5,.5]));
  const r=solve({...f,sea:[0,.5,1,1,.1]});
  assert.ok(r.result.at(-1)[1]>0 && r.lost===0 && r.closure<1e-10);
  assert.ok(r.maxTravel<1 && !r.limited);
});
