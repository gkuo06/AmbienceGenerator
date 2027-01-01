import { entry } from '../assets/finishes';
import { combustion } from './combustion';
import { lightSalon } from './alcove';
import * as T from 'three';
import type { AssetLibrary } from '../assets/library';
import type { Materials } from './materials';
import type { lighting } from './lighting';
import { collectionVisibility } from './fireplaceAsset';
import { setting } from './salon';

import patch from './logs.json';

/** Install one rigid transform per log, including bark, end grain and checks.
 * Geometry belongs exclusively to this world's fireplace instance. The library
 * keeps the original GLB buffers for fallback and owns their disposal. */
function stack(scene:T.Scene){
  const root=scene.getObjectByName('Authored_Fireplace')!;
  const copies=new Map<string,[T.Mesh,T.BufferGeometry,T.BufferGeometry]>();
  root.traverse(o=>{
    if(!(o instanceof T.Mesh)||!(o.material instanceof T.MeshStandardMaterial))return;
    if(Object.values(patch.logs).some(log=>o.material.name in log.runs))
      copies.set(o.material.name,[o,o.geometry,o.geometry.clone()]);
  });
  for(const log of Object.values(patch.logs)){
    const [x,y,z,a]=log.transform;
    const m=new T.Matrix4().makeRotationY(a).setPosition(x,y,z);
    for(const [id,runs] of Object.entries(log.runs)){
      const entry=copies.get(id);
      if(!entry)throw new Error('Missing fuel surface '+id);
      const p=entry[2].attributes.position,n=entry[2].attributes.normal,t=entry[2].attributes.tangent;
      const v=new T.Vector3();
      for(const [start,end] of runs){
        if(end>p.count)throw new Error('Fireplace revision mismatch');
        for(let i=start;i<end;i++){
          v.fromBufferAttribute(p,i).applyMatrix4(m);p.setXYZ(i,v.x,v.y,v.z);
          for(const attr of [n,t])if(attr){
            v.fromBufferAttribute(attr,i).transformDirection(m);
            attr.setXYZ(i,v.x,v.y,v.z);
          }
        }
      }
    }
  }
  for(const [mesh,,g] of copies.values()){
    g.computeBoundingBox();g.computeBoundingSphere();mesh.geometry=g;
  }
  return ()=>{for(const [o,source,g] of copies.values()){o.geometry=source;g.dispose()}};
}

const dir = '/assets/hearth/phase2b3e/v1/';
export async function plates(library: AssetLibrary) {
  const start=performance.now();
  const swatch=async (name:string) => {
    if(library.delivery) return library.texture(entry+name+'.webp','map');
    if(library.supportsBlocks()){
      try {
        const map=await library.texture(dir+name+'.ktx2','map');
        if ('isCompressedTexture' in map && map.mipmaps?.length) return map;
      } catch { /* Retry only the failed plate. */ }
    }
    return library.texture(dir+name+'.webp','map');
  };
  const [field,boards,wood,cut]=await Promise.all([
    swatch('merino'),swatch('salon'),library.texture(dir+'veneer.webp','map'),
    library.texture(dir+'cut.webp','normalMap')]);
  for(const [name,tex] of Object.entries({field,boards,wood,cut})){
    tex.name='Salon / '+name;
    tex.anisotropy=4;
    if(tex===boards||tex===cut){
      tex.wrapS=tex.wrapT=T.RepeatWrapping;
      tex.repeat.set(14/3.394,12/3.394);
    }
    tex.needsUpdate=true;
  }
  return {field,boards,wood,cut,ms:performance.now()-start};
}

export function install(scene:T.Scene,lights:ReturnType<typeof lighting>,materials:Materials,
  maps:Awaited<ReturnType<typeof plates>>,still:boolean,compact=false){
  const previous=collectionVisibility(scene,'FiresideProps');
  if(previous.removed!==10)throw new Error('Unexpected table inventory '+previous.removed);
  const undoStack=stack(scene);
  const group=new T.Group();
  group.name='Winter salon';
  setting(group,maps.wood,maps.field,compact);
  const floor=materials.floor;
  const saved=floor.map;
  floor.map=maps.boards;floor.normalMap=maps.cut;floor.roughness=.43;
  floor.onBeforeCompile=shader=>{
    // Both floor slabs share one instanced draw. World depth keeps the
    // 120 mm modules continuous across different slab sizes.
    shader.vertexShader=shader.vertexShader.replace('#include <uv_vertex>',`
      #include <uv_vertex>
      #if defined(USE_INSTANCING) && defined(USE_MAP) && defined(USE_NORMALMAP)
        if (normal.y > .5) {
          float boardZ=(instanceMatrix*vec4(position,1.)).z;
          vMapUv.y=(.5-boardZ/12.)*mapTransform[1][1];
          vNormalMapUv.y=vMapUv.y;
        }
      #endif
    `);
    shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>',`
      vec3 finishSample=texture2D(normalMap,vNormalMapUv).rgb;
      vec2 slope=(finishSample.rg-.502)*1.08;
      normal=normalize(tbn*vec3(slope,1.));
      roughnessFactor=finishSample.b;
    `);
  };
  floor.needsUpdate=true;
  const pulse={value:1};
  lightSalon(scene,lights,materials,group,pulse,compact);
  const flame=combustion(group,lights,pulse,still);
  previous.set(false);scene.add(group);
  return {
    update:flame.update,
    snapshot:()=>({removed:previous.removed,ms:maps.ms,static:still,seconds:flame.seconds.value,glow:pulse.value}),
    restore(){
      undoStack();
      previous.set(true);
      floor.map=saved;floor.normalMap=null;floor.roughness=.64;
      // AssetLibrary collects this group and the restored procedural materials on world teardown.
    },
  };
}
