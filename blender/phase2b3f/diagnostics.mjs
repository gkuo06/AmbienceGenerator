export async function lifecycle({enter,walk,sit,writes,metadata,assert}) {
  const {context,page,info}=await enter('B','no-preference');
  const perf=await context.newCDPSession(page);
  await perf.send('Performance.enable');
  const snap=async()=>{
    const {metrics}=await perf.send('Performance.getMetrics');
    const cpu=Object.fromEntries(metrics.map(t=>[t.name,t.value]));
    const memory=await perf.send('Runtime.getHeapUsage');
    const dom=await perf.send('Memory.getDOMCounters');
    return {...await page.evaluate(()=>({stats:window.__cafe.stats(),now:performance.now(),hidden:document.hidden,
      phase:window.__world.hearth().detail.seconds,requests:performance.getEntriesByType('resource').length})),
      memory,dom,duty:cpu.TaskDuration,seconds:cpu.Timestamp};
  };
  const samples=[],cycles=[];
  const quiet=async label=>{
    const before=await snap();
    await page.waitForTimeout(10000);
    const after=await snap();
    samples.push({label,before,after,draws:after.stats.draws-before.stats.draws,
      mainDutyPct:100*(after.duty-before.duty)/(after.seconds-before.seconds)});
    console.log(label,before.hidden,after.hidden,samples.at(-1).draws);
  };
  await walk(page);
  await sit(page);
  await page.evaluate(()=>window.__cafe.suspend());
  await quiet('suspended');
  await page.evaluate(()=>window.__cafe.resume());
  await page.waitForFunction(()=>window.__cafe.stats().active);
  // Visibility is measured independently by the native pipe test.
  // Enumerate scene ownership independently of the renderer's first-use counters.
  const catalog=async()=>page.evaluate(()=>{
    const sets={geometry:new Set(),textures:new Set(),materials:new Set()};
    window.__world.scene.traverse(o=>{
      if(o.geometry)sets.geometry.add(o.geometry.uuid);
      if(o.material)for(const m of [o.material].flat()){
        sets.materials.add(m.uuid);
        for(const value of Object.values(m))if(value?.isTexture)sets.textures.add(value.uuid);
      }
    });
    return Object.fromEntries(Object.entries(sets).map(([k,v])=>[k,[...v].sort()]));
  });
  const inventory=await catalog();
  for(let i=0;i<12;i++){
    await page.locator('#stand').click();
    await page.waitForFunction(()=>window.__world.snapshot().mode==='walking');
    const transit=await page.evaluate(()=>window.__world.walkRoute([[-2.68,0,-2.32],[0,0,-2.32],[0,0,1.65]]));
    assert(transit.every(x=>x.reached));
    await page.setViewportSize(i%2?{width:1440,height:900}:{width:1920,height:1080});
    await page.evaluate(async()=>{
      const w=window.__world;
      // Warm every direction at both aspect ratios, including the approach.
      for(const a of [0,1.57,3.14,4.71]){
        const n=window.__cafe.stats().draws;
        w.face(a,-.065);
        while(window.__cafe.stats().draws<n+3)await new Promise(requestAnimationFrame);
      }
    });
    await sit(page);
    const record=await snap();
    record.identical=JSON.stringify(await catalog())===JSON.stringify(inventory);
    // Explicit GC only in this isolated lifecycle test, after the raw sample.
    await perf.send('HeapProfiler.collectGarbage');
    record.retained=await perf.send('Memory.getDOMCounters');
    cycles.push(record);
    console.log(i+1,record.identical,record.stats.textures,record.stats.geometries,record.retained.nodes);
  }
  writes('lifecycle.json',{...metadata,info,samples,cycles,inventory});
  assert(cycles.every(s=>s.identical&&s.requests===cycles[0].requests));
  assert(cycles.slice(2).every(s=>s.stats.textures===cycles[2].stats.textures && s.stats.geometries===cycles[2].stats.geometries));
  assert(samples.every(s=>s.draws===0 && s.before.phase===s.after.phase));
  await perf.detach();
  await context.close();
}

export async function sequence({browser,origin,config,writes,metadata,assert,enter}){
  // Independent visual pass. Screenshot readbacks are excluded from timing runs.
  const context=await browser.newContext({viewport:{width:1440,height:900},deviceScaleFactor:1});
  const page=await context.newPage();
  page.setDefaultTimeout(90000);
  const cdp=await context.newCDPSession(page);
  await cdp.send('Network.enable');
  await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:85,downloadThroughput:1250000,uploadThroughput:250000});
  const frames=[];
  const shot=async name=>{
    const frame=await page.evaluate(()=>({at:performance.now(),posts:performance.getEntriesByType('mark').map(m=>m.name),
      poster:!!document.querySelector('#entrance')?.naturalWidth,disabled:document.querySelector('#explore')?.disabled,
      opacity:getComputedStyle(document.querySelector('canvas')).opacity,quality:window.__world?.runtime().stage}));
    writes(name+'.png',await page.screenshot());
    frames.push({name,...frame});
  };
  await page.goto(origin+'/?test=1'+config.B,{waitUntil:'commit'});
  await page.waitForFunction(()=>document.querySelector('#explore')?.disabled);
  await shot('arrival');
  await page.waitForFunction(()=>document.querySelector('#entrance')?.naturalWidth);
  await shot('poster');
  await page.waitForFunction(()=>performance.getEntriesByName('cafe:shaders').length);
  await shot('lighting');
  await page.waitForFunction(()=>!document.getElementById('explore').disabled);
  await shot('entry');
  await page.waitForFunction(()=>!document.querySelector('#entrance'));
  await shot('compact');
  const capture=async name=>{
    const png=await page.evaluate(()=>window.__cafe.capture());
    writes(name+'.png',Buffer.from(png.split(',')[1],'base64'));
  };
  await capture('first');
  await page.waitForFunction(()=>window.__world.runtime().complete);
  await shot('finished');
  await capture('final');
  writes('sequence.json',{frames,...metadata});
  await context.close();
  const ready=await enter('C','no-preference');
  const results=[];
  for(const [width,height] of [[1366,768],[1536,864],[1920,1080],[2560,1440],[2520,1080],[1024,1280]]){
    await ready.page.setViewportSize({width,height});
    await ready.page.waitForFunction(([w,h])=>Math.abs(window.__cafe.stats().width/window.__cafe.stats().height-w/h)<.005,[width,height]);
    await ready.page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
    results.push({width,height,stats:await ready.page.evaluate(()=>window.__cafe.stats())});
    writes('UI-'+width+'.png',await ready.page.screenshot());
  }
  await ready.context.close();
  const high=await browser.newContext({viewport:{width:1440,height:900},deviceScaleFactor:2});
  const screen=await high.newPage();
  await screen.goto(origin+'/?test=1'+config.C);
  await screen.waitForFunction(()=>window.__world?.runtime().complete);
  for(const preset of ['low','balanced','high','ultra','auto']){
    await screen.locator('#quality').evaluate((e,val)=>{e.value=val;e.dispatchEvent(new Event('change'))},preset);
    await screen.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
    const row=await screen.evaluate(()=>({width:innerWidth,height:innerHeight,dpr:devicePixelRatio,stats:window.__cafe.stats()}));
    assert(row.stats.width*row.stats.height<=3686400);
    results.push(row);
    writes('dpr2-'+preset+'.png',await screen.screenshot());
  }
  await high.close();
  writes('screens.json',results);
}

export async function isolate({enter,walk,sit,duration,writes,metadata,run}) {
    // Diagnostic interventions on one extra browser context only. Repeat a
    // complete control between interventions. Never pool with primary trials.
    const {context,page,info}=await enter(run,'no-preference');
    await walk(page);await sit(page);
    const samples=[];
    for(const condition of (run==='A'?['control','metal','control']:
      ['control','metal','control','fire sheets','control','vapour','control','local response','control',
       'reflection streak','control','shadow lookup','control','filtering','control','dynamic','control',
       'transforms','control','small details','control','key 512','control','key 2048','control'])){
      const sample=await page.evaluate(async({condition,ms})=>{
        const scene=window.__world.scene,undo=[];
        if(condition==='fire sheets'){
          const flame=scene.getObjectByName('Convection');
          flame.visible=false;
          undo.push(()=>flame.visible=true);
        }
        if(condition==='transforms'){
          scene.matrixWorldAutoUpdate=true;
          undo.push(()=>{scene.matrixWorldAutoUpdate=false});
        }
        if(condition==='dynamic'){
          const fire=scene.children.find(o=>o.isPointLight&&o.castShadow);
          fire.visible=false;
          undo.push(()=>{fire.visible=true});
        }
        if(condition==='key 512'||condition==='key 2048'){
          const key=scene.children.find(o=>o.isDirectionalLight&&o.castShadow);
          const shade=key.shadow;
          const resize=n=>{
            shade.mapSize.setScalar(n);shade.map?.dispose();shade.map=null;
            // Trigger the normal static shadow refresh without changing the viewport.
            const selector=document.querySelector('#quality');
            selector.value='high';selector.dispatchEvent(new Event('change'));
            selector.value='balanced';selector.dispatchEvent(new Event('change'));
            shade.mapSize.setScalar(n);
          };
          resize(Number(condition.slice(4)));
          undo.push(()=>resize(1024));
        }
        const seen=new Set(),textures=new Set();
        scene.traverseVisible(node=>{
          if(!node.isMesh)return;
          if((condition==='vapour'&&node.name==='Vapour')||
            (condition==='metal'&&node.material.name==='Burnished')||
            (condition==='small details'&&['Burnished','Crema','Ivory','Laurus'].includes(node.material.name))){
            node.visible=false;
            undo.push(()=>{node.visible=true});
          }
          if(condition==='filtering'){
            for(const value of Object.values(node.material))if(value?.isTexture&&value.name.startsWith('Salon /')&&!textures.has(value)){
              textures.add(value);
              const old=value.anisotropy;
              value.anisotropy=1;value.needsUpdate=true;
              undo.push(()=>{value.anisotropy=old;value.needsUpdate=true});
            }
          }
          if(condition==='shadow lookup'&&node.receiveShadow){
            node.receiveShadow=false;
            undo.push(()=>node.receiveShadow=true);
          }
          for(const m of [node.material].flat()){
            if(seen.has(m)||!m.customProgramCacheKey().includes(' / salon '))continue;
            if(!['local response','reflection streak'].includes(condition))continue;
            seen.add(m);
            const fn=m.onBeforeCompile,key=m.customProgramCacheKey;
            m.onBeforeCompile=function(shader,r){
              fn.call(this,shader,r);
              shader.fragmentShader=condition==='reflection streak'
                ? shader.fragmentShader.replace(/float streak=[^;]+;/,'float streak=0.;')
                : shader.fragmentShader.replace(/vec3 p=vSalon;[\s\S]*?#include <opaque_fragment>/,'#include <opaque_fragment>');
            };
            m.customProgramCacheKey=()=>key.call(m)+condition;
            m.needsUpdate=true;
            undo.push(()=>{m.onBeforeCompile=fn;m.customProgramCacheKey=key;m.needsUpdate=true});
          }
        });
        try{
          const b=await window.__cafe.benchmark({durationMs:ms,warmup:60,uncapped:false});
          return {condition,materials:seen.size,changes:undo.length,gpu:b.gpuMs,frame:b.frameMs,
            triangles:b.triangles,cpu:b.cpuMs,calls:b.drawCalls,fps:b.fps,ms:b.elapsedMs,gaps:b.gaps};
        }finally{undo.forEach(f=>f())}
      },{condition,ms:Number(duration)});
      samples.push(sample);
      console.log(condition,sample.fps,sample.gpu?.median);
    }
    writes('cost.json',{...metadata,info,samples});await context.close();
}
