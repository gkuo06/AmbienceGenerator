/** Encode the measured wide Camera A and reduced initial maps. No retouching. */
import sharp from 'sharp';
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
const base='public/assets/hearth/';
const output=process.argv[3]??(base+'phase2b3f/v1/');
const edition={};
mkdirSync(output,{recursive:true});
const sha=b=>createHash('sha256').update(b).digest('hex');
for(const [name,input,width,quality] of [
  ['entrance',process.argv[2],3072,86],
  ...['oak','normal','finish'].map((id,i)=>[id,base+'phase2b3d1/v1/'+id+'.webp',[768,512,256][i],88]),
  ...['merino','salon'].map(id=>[id,base+'phase2b3e/v1/'+id+'.webp',768,89]),
]){
  const src=readFileSync(input);
  const buffer=await sharp(src).resize({width,withoutEnlargement:true}).webp({quality,effort:6,smartSubsample:true}).toBuffer();
  const info=await sharp(buffer).metadata();
  edition[name]={source:sha(src),sha256:sha(buffer),width:info.width,height:info.height,bytes:buffer.byteLength};
  writeFileSync(output+name+'.webp',buffer,{flag:'wx'});
}
console.table(edition);
writeFileSync(output+'edition.json',JSON.stringify(edition,null,2)+'\n',{flag:'wx'});
