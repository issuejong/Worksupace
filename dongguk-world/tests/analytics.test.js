import {test} from 'node:test'
import assert from 'node:assert/strict'
import {startAnalytics} from '../src/analytics.js'

test('로컬과 미리보기 도메인에서는 방문 통계를 시작하지 않는다',()=>{
  // With no document available, an SDK injection would throw.
  globalThis.window={}
  try{
    for(const origin of ['http://localhost:5173','https://dongguk-world-preview.vercel.app']){
      startAnalytics(origin)
      assert.equal(window.va,undefined)
    }
  }finally{delete globalThis.window}
})

test('운영 사이트에서 첫 방문만 집계하고 링크 검색값과 지도 위치를 제외한다',()=>{
  const scripts=[]
  globalThis.window={}
  globalThis.document={
    head:{querySelector:()=>null,appendChild:element=>scripts.push(element)},
    createElement:()=>({dataset:{}})
  }
  try{
    const origin='https://dongguk-world.vercel.app'
    startAnalytics(origin)
    assert.equal(scripts.length,1)
    assert.equal(scripts[0].src,'/_vercel/insights/script.js')
    const sanitize=window.vaq.find(([name])=>name==='beforeSend')[1]
    const url=origin+'/?private=example#library'
    assert.equal(sanitize({type:'event',url}),null)
    assert.deepEqual(sanitize({type:'pageview',url}),{type:'pageview',url:origin+'/'})
    assert.equal(sanitize({type:'pageview',url:origin+'/#engineering'}),null)
  }finally{
    delete globalThis.document
    delete globalThis.window
  }
})
