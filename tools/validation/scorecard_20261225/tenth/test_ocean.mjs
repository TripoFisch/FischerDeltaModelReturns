import test from 'node:test';
import assert from 'node:assert/strict';
import {linear,invariant} from './radiation.mjs';

test('normal characteristic admits incoming and outgoing perturbations',()=>{
  for (const flux of [linear,invariant]) {
    const c=Math.sqrt(9.81*10);
    for(const delta of [1e-6,0,-1e-6]){
      const expected=delta*c;
      const q=flux(delta,0,10,1,1);
      assert.ok(Math.abs(q-expected)<1e-11);
      assert.equal(q,-flux(0,delta,10,1,-1)||0);
      assert.equal(q*.25,flux(delta,0,10,.25,1));
    }
    assert.equal(flux(3,3,12,1,1),0);
  }
});
test('a linear outgoing wave has no reflected characteristic',()=>{
  const h=9, c=Math.sqrt(9.81*h);
  for(const eta of [.3,-.3]){
    const q = linear(eta,0,h,1);
    assert.ok(Math.abs(q/h-c*eta/h)<1e-12);
  }
});
