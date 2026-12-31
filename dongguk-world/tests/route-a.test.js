import {test} from 'node:test'
import assert from 'node:assert/strict'
import {stops} from '../src/walk.js'
import {walkFrom} from './route-pairs.js'

test('첫째 묶음의 장소에서 모든 장소까지 실제 이동 함수로 걸을 수 있다',()=>{
  assert.equal(walkFrom(0,10),stops.slice(0,10).length*(stops.length-1))
})
