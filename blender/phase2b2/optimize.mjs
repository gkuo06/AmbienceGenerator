import fs from 'node:fs';
import sharp from 'sharp';

const path='public/assets/fireplace/fireplace-v1.glb';
const original=fs.readFileSync(path), length=original.readUInt32LE(12);
const gltf=JSON.parse(original.subarray(20,20+length).toString());
const bin=original.subarray(28+length);
if(gltf.scenes.length!==1 || gltf.meshes.length!==1 || gltf.materials.length!==11)
  throw new Error('Fireplace export contains unexpected scenes, meshes or materials');
for(const primitive of gltf.meshes[0].primitives){
  const position=gltf.accessors[primitive.attributes.POSITION];
  if(position.min.some((v,i)=>v<[-1.60,-.025,-6.12][i]) || position.max.some((v,i)=>v>[1.60,3.04,-4.98][i]))
    throw new Error('Export contains geometry outside the approved fireplace envelope');
  for(const attribute of ['NORMAL','TEXCOORD_0','TEXCOORD_1','COLOR_0'])
    if(primitive.attributes[attribute]===undefined)throw new Error('Missing '+attribute);
}
const imageViews=new Map(gltf.images.map(image=>[image.bufferView,image]));
// Blender packs same-size AO/roughness maps even when their UV channels differ.
// Reuse one UV1 contact map for every material; tiled roughness can then stay small.
const aoImage=gltf.images.findIndex(image=>image.name==='contact-occlusion');
const aoTexture=gltf.textures.findIndex(texture=>texture.source===aoImage);
if(aoTexture<0)throw new Error('Missing shared contact-occlusion map');
for(const material of gltf.materials)material.occlusionTexture={index:aoTexture,texCoord:1};
const chunks=[],maps=[];let offset=0;
for(let i=0;i<gltf.bufferViews.length;i++){
  const view=gltf.bufferViews[i],image=imageViews.get(i);
  let bytes=bin.subarray(view.byteOffset??0,(view.byteOffset??0)+view.byteLength);
  if(image){
    const name=image.name.toLowerCase();
    const normal=name.includes('normal');
    const size=name==='contact-occlusion'?1024:name.endsWith('-orm')?256:
      /limestone|bark|splitoak/.test(name)?(normal?512:1024):/firebrick|endgrain|charcoal/.test(name)?512:256;
    const raw=await sharp(bytes).resize(size,size,{fit:'inside',withoutEnlargement:true}).removeAlpha().raw().toBuffer({resolveWithObject:true});
    if(name.endsWith('-orm'))for(let p=0;p<raw.data.length;p+=raw.info.channels)raw.data[p]=255;
    bytes=await sharp(raw.data,{raw:raw.info}).jpeg({quality:normal?96:92,chromaSubsampling:'4:4:4'}).toBuffer();
    image.mimeType='image/jpeg';
    const meta=await sharp(bytes).metadata();
    maps.push({name:image.name,bytes:bytes.length,width:meta.width,height:meta.height,mimeType:image.mimeType,
      estimatedRgbaMipBytes:Math.ceil(meta.width*meta.height*4*4/3)});
  }
  view.byteOffset=offset;view.byteLength=bytes.length;view.buffer=0;
  chunks.push(bytes);offset+=bytes.length;
  const pad=(4-offset%4)%4;if(pad){chunks.push(Buffer.alloc(pad));offset+=pad;}
}
gltf.buffers=[{byteLength:offset}];
const raw=Buffer.from(JSON.stringify(gltf));
const json=Buffer.concat([raw,Buffer.alloc((4-raw.length%4)%4,32)]);
const binary=Buffer.concat(chunks);
const header=Buffer.alloc(20);header.write('glTF');header.writeUInt32LE(2,4);
header.writeUInt32LE(28+json.length+binary.length,8);header.writeUInt32LE(json.length,12);header.writeUInt32LE(0x4e4f534a,16);
const bh=Buffer.alloc(8);bh.writeUInt32LE(binary.length);bh.writeUInt32LE(0x004e4942,4);
const output=Buffer.concat([header,json,bh,binary]);fs.writeFileSync(path,output);
const report={beforeBytes:original.length,glbBytes:output.length,embeddedTextureBytes:maps.reduce((n,m)=>n+m.bytes,0),
  imageCount:maps.length,estimatedImageRgbaMipBytes:maps.reduce((n,m)=>n+m.estimatedRgbaMipBytes,0),maps,
  triangles:gltf.meshes[0].primitives.reduce((n,p)=>n+gltf.accessors[p.indices].count/3,0),
  primitives:gltf.meshes[0].primitives.length,materials:gltf.materials.length,scenes:gltf.scenes.length,
  notes:'RGBA8 plus full mip-chain estimate; GPU allocations can differ. Texture coordinate channels and vertex tints preserved.'};
fs.writeFileSync('artifacts/phase2b2/runtime-optimized.json',JSON.stringify(report,null,2)+'\n');
console.log('Optimized fireplace:',report.glbBytes,'bytes,',report.triangles,'triangles,',report.imageCount,'embedded images');
