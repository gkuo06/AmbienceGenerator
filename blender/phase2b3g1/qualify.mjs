/** West counter extension to the 3F private-desktop hardware runner. */
import fs from 'node:fs';
import {gzipSync} from 'node:zlib';
import path from 'node:path';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
export const views={
  Approach:[[-3.31,1.66,2.66],[-4.91,1.23,-.44]],
  Counter:[[-2.98,1.66,.85],[-4.99,1.12,-.31]],
  Pastry:[[-4.23,1.53,-.54],[-5.01,1.357,-.62]],
  Glass:[[-4.13,1.66,.43],[-4.94,1.375,-.73]],
  Joinery:[[-3.72,1.02,.38],[-4.66,.76,-.03]],
  Contact:[[-4.484,1.545,-.94],[-5.02,1.414,-.937]],
  Wide:[[-.13,1.66,2.54],[-3.12,1.57,-1.57]]
};
export const options={W:'west',K:'joinery',P:'no-food',G:'no-glass',S:'unlit',T:'compact',V:'webp',J:'west',Y:'west'};
export function configure({config,variants,presets,metadata,dist}){
  for(const [v,id] of Object.entries(options)){
    const base=v==='J'?'H':v==='Y'?'C':'B';
    variants[v]='progressive';presets[v]=presets[base];config[v]=config[base]+'&counter='+id;
  }
  const edition=path.join(dist,'assets/west/v1/edition.json');
  if(fs.existsSync(edition))metadata.assetVersion+=' + west '+createHash('sha256').update(fs.readFileSync(edition)).digest('hex');
}
export function check(v,info){
  assert.equal(info.runtime.finishes.salon!==undefined,true);
  if(options[v]){
    assert.equal(info.hearth.west?.mode,options[v]);
    assert.equal(info.runtime.finishes.fond!==undefined,v!=='T');
  } else assert(!info.resources.some(r=>r.name.includes('/assets/west/')));
}
export async function pose(page,id,sit){
  await sit(page);
  await page.evaluate(([eye,target])=>window.__world.fixed(eye,target),id==='F'?
    await page.evaluate(()=>{const f=window.__world.seats.find(s=>s.id==='F');return [f.camera,f.target]}):views[id]);
}
export async function runSuite({enter,measure,flags,metadata,run,rounds,writes,hash,out}){
  if(flags.has('--capture')){
    for(const v of run){
      const {context,page,info}=await enter(v,'reduce');
      const record={...metadata,info,views:{},...await page.evaluate(()=>({colliders:window.__world.colliders,cameras:window.__cafe.cameras()}))};
      const poses=await page.evaluate(()=>Object.fromEntries(window.__world.seats.filter(s=>['D','F'].includes(s.id)).map(s=>[s.id,[s.camera,s.target]])));
      for(const [id,args] of Object.entries({A:null,...poses,...views})){
        if(flags.has('--selected')&&!['Counter','Pastry','F'].includes(id))continue;
        const {png,camera}=await page.evaluate(a=>a?window.__world.inspect(...a):
          {png:window.__cafe.capture(),camera:window.__cafe.currentCamera()},args);
        const img=Buffer.from(png.split(',')[1],'base64');
        assert.deepEqual([img.readUInt32BE(16),img.readUInt32BE(20)],[metadata.size.width,metadata.size.height],
          'Capture capped by graphics preset. Select a native-resolution setting for this viewport.');
        writes(v+'-'+id+'.png',img);record.views[id]={camera,sha256:hash(img)};
      }
      record.marks=await page.evaluate(()=>performance.getEntriesByType('mark').map(m=>[m.name,m.startTime]));
      if(v==='W'&&flags.has('--physical'))writes('surfaces.json.gz',gzipSync(JSON.stringify(await page.evaluate(supports))));
      writes(v+'-capture.json',record);await context.close();
    }
    return;
  }
  const modes=[...flags].find(f=>f.startsWith('--poses='))?.slice(8).split(',')??['D','Walk','Pastry','Wide','F'];
  for(let i=1;i<=Number(rounds);i++)for(const mode of (i%2?modes:[...modes].reverse()))
    for(const v of ((i+modes.indexOf(mode))%2?[...run]:[...run].reverse())){
      if(flags.has('--resume')&&fs.existsSync(path.join(out,v+'-'+mode+'-'+i+'.json')))continue;
      await measure(v,i,mode);
    }
}

// Capture indexed world triangles before projecting onto the horizontal support plane.
function supports(){
  const scene=window.__world.scene, shapes=[];
  const gather=(mesh,matrix,id)=>{
    const g=mesh.geometry,p=g.attributes.position;
    const points=[];
    for(let i=0;i<p.count;i++){
      const v=mesh.position.clone().fromBufferAttribute(p,i).applyMatrix4(matrix);
      points.push([v.x,-v.z,v.y].map(a=>+a.toFixed(7)));
    }
    const indices=g.index?Array.from(g.index.array):Array.from({length:p.count},(_,i)=>i);
    shapes.push({points,indices,spans:g.userData.spans??[{name:id,start:0,count:indices.length}]});
  };
  const west=scene.getObjectByName('West counter');
  for(const m of west.children)if(m.geometry.userData.spans)gather(m,m.matrixWorld,m.name);
  scene.traverseVisible(m=>{
    if(!m.isInstancedMesh)return;
    const matrix=m.matrixWorld.clone();
    for(let i=0;i<m.count;i++){
      m.getMatrixAt(i,matrix);matrix.premultiply(m.matrixWorld);
      const [x,y,z]=matrix.elements.slice(12,15);
      if(!x && !z && Math.abs(y+.12)<.001)gather(m,matrix,'floor');
      if(Math.abs(x+4.08)<.001 && Math.abs(y-.77)<.001)gather(m,matrix,'stool'+z.toFixed(2));
      if(Math.abs(x+5.02)<.001 && Math.abs(y-1.157)<.001)gather(m,matrix,'cup saucer');
    }
  });
  return {shapes};
}

// Startup diagnostics only. Track actual GL allocation lifetimes, including the
// brief overlap between initTexture and release, without a readback or finish.
export function observeTextures(){
  const proto=WebGL2RenderingContext.prototype;
  const ids=new WeakMap(),bound=new Map();
  let id=0,unit=33984;
  const rows=window.westAllocations=[];
  const wrap=(name,hook)=>{
    const original=proto[name];
    proto[name]=function(...args){hook(...args);return original.apply(this,args)};
  };
  wrap('activeTexture',u=>unit=u);
  wrap('bindTexture',(target,texture)=>{
    if(target!==3553)return;
    if(texture&&!ids.has(texture))ids.set(texture,++id);
    bound.set(unit,texture);
  });
  wrap('texStorage2D',(t,levels,format,width,height)=>{
    if(t===3553)rows.push({id:ids.get(bound.get(unit)),time:performance.now(),format,levels,width,height,
      mark:performance.getEntriesByType('mark').at(-1)?.name});
  });
  wrap('deleteTexture',texture=>{
    if(texture&&ids.has(texture))rows.push({released:ids.get(texture),time:performance.now()});
  });
}

// Only the separate trace repeats sample callback cadence. Compare consecutive
// submitted frames with the browser ticks between them and retain the raw series.
export async function cadence(page){
  await page.evaluate(()=>{
    const buf=new Float64Array(3*65536);
    let n=0;
    const sampler=stamp=>{
      if(n>=buf.length)return;
      buf[n++]=stamp;buf[n++]=performance.now();buf[n++]=window.__cafe.stats().draws;
      requestAnimationFrame(sampler);
    };
    window.westTiming=()=>Array.from(buf.subarray(0,n));
    requestAnimationFrame(sampler);
  });
  return async()=>gzipSync(JSON.stringify(await page.evaluate(()=>window.westTiming())));
}
