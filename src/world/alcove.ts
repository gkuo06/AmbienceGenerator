import * as T from 'three';
import type { Materials } from './materials';
import type { lighting } from './lighting';

// Shape the light at the receiver in linear space. Keep Three's decoded albedo,
// tangent basis, cached shadows, view-dependent specular and D.1 lightmap shader.
type Radiance = {value:number};
function finish(m:T.MeshStandardMaterial, id:string, source:string, pulse:Radiance){
  const old=m.onBeforeCompile, cache=m.customProgramCacheKey();
  m.customProgramCacheKey=()=>cache+' / salon '+id;
  m.onBeforeCompile=(s,r)=>{
    old.call(m,s,r);
    s.uniforms.uGlow=pulse;
    s.vertexShader='varying vec3 vSalon;\n'+s.vertexShader.replace('#include <project_vertex>',`
      #include <project_vertex>
      vec4 place = vec4(transformed,1.);
      #ifdef USE_INSTANCING
        place=instanceMatrix*place;
      #endif
      vSalon=(modelMatrix*place).xyz;
    `);
    s.fragmentShader=`
      varying vec3 vSalon;
      uniform float uGlow;
      float pool(vec3 q){return exp2(-dot(q,q));}
      float fall(vec2 q){return exp2(-dot(q,q));}
    `+s.fragmentShader.replace('#include <opaque_fragment>',`
      vec3 p=vSalon;
      vec3 amber=vec3(1.,.38,.095)*uGlow;
      vec3 honey=vec3(1.,.56,.235);
      vec3 base=diffuseColor.rgb;
      vec3 bounce=outgoingLight-totalEmissiveRadiance;
      float coal=pool((p-vec3(0.,.58,-5.24))*vec3(.76,1.35,.76));
      ${source}
      outgoingLight=max(vec3(0.),bounce+totalEmissiveRadiance);
      #include <opaque_fragment>
    `);
  };
  m.needsUpdate=true;
}

const wetWood=`
  vec3 eye=normalize(cameraPosition-p);
  vec3 ray=reflect(-eye,inverseTransformDirection(normal,viewMatrix));
  vec2 hit=p.xy+ray.xy*((p.z+5.53)/max(.02,-ray.z));
  float streak=fall((hit-vec2(0.,.71))*vec2(.82,1.48))*smoothstep(.02,.55,-ray.z);
  float edge=pow(1.-max(0.,dot(eye,vec3(0.,1.,0.))),2.);
`;
const cabinet=`
  float front=smoothstep(-5.91,-5.46,p.z);
  vec3 q=p-vec3(2.431,1.423,-5.56);
  float glow=pool(q*vec3(3.4,3.1,3.1));
  float rake=fall(vec2((mod(p.x-1.76,1.65)-.89)*2.,(p.y-2.74)*2.2));
  float board=smoothstep(.04,.45,mod(p.y-.2,.516));
  bounce*=vec3(.36,.326,.32)*(.4+.54*front);
  bounce+=honey*base*(.32*board+1.22*rake+glow*1.36+coal*.34);
  float socket = (1.-smoothstep(.054,.081,abs(q.x)))*smoothstep(1.26,1.28,p.y)
    *(1.-smoothstep(1.407,1.428,p.y))*(1.-smoothstep(.07,.10,abs(q.z)));
  totalEmissiveRadiance*=1.-.93*socket;
  bounce*=1.-.55*socket;
  totalEmissiveRadiance*=vec3(1.58,1.31,1.09);
`;
const upholstered=`
  float vis=smoothstep(.09,.6,p.y);
  float nap=pow(max(0.,1.-abs(dot(normal,normalize(vViewPosition)))),3.);
  float seam=fall((vec2(p.y,p.z)-vec2(.53,-3.78))*vec2(10.,4.5));
  bounce*=vec3(.61,.61,.72)*(.37+.58*vis-.22*seam);
  bounce+=vec3(.063,.042,.032)*nap*vis+base*amber*coal*.8;
`;
const stone=`
  float edge=smoothstep(.94,1.43,abs(p.x));
  float under=exp(-abs(p.y-1.96)*16.)*smoothstep(-5.33,-5.7,p.z);
  float mouth=fall(vec2(p.x*.85,(p.y-1.59)*4.))*smoothstep(-5.17,-5.59,p.z);
  float recess=smoothstep(1.38,1.8,abs(p.x))+smoothstep(2.9,3.4,p.y);
  float patina=.965+.02*sin(27.*p.x+14.*p.y+cos(p.y*54.));
  bounce*=vec3(.42,.455,.595)*patina*(1.-.24*edge-.43*under-.58*mouth-.2*recess);
  bounce+=base*amber*coal*.49;
`.replaceAll('smoothstep(-5.33,-5.7,p.z)','(1.-smoothstep(-5.7,-5.33,p.z))')
  .replaceAll('smoothstep(-5.17,-5.59,p.z)','(1.-smoothstep(-5.59,-5.17,p.z))');
const hearth=`
  float soot=.93-.56*smoothstep(.81,1.75,p.y);
  bounce*=vec3(.31,.235,.208)*soot;
  bounce+=base*amber*coal*.78;
`;

export function lightSalon(scene:T.Scene, fixtures:ReturnType<typeof lighting>,m:Materials,group:T.Group,pulse:Radiance,shared=false) {
  fixtures.alcove.intensity=6;
  // Aliases are safe only for byte-identical patches. Three still includes
  // material features, mapping and base hooks in its program key.
  const patches=new Map<string,string>();
  const treat=(material:T.MeshStandardMaterial,id:string,source:string)=>{
    const label=source===hearth?'fuel':id;
    if(!patches.has(source)) patches.set(source,label);
    finish(material,shared?patches.get(source)!:label,source,pulse);
  };
  const bind=(obj:T.Object3D,source:(id:string)=>string)=>{
    obj.traverse(o=>{
      if(!(o instanceof T.Mesh))return;
      for(const mat of [o.material].flat())if(mat instanceof T.MeshStandardMaterial){
        const id=mat.name||o.name;
        treat(mat,id,source(id));
      }
    });
  };
  const cabinetRoot=scene.getObjectByName('HearthStudy')!;
  for(const id of ['Fauteuil','Fen','Rayon','Est']){
    const mesh=cabinetRoot.getObjectByName(id) as T.Mesh<T.BufferGeometry,T.MeshStandardMaterial>;
    // Fauteuil and Rayon use a single material and atlas. Specialize by vertex position.
    if(id==='Rayon')continue;
    treat(mesh.material,id,id==='Est'?cabinet:id==='Fen'?upholstered:
      `if(p.z < -5.1){${cabinet}}else{${upholstered}}`);
  }
  bind(scene.getObjectByName('Authored_Fireplace')!,id=>{
    if(id.endsWith('Limestone'))return stone;
    if(id.endsWith('Brass'))return 'bounce*=.79;bounce+=amber*.11;';
    if(id.endsWith('Ember'))return 'bounce*=.45;totalEmissiveRadiance*=uGlow*1.65;';
    if(id.endsWith('Firebrick')||id.endsWith('Mortar'))return hearth+`
      bounce+=base*honey*.056;
      bounce+=base*amber*.57*pool((p-vec3(.07,.67,-5.86))*vec3(1.36,1.56,1.));
    `;
    return hearth;
  });
  treat(m.floor,'parquet',wetWood+`
    float nook=1.-smoothstep(-4.,2.,p.z);
    vec2 rim=max(abs(p.xz-vec2(0.,-3.46))-vec2(2.46,1.02),0.);
    float occ=.99-.59*fall(rim*19.)-.51*exp(-abs(p.z+5.46)*10.);
    float pane=fall(vec2((p.x+6.)*.84,(p.z+2.7)*.27));
    bounce*=vec3(.414,.435,.49)*(1.-.38*nook);
    bounce+=vec3(.038,.084,.16)*pane*(.18+edge);
    bounce+=amber*(streak*(.14+.39*edge)+base*coal*.59);
    bounce*=max(.16,occ)*(1.-.9*fall((p.xz-vec2(4.91,-5.235))*3.9));
  `);
  const woodwork=`
    float inside=(1.-smoothstep(-3.75,.15,p.z))*smoothstep(-6.5,-5.9,p.z)*(1.-smoothstep(3.,3.85,p.y));
    float sconce=pool((p-vec3(-2.69,2.5,-5.37))*vec3(1.6,1.54,1.8));
    bounce=mix(bounce,bounce*vec3(.27,.26,.3)+base*honey*sconce,inside);
    float edge=1.-smoothstep(-4.9,-.4,p.z);
    float wall=smoothstep(3.1,4.25,p.y)*smoothstep(-7.1,-5.7,p.z);
    bounce*=mix(vec3(1.),vec3(.34,.36,.51),edge*wall);
  `;
  const originals=new Set<T.MeshStandardMaterial>();
  scene.traverse(o=>{
    if(o instanceof T.InstancedMesh && o.material instanceof T.MeshStandardMaterial &&
      o.material!==m.floor && o.userData.sourceCollections?.some((id:string)=>['Architecture','Bookshelves','Mezzanine'].includes(id)))
      originals.add(o.material);
  });
  for(const obj of originals)treat(obj,'alcove',woodwork);
  bind(group,id=>{
    if(id==='Knot field')return `
      float radius=length(p.xz-vec2(0.,-4.12));
      float occlusion=1.-.74*(1.-smoothstep(.27,.35,radius))-.29*fall(vec2(radius*2.52,0.));
      float side=1.-smoothstep(.008,.014,p.y);
      float twist=sin(p.x*1455.)*sin(p.z*1410.);
      float pile=.035*twist*(1.-smoothstep(.003,.011,fwidth(p.x)+fwidth(p.z)));
      bounce*=vec3(.472,.438,.525)*(.91+pile-side*.47);
      bounce=(bounce+base*amber*coal*.52)*occlusion;
    `;
    if(id==='Marquetry')return wetWood+`
      float foot=smoothstep(.05,.097,p.y);
      float lid=smoothstep(.47,.551,p.y);
      float saucer=length(p.xz-vec2(-.23,-4.15));
      vec2 q=p.xz-vec2(.229,-4.15);
      float book=length(max(abs(mat2(.353,-.936,.936,.353)*q)-vec2(.107,.142),0.));
      float contact=1.-.86*exp(-book*69.)-.78*(1.-smoothstep(.047,.121,saucer));
      bounce*=vec3(.4,.54,.57)*(.22+.24*foot+.54*lid);
      bounce+=amber*(base*coal*.63+streak*(.051+.24*edge));
      bounce*=mix(.9,max(.075,contact),lid);
      bounce*=1.-.45*fall((p.xz-vec2(.07,-3.914))*vec2(26.,18.))*lid;
    `;
    if(id==='Stiles')return `
      float poolLight=fall((p.yz-vec2(1.93,-4.74))*vec2(.95,.7));
      bounce*=vec3(.44,.59,.86)*(.41+.64*smoothstep(.03,.74,p.y));
      bounce+=base*honey*poolLight*.34;
    `;
    if(id==='Laurus')return 'bounce*=vec3(.83,.8,.66)*(.69+.86*smoothstep(.01,1.78,p.y));';
    if(id==='Crema')return `
      float rim=smoothstep(.052,.062,length(p.xz-vec2(-.23,-4.15)));
      bounce=.44*bounce+vec3(.22,.083,.018)*rim*(.8+.2*sin(p.z*350.));
    `;
    if(id==='Ivory')return `
      float radius=length(p.xz-vec2(-.23,-4.15));
      float inside=(1.-smoothstep(.058,.063,radius))*smoothstep(.64,.68,p.y);
      float seam=fall(vec2((p.y-.566)*90.,(radius-.038)*31.));
      bounce*=vec3(.45,.46,.56)*(1.-.71*seam-.7*inside);
      bounce+=amber*base*coal*.18;
    `;
    if(id==='Burnished')return 'bounce*=.38;bounce+=amber*.057;';
    return 'bounce*=.62; bounce+=base*amber*coal*.18;';
  });
}
