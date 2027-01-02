import * as T from 'three';
import type { AssetLibrary } from '../assets/library';
import { westPath } from '../assets/finishes';
import { collectionVisibility } from './fireplaceAsset';
import { Batch, Contacts, brass, oak, stone, type V } from './westMesh';
import { desserts } from './westPastry';

type Parts = {map:T.Texture;grain:T.Texture;croissant:T.BufferGeometry};
export async function load(assets:AssetLibrary) {
  const [map,grain,root]=await Promise.all([
    assets.texture(westPath+'entry-fond.webp','map'),
    assets.texture(westPath+'entry-grain.webp','normalMap'),
    assets.loadModel(westPath+'beurre.glb'),
  ]);
  const pastry=root.getObjectByProperty('isMesh',true);
  if(!(pastry instanceof T.Mesh) || !pastry.geometry.hasAttribute('uv'))throw Error('Missing scan UVs');
  assets.release(root);
  map.name='West / walnut, stone and pastry';
  grain.name='West / slope and roughness';
  map.anisotropy=grain.anisotropy=4;
  return {map,grain,croissant:pastry.geometry as T.BufferGeometry,install};
}

// Reuse Basic's linear secondary sampler so the same promotion and teardown
// paths bind the relief plate. It supplies RG slopes and B roughness, never opacity.
function surfaces({map,grain}:Parts,lit:boolean){
  const m=new T.MeshBasicMaterial({map,alphaMap:grain,vertexColors:true});
  m.customProgramCacheKey=()=>lit?'west-lit':'west-flat';
  m.onBeforeCompile=s=>{
    const declaration='varying vec3 vAxis,vWest,vFinish;\n';
    s.vertexShader=declaration+'attribute vec3 finish;\n'+s.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nvFinish=finish;vWest=position;vAxis=normal;');
    s.fragmentShader=declaration+s.fragmentShader.replace('#include <alphamap_fragment>','')
      .replace('#include <opaque_fragment>',`
        vec3 plate=texture2D(alphaMap,vMapUv).rgb;
        vec2 slope=plate.rg-.502;
        vec3 n=normalize(vAxis);
        vec3 eye=normalize(cameraPosition-vWest);
        vec3 ray=reflect(-eye,n);
        vec3 honey=vec3(1.,.54,.205);
        float blur=vFinish.y>0. ? vFinish.y : plate.b;
        float gleam=exp2(-abs(ray.y-.37)*(21.-12.*blur));
        outgoingLight*=max(.32,1.+dot(slope,vec2(-.68,1.07)));
        outgoingLight+=vec3(1.,.83,.61)*gleam*.062*(1.-blur);
        ${lit?`
        vec3 q=vWest-vec3(-5.012,1.145,-.62);
        if(vFinish.x>.5){
          float spots=exp2(-abs(fract((ray.z*.54+vWest.z*.12)*2.25)-.5)*6.);
          float low=exp2(-abs(ray.y+.55)*8.);
          outgoingLight=honey*(.047+.135*spots+.95*gleam+.27*low)+.046*max(n.y,0.);
        } else if(vWest.y>1.102 && q.y<.002) {
          float wash=exp2(-abs(q.z)*1.24);
          float line=exp2(-abs(q.x-.26+ray.x*.13+slope.x*.78)*17.);
          float sky=smoothstep(.11,.95,-ray.z+slope.y);
          outgoingLight+=honey*wash*(.013+.17*line)+vec3(.013,.028,.061)*sky;
        } else {
          float under=smoothstep(.84,1.015,vWest.y)*(1.-smoothstep(1.015,1.08,vWest.y));
          outgoingLight*=1.-.67*under;
          outgoingLight+=diffuseColor.rgb*vec3(1.,.72,.42)*vFinish.z;
        }`:''}
        #include <opaque_fragment>
      `);
  };
  return m;
}

function joinery(b:Batch,ao:Contacts){
  const deep={...oak,color:0x865e50};
  b.block('plinth',[-5.05,.057,.34],[.714,.114,4.44],deep,.005);
  b.block('carcass',[-5.05,.551,.34],[.806,.874,4.6],deep,.005);
  b.block('apron',[-5.05,1.045,.34],[.874,.114,4.68],oak,.006);
  b.block('filet',[-5.05,1.082,.34],[.881,.006,4.688],brass,.001);
  b.block('slab',[-5.05,1.1235,.34],[.99,.043,4.78],{rect:stone},.005);
  b.block('lip',[-5.05,1.1,.34],[.939,.004,4.73],brass,.001);
  ao.stamp(-5.05,0,.34,.612,2.44,.94,.14);

  ao.stamp(-5.02,1.145,1.7,.139,.139,.72);
  const shade=(p:V)=>.51+.28*Math.sin((p[1]-.07)*3.28);
  const stile={...oak,shade};
  for(let i=0;i<14;i++){
    const z=.34+(i-6.5)*.32;
    const side='door-'+i;
    b.block(side,[-4.636,.55,z],[.023,.846,.31],{...deep,shade},.002);
    b.block('field-'+i,[-4.622,.55,z],[.005,.701,.19],{...oak,shade},.002);
    for(const k of [-1,1]){
      b.block('stile-'+i+'/'+k,[-4.618,.55,z+k*.132],[.013,.843,.046],stile,.002);
      b.block('rail-'+i+'/'+k,[-4.618,.55+k*.394,z],[.013,.058,.218],stile,.002);
      b.block('bead-'+i+'/'+k,[-4.62,.55,z+k*.106],[.009,.732,.0023],brass);
      b.rod('boss-'+i+'/'+k,[-4.6025,.817,z+k*.064],0,.006,.035,brass,6);
    }
    for(const k of [-1,1])b.block('filigree-'+i+'/'+k,[-4.62,.55+k*.365,z],[.009,.0023,.21],brass);
    b.rod('pull-'+i,[-4.587,.817,z],2,.005,.16);
  }
  for(const k of [-1,1]){
    const z=.34+k*2.31;
    b.block('return'+k,[-5.05,.55,z],[.806,.874,.02],stile,.004);
    for(const j of [-1,1]){
      b.block('end field'+k+'/'+j,[-5.05+j*.18,.55,z+k*.016],[.324,.79,.015],{...deep,shade},.003);
      b.block('post'+k+'/'+j,[-5.05+j*.405,.55,.34+2.27*k],[.075,.876,.061],stile,.004);
    }
  }
  b.rod('foot rail',[-4.48,.18,.35],2,.023,4.3,brass,16);
  for(let i=0;i<5;i++){
    const z=2.5-i*1.075;
    b.rod('rosette-'+i,[-4.611,.18,z],0,.042,.023,brass,12);
    b.rod('strut-'+i,[-4.54,.18,z],0,.014,.129);
  }
}

function vitrine(b:Batch,panes:Batch){
  const x=-5.012,z=-.62,h=1.145;
  b.block('shoe',[x,h+.024,z],[.543,.048,1.229],oak,.007);
  b.block('string',[x,h+.034,z],[.544,.006,1.23],brass,.001);
  // The 6 mm end panes must bear on the flat, inside the perimeter chamfer.
  b.block('bed',[x,h+.053,z],[.53,.01,1.228],{rect:stone},.0015);
  for(const i of [-1,1]){
    for(const j of [-1,1]){
      const u=x+i*.242,v=z+j*.593;
      b.rod('pier'+i+'/'+j,[u,h+.245,v],1,.007,.374);
      for(const a of [.067,.226,.416])
        b.rod('ferrule'+i+'/'+j+'/'+a,[u,h+a,v],1,.013,.017,brass,10);
    }
    for(const y of [.223,.424])b.block('bar'+i+'/'+y,[x+i*.242,h+y,z],[.016,.017,1.196],brass,.002);
    b.block('lintel'+i,[x,h+.424,z+i*.603],[.518,.016,.013],brass,.002);
    panes.block('end'+i,[x,h+.245,z+i*.61],[.514,.374,.006],{});
  }
  for(const v of [.2125,.4135]){
    b.block('line'+v,[x+.242,h+v,z],[.017,.004,1.174],{color:0xffbe78,glow:4.1});
  }
  panes.block('front',[x+.261,h+.245,z],[.006,.374,1.226],{});
  panes.block('lid',[x,h+.435,z],[.53,.006,1.225],{});
  panes.block('shelf',[x,h+.235,z],[.49,.007,1.158],{});
}

function glass(){
  // Thin, depth-tested panes. World-space reflection bands reference the cold
  // west glazing and amber luminaires. No copy of the scene colour or depth.
  const m=new T.MeshBasicMaterial({transparent:true,depthWrite:false});
  m.onBeforeCompile=s=>{
    s.vertexShader='varying vec3 vPanel,vAxis;\n'+s.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nvPanel=position;vAxis=normal;');
    s.fragmentShader='varying vec3 vPanel,vAxis;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
      vec3 eye=normalize(cameraPosition-vPanel);
      vec3 ray=reflect(-eye,vAxis);
      float edge=pow(1.-max(dot(eye,vAxis),0.),4.);
      float w=ray.z+vPanel.z*.11;
      float lattice=smoothstep(.06,.16,abs(fract(w*3.72)-.5));
      float sky=lattice*smoothstep(.14,.76,-w)*smoothstep(-.42,.2,ray.y);
      float streak=exp2(-abs(ray.y-.22)*49.)*smoothstep(-.25,.24,w);
      float shelf=(1.-smoothstep(.004,.005,abs(vPanel.y-1.38)));
      float rim=shelf*(1.-abs(vAxis.y));
      outgoingLight=mix(vec3(.037,.062,.08),vec3(.2,.43,.79),sky)
        +vec3(.85,.53,.21)*streak+vec3(.16,.114,.073)*shelf;
      diffuseColor.a=min(.64,.09+.13*edge+.16*sky+streak*.21+shelf*.24+rim*.3);
      #include <opaque_fragment>
    `);
  };
  return m;
}

export function install(scene:T.Scene,parts:Parts,mode:string){
  const previous=collectionVisibility(scene,'WestOriginal');
  if(previous.removed!==20)throw Error('Unexpected counter inventory '+previous.removed);
  const root=new T.Group();
  root.name='West counter';
  const lit=mode!=='unlit',ao=new Contacts();
  const solid=surfaces(parts,lit);
  const entries:Record<string,number>={};
  function add(name:string,mesh:T.Mesh){
    mesh.name='West / '+name;
    mesh.matrixAutoUpdate=false;
    // Present near opaque surfaces before spending fragments on the back bar.
    if(name!=='contact' && name!=='glass')mesh.renderOrder=name==='service'?-3:name==='vitrine'?-2:-1;
    else mesh.renderOrder=name==='glass'?2:1;
    root.add(mesh);
    entries[name]=mesh.geometry.index!.count/3;
  }
  const frame=new Batch(lit);
  joinery(frame,ao);
  add('walnut',new T.Mesh(frame.make(),solid));
  if(mode!=='joinery'){
    const structure=new Batch(lit),panes=new Batch(lit);
    vitrine(structure,panes);
    ao.stamp(-5.012,1.145,-.62,.38,.728,.94,.21);
    add('vitrine',new T.Mesh(structure.make(),solid));
    if(mode!=='no-food'){
      const food=new Batch(lit);
      desserts(food,ao,parts.croissant);
      add('service',new T.Mesh(food.make(),solid));
    }
    if(mode!=='no-glass')add('glass',new T.Mesh(panes.make(),glass()));
  }
  if(lit)add('contact',ao.make());
  previous.set(false);
  scene.add(root);
  return {mode,restore:()=>previous.set(true),
    snapshot:()=>({mode,removed:previous.removed,triangles:entries})};
}
