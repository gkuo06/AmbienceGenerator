// Quantitative image overlays; never modify source render evidence.
import fs from 'node:fs';
import sharp from 'sharp';
const dir='artifacts/phase2b2';
const alignment=JSON.parse(fs.readFileSync(dir+'/alignment.json','utf8'));
const browser=JSON.parse(fs.readFileSync(dir+'/browser-profiles.json','utf8'));
for(const profile of alignment.profiles){
  const {width,height}=profile,key=`${width}x${height}`;
  const actual=browser.profiles.find(p=>p.width===width&&p.height===height);
  for(const point of profile.landmarks){
    const current=actual.scene.landmarks.find(p=>p.name===point.name);
    if(Math.hypot(...current.pixel.map((v,i)=>v-point.threePixel[i]))>.001)throw new Error('Browser landmark moved: '+point.name);
  }
  const read=file=>sharp(dir+'/'+file).removeAlpha().raw().toBuffer({resolveWithObject:true});
  const [three,cycles]=await Promise.all([read(`three-D-${key}.png`),read(`cycles-D-${key}.png`)]);
  if([three,cycles].some(x=>x.info.width!==width||x.info.height!==height||x.info.channels!==3))throw new Error('Frame size mismatch');
  const mixed=Buffer.alloc(three.data.length);
  for(let i=0;i<mixed.length;i++)mixed[i]=Math.round((three.data[i]+cycles.data[i])/2);
  const labels=profile.landmarks.map((p,i)=>{
    const [x,y]=p.threePixel,[bx,by]=p.blenderPixel;
    return `<circle cx="${x}" cy="${y}" r="8" fill="none" stroke="#00ffff" stroke-width="2"/>`+
      `<path d="M${bx-5} ${by}h10 M${bx} ${by-5}v10" stroke="#ff50e7" stroke-width="2"/>`+
      `<text x="${x+12}" y="${y-10}" fill="white" stroke="black" stroke-width="3" paint-order="stroke" font-size="16">${i+1}: ${p.errorPixels.toFixed(5)} px</text>`;
  }).join('');
  const title=`50% authored Three.js + 50% Cycles | cyan: Three.js | magenta: Blender | ${key}`;
  const svg=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}"><rect width="${width}" height="36" fill="#111" fill-opacity=".85"/><text x="16" y="24" fill="white" font-family="sans-serif" font-size="16">${title}</text>${labels}</svg>`);
  await sharp(mixed,{raw:{width,height,channels:3}}).composite([{input:svg}]).png().toFile(`${dir}/overlay-D-${key}.png`);
}
const title=Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="2880" height="48"><rect width="2880" height="48" fill="#142b25"/><g fill="white" font-size="24" font-family="sans-serif"><text x="24" y="33">Original procedural fireplace | Camera D</text><text x="1464" y="33">Authored fireplace | Camera D unchanged</text></g></svg>');
await sharp({create:{width:2880,height:948,channels:3,background:'#142b25'}}).composite([
  {input:title,left:0,top:0},{input:dir+'/original-D-1440x900.png',left:0,top:48},{input:dir+'/three-D-1440x900.png',left:1440,top:48},
]).png().toFile(dir+'/comparison-D-1440x900.png');
console.log('Saved three alignment overlays and matched browser comparison.');
