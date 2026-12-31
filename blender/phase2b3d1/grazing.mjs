/** Matched stills along the aisle. Crops retain raw browser pixels. No extra game cameras. */
import assert from 'node:assert/strict';
import sharp from 'sharp';
import fs from 'node:fs';

export async function inspect({run,enter,walk,writes,size}){
  const lamp=JSON.parse(fs.readFileSync('public/assets/hearth/phase2b3d/v2/inventory.json','utf8')).shelfLamp;
  const [x,minusZ]=lamp.light;
  const target=[x,lamp.shelfTop+lamp.height*.5,-minusZ];
  const width=400,height=300;
  const records={};
  let reference;
  for(const variant of run){
    const {context,page}=await enter(variant,'reduce');
    await walk(page);
    const frames=[],images=[];
    for(let i=0;i<16;i++){
      // Approach the east end and look back across the shelf, ending at a grazing angle.
      const z=-2.30-i*.15;
      const route=i===0?[[0,0,z],[2.95,0,z],[4.17,0,z]]:[[4.17,0,z]];
      const r=await page.evaluate(({route,target})=>{
        const w=window.__world,points=w.walkRoute(route),[x,y,z]=w.snapshot().position;
        const [tx,ty,tz]=target;
        const yaw=Math.atan2(x-tx,z-tz);
        w.face(yaw,Math.atan2(ty-y-1.66,Math.hypot(x-tx,z-tz)));
        return {points,yaw};
      },{route,target});
      assert(r.points.every(p=>p.reached),JSON.stringify(r));
      await page.waitForFunction(({target})=>{
        const {position:p,target:q}=window.__cafe.currentCamera();
        const vec=p.map((x,j)=>target[j]-x);
        return q.every((x,j)=>Math.abs(x-p[j]-vec[j]/Math.hypot(...vec))<1e-5);
      },{target},{timeout:5000});
      const {camera,png}=await page.evaluate(()=>({camera:window.__cafe.currentCamera(),png:window.__cafe.capture()}));
      const crop=await sharp(Buffer.from(png.split(',')[1],'base64')).extract({
        width,height,left:(size.width-width)/2,top:(size.height-height)/2}).removeAlpha().png().toBuffer();
      frames.push({angle:r.yaw*180/Math.PI,camera});
      images.push({input:crop,top:height*Math.floor(i/4),left:width*(i%4)});
    }
    const poses=frames.map(({camera:c})=>[c.worldMatrix,c.projectionMatrix]);
    reference??=poses;
    assert.deepEqual(poses,reference);
    const image=await sharp({create:{width:4*width,height:4*height,channels:3,background:'white'}}).composite(images).png().toBuffer();
    writes(variant+'-grazing.png',image);
    records[variant]=frames;
    await context.close();
  }
  writes('poses.json',{target,size,crop:[width,height],records});
}
