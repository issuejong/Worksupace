// Optional Playwright smoke test. Chrome is a synthetic mobile viewport.
// Provide a Vite server or the production URL as the first argument.
const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const path=require('node:path')

async function check(){
  const origin=process.argv[2]||'http://127.0.0.1:5173/'
  const out=process.argv[3]
  if(out)fs.mkdirSync(out,{recursive:true})
  const browser=await chromium.launch({channel:'chrome',headless:true})
  try{
    const page=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:3})
    // Keep synthetic walks out of production visitor and referral counts.
    await page.route('**/_vercel/insights/**',route=>route.request().method()==='POST'
      ?route.fulfill({status:204}):route.continue())
    const cdp=await page.context().newCDPSession(page)
    const browserCDP=await browser.newBrowserCDPSession()
    const gpu=(await browserCDP.send('SystemInfo.getInfo')).gpu.auxAttributes.glRenderer
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,240))})
    page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())})
    await cdp.send('Network.enable')
    await cdp.send('Network.setCacheDisabled',{cacheDisabled:true})
    await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:50,downloadThroughput:2500000,uploadThroughput:1250000})
    const start=Date.now()
    let bytes=0
    cdp.on('Network.loadingFinished',e=>{bytes+=e.encodedDataLength})
    await page.goto(origin,{waitUntil:'domcontentloaded'})
    await page.waitForSelector('#hud',{timeout:22000})
    const report={chrome:browser.version(),gpu,elapsedMs:Date.now()-start,transferBytes:bytes,downloadMbps:20,latencyMs:50,viewport:[390,844],dpr:3}
    console.log(JSON.stringify(report))
    const shot=async label=>{
      if(!out)return
      await page.waitForTimeout(380)
      await page.screenshot({path:path.join(out,label+'.jpg'),type:'jpeg',quality:94,scale:'css'})
    }
    const tap=s=>page.tap(s)
    const location=()=>page.textContent('#location')
    const point=async(x,z)=>{
      await page.locator('#sheet[open]').evaluate(el=>Promise.all(el.getAnimations().map(a=>a.finished)))
      const r=await page.locator('#atlas').boundingBox()
      const scale=Math.min(r.width/960,r.height/736)*2.1
      await page.touchscreen.tap(r.x+r.width*.5+(-95-x)*scale,r.y+r.height*.5+(3-z)*scale)
      await page.locator('#sheet').waitFor({state:'hidden',timeout:3500})
    }
    assert.equal(await location(),'팔정도')
    await shot('plaza')
    for(const [x,z,name,id] of [[-174,-107,'정보문화관 P동','info-p'],[-201,-95,'정보문화관 Q동','info-q'],[-202,-142,'학생회관','student-center']]){
      await tap('#openMap');await point(x,z)
      assert.equal(await location(),name)
      assert.equal(new URL(page.url()).hash,'#'+id)
      await shot(id)
    }
    await tap('#openMap');await point(-64,49)
    assert.equal(await location(),'중앙도서관');await shot('library')
    await tap('#openMap');await point(-134,52)
    assert.equal(await location(),'신공학관');await shot('engineering')
    await tap('#openMap');await tap('#directions');await point(-20,140)
    assert.equal(await page.textContent('#route span'),'상록원')
    await tap('#headingTo')
    const meters=async()=>Number((await page.textContent('#route small')).match(/[0-9]+/)[0])
    const before=await meters()
    await shot('guide')
    const touch=(type,touchPoints)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints})
    // Right swipe turns the camera right. The bearing to the target moves left.
    const bearing=()=>page.locator('#headingTo svg').evaluate(e=>parseFloat(e.style.transform.slice(7)))
    await touch('touchStart',[{x:161,y:386,id:10}])
    await touch('touchMove',[{x:243,y:386,id:10}])
    await touch('touchEnd',[])
    await page.waitForFunction(()=>parseFloat(document.querySelector('#headingTo svg').style.transform.slice(7))<-.4)
    assert.ok(Math.abs(await bearing()+82*.007)<.05,'touch drag turns right')
    await tap('#headingTo')
    // A mouse turns the same way at its own speed. tests/look.test.js covers up and down.
    await page.mouse.move(161,386)
    await page.mouse.down()
    await page.mouse.move(243,386)
    await page.mouse.up()
    await page.waitForFunction(()=>parseFloat(document.querySelector('#headingTo svg').style.transform.slice(7))<-.3)
    assert.ok(Math.abs(await bearing()+82*.0046)<.04,'mouse drag turns right')
    await tap('#headingTo')
    const r=await page.locator('#stick').boundingBox()
    await touch('touchStart',[{x:r.x+r.width/2,y:r.y+18,id:11}])
    await page.waitForTimeout(1600)
    await touch('touchEnd',[])
    assert.ok(await meters()<before,'dragging up advances along the route')
    await tap('#endRoute')
    assert.equal(await page.isVisible('#route'),false)
    await tap('#openMap');await tap('#jump');await point(-51,150)
    assert.equal(await location(),'상록원');await shot('sangnokwon')
    await touch('touchStart',[{x:147,y:406,id:21},{x:243,y:409,id:22}])
    await touch('touchMove',[{x:73,y:404,id:21},{x:315,y:407,id:22}])
    await touch('touchEnd',[])
    await shot('pinch')
    await tap('#camera')
    assert.equal(await page.getAttribute('#camera','aria-pressed'),'true')
    await shot('door')
    await page.setViewportSize({width:320,height:568})
    await tap('#openMap');await point(-8,98)
    assert.equal(await location(),'과학관')
    await page.setViewportSize({width:844,height:390})
    await tap('#openMap');await tap('#stops button:nth-child(10)')
    assert.equal(await location(),'도서관 계단')
    await tap('#reset')
    assert.equal(await location(),'팔정도')
    assert.deepEqual(errors,[])
    if(out)fs.writeFileSync(path.join(out,'mobile.json'),JSON.stringify(report,null,2)+'\n')
    console.log('Mobile interaction checks passed')
  }finally{await browser.close()}
}
check().catch(e=>{console.error(e);process.exitCode=1})
