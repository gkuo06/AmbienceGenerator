import sharp from 'sharp';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
const dir='artifacts/phase2b3a/';
const summary={};
for(const view of ['A','D']){
  const width=1440,height=900;
  const original='artifacts/phase2b2/cycles-'+view+'-1440x900.png';
  const revised=dir+'cycles-'+view+(view==='A'?'-1920x1080.png':'-1440x900.png');
  const meta=await sharp(revised).metadata();
  if(meta.width!==(view==='A'?1920:1440)||meta.height!==(view==='A'?1080:900))throw Error('Wrong size');
  const images=[];
  summary[view]={};
  for(const [idx,file] of [original,revised].entries()){
    const input=await sharp(file).resize(width,height,{fit:'cover',position:'centre'}).removeAlpha().toColourspace('srgb').png().toBuffer();
    const {data,info}=await sharp(input).raw().toBuffer({resolveWithObject:true});
    const samples=[];
    for(let i=0;i<data.length;i+=info.channels)samples.push(.2126*data[i]+.7152*data[i+1]+.0722*data[i+2]);
    samples.sort((a,b)=>a-b);
    summary[view][idx?'revised':'original']={file,sha256:createHash('sha256').update(fs.readFileSync(file)).digest('hex'),p05_p50_p95:[.05,.5,.95].map(p=>Number(samples[Math.floor(p*samples.length)].toFixed(1)))};
    images.push({input,left:32+idx*1464,top:108});
  }
  const label=Buffer.from('<svg width="2968" height="108" xmlns="http://www.w3.org/2000/svg"><g font-family="Georgia" font-size="43" fill="#f5e5c7"><text x="32" y="68">Camera '+view+'    /    2B.2    Original</text><text x="1496" y="68">Camera '+view+'    /    2B.3A    Winter evening</text></g></svg>');
  await sharp({create:{width:2968,height:1040,channels:3,background:'#142721'}}).composite([...images,{input:label,top:0,left:0}]).png().toFile(dir+'comparison-'+view+'.png');
  await sharp(revised).resize(1100).png().toFile('.local/check-'+view+'.png');
}
fs.writeFileSync(dir+'comparison.json',JSON.stringify(summary,null,2));
