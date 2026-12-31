// Called inside the isolated browser after a real draw. This probe owns no resources.
export function survey() {
  const scene = window.__world.scene;
  const gl = document.querySelector('canvas').getContext('webgl2');
  const formats = { 37808:'ASTC 4x4', 36492:'BC7', 33776:'BC1', 33777:'BC1A', 33779:'BC3',
    37492:'ETC2', 37496:'ETC2 RGBA', 1023:'RGBA8', 1028:'RED', 36196:'ETC1' };
  const ids = new Map();
  const key = item => {
    if (!ids.has(item)) ids.set(item,ids.size+1);
    return ids.get(item);
  };
  const bySource = new Map(), parts = [];
  scene.traverseVisible(mesh => {
    if (!mesh.isMesh && !mesh.isPoints) return;
    const study = scene.getObjectByName('HearthStudy');
    const measured = study?.getObjectById(mesh.id);
    for (const m of [mesh.material].flat()) {
      const bindings = {};
      for(const [role,t] of Object.entries(m)) {
        if (!t?.isTexture) continue;
        const {width=0,height=0}=t.image||{};
        const signature = [key(t.source),t.wrapS,t.wrapT,t.minFilter,t.magFilter,t.anisotropy,t.format,t.type,
          t.generateMipmaps,t.premultiplyAlpha,t.flipY,t.unpackAlignment,t.colorSpace].join('/');
        if (!bySource.has(signature)) {
          let bytes=width*height*4, levels=1;
          if (t.isCompressedTexture) {
            bytes=t.mipmaps.reduce((v,mip)=>v+mip.data.byteLength,0);
            levels=t.mipmaps.length;
          } else if(t.generateMipmaps) {
            for(let x=width,y=height;x>1||y>1;levels++){
              x=Math.max(1,x>>1);y=Math.max(1,y>>1);bytes+=x*y*4;
            }
          }
          bySource.set(signature,{key:key(t),image:key(t.source),name:t.name||t.image?.src?.split('/').pop()?.slice(0,65)||'generated',
            width,height,levels,bytes,format:formats[t.format]||t.format,space:t.colorSpace||'data',refs:[]});
        }
        const rec=bySource.get(signature);
        const ref=[m.name||m.type,key(m),role].join('/');
        if(!rec.refs.includes(ref))rec.refs.push(ref);
        bindings[role]=rec.key;
      }
      if(measured)parts.push({name:mesh.name,geometry:key(mesh.geometry),material:key(m),bindings,
        triangles:mesh.geometry.index.count/3,world:mesh.matrixWorld.toArray()});
    }
  });
  const maps=[...bySource.values()];
  return {parts,maps,bytes:maps.reduce((s,m)=>s+m.bytes,0),extensions:gl.getSupportedExtensions().filter(k=>/compress|timer_query|context/i.test(k)),
    gpuUploads:window.hearthUploads||[], sceneRevision:window.__cafe.currentCamera().sceneRevision};
}

export function watchStorage() {
  window.hearthUploads=[];
  const proto=WebGL2RenderingContext.prototype;
  const original=proto.texStorage2D;
  proto.texStorage2D=function(target,levels,format,width,height) {
    window.hearthUploads.push([format.toString(16),width,height,levels]);
    return original.call(this,target,levels,format,width,height);
  };
}

// Collect indexed supports from live Three instance transforms in metres, converted back to Z-up.
export function supports() {
  const wanted={
    rug:[0,.014,-3.46],plinth:[0,.035,-4.12],post:[0,.25,-4.12],top:[0,.51,-4.12],
    cup:[-.23,.629,-4.15],saucer:[-.23,.567,-4.15],book:[.19,.581,-4.04],
  };
  const output={};
  const scene=window.__world.scene;
  scene.updateMatrixWorld(true);
  scene.traverseVisible(m=>{
    if(!m.isInstancedMesh)return;
    const matrix=m.matrixWorld.clone();
    for(let j=0;j<m.count;j++){
      m.getMatrixAt(j,matrix);
      matrix.premultiply(m.matrixWorld);
      const e=matrix.elements;
      for(const [name,xyz] of Object.entries(wanted)){
        if(!xyz.every((q,i)=>Math.abs(q-e[12+i])<1e-5))continue;
        if(output[name])throw new Error('Duplicate support '+name);
        const geo=m.geometry, v=geo.attributes.position, vertices=[],faces=[];
        for(let i=0;i<v.count;i++){
          const point=m.position.clone().fromBufferAttribute(v,i).applyMatrix4(matrix);
          vertices.push([point.x,-point.z,point.y]);
        }
        for(let i=0;i<geo.index.count;i+=3)faces.push([0,1,2].map(k=>geo.index.getX(i+k)));
        output[name]={vertices,faces};
      }
    }
  });
  for(const name of Object.keys(wanted))if(!output[name])throw new Error('Missing '+name);
  return output;
}
