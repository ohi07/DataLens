import test from 'node:test'
import assert from 'node:assert/strict'
import {parse,profile,fit,cluster} from './stats.js'

test('CSV quoting and delimiter',()=>{
  assert.deepEqual(parse('id;city\n01;"a;b"').data,[['01','a;b']])
})
test('reject ambiguous or ragged data',()=>{
  for(const s of ['a,a\n1,2','a,b\n1','x\n','a,b\n1,"2']) assert.throws(()=>parse(s))
})
test('quartiles ignore missing values',()=>{
  const s=profile(['1','1','2','2','99',''].map(v=>[v]),0)
  assert.equal(s.flags,1)
  assert.equal(s.median,2)
  assert.equal(s.missing,1)
})
test('regression slope and sign',()=>{
  assert.deepEqual(fit([[1,4],[2,2],[3,0]]),{slope:-2,intercept:6,r:-1})
})
test('constant columns and sparse input',()=>{
  assert.equal(fit([[1,2],[1,4],[1,3]]),null)
  assert.equal(fit([[1,2]]),null)
  assert.equal(cluster([[1,2],[2,3]],3),null)
})
test('scaled k-means',()=>{
  assert.deepEqual(cluster([[1,100],[2,101],[9,800],[10,810]],2),[0,0,1,1])
})

import {histogram} from './stats.js'
test('histogram includes the maximum once and handles constants',()=>{
  assert.deepEqual(histogram([0,1,2,3]).map(b=>b[1]),[2,2])
  assert.deepEqual(histogram([2,2]),[['2',2]])
})
