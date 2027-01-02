import * as T from 'three';

export type V = [number,number,number];
type Rect = [number,number,number,number];
export const plain: Rect = [712,948,244,48];
export const wood: Rect = [5,5,502,502];
export const stone: Rect = [6,518,1012,244];
export const brass: Finish = {color:0xe4ad68, metal:.81, gloss:.32, glow:.09};
export const oak: Finish = {rect:wood};
export const china: Finish = {color:0xfff3e1, gloss:.24, glow:.13};
export interface Finish {
  rect?: Rect; color?: number; metal?: number; gloss?: number; glow?: number;
  shade?: (v:V, normal:V)=>number;
}
const rand=(i:number)=>.5+.5*Math.sin(127*i+Math.cos(i*3)*7);
const signs=[-1,1];
const plus=(a:V,b:V):V=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]];
const axis=(k:number,n:number):V=>[k===0?n:0,k===1?n:0,k===2?n:0];

/** A batch retains contiguous index ranges, even for individual brass fittings.
 * Vertices are baked once in room coordinates. No scene graph per biscuit. */
export class Batch {
  private position:number[]=[];
  private normal:number[]=[];
  private uv:number[]=[];
  private color:number[]=[];
  private surface:number[]=[];
  private indices:number[]=[];
  private spans:{name:string;start:number;count:number}[]=[];
  constructor(readonly lit:boolean) {}
  get count(){return this.indices.length}
  private append(name:string,first:number){
    this.spans.push({name,start:first,count:this.count-first});
  }
  private add(p:V,n:V,u:number,v:number,m:Finish){
    const [x,y,w,h]=m.rect??plain;
    this.position.push(...p);
    this.normal.push(...n);
    this.uv.push((x+w*u)/1024,(y+h*v)/1024);
    const c=new T.Color(m.color??0xffffff);
    if(this.lit){
      const up=Math.max(0,n[1]),rake=Math.max(0,.72*n[0]+.33*n[2]+.5*n[1]);
      const pool=Math.exp(-Math.abs(p[2]+.62)*1.14);
      if(p[1]<1.102){
        const light=.38+.18*pool+.37*rake+.56*up;
        c.multiplyScalar(light*(m.shade?.(p,n)??1));
        c.g*=.85;c.b*=.72;
      }else if(p[1]>1.146){
        // Bake a broad strip above each shelf. Preserve a darker lower edge
        // on the biscuits and a warm interior bounce on front-facing normals.
        const inside=1-.6*Math.min(1,Math.abs(p[0]+4.88)*2.6);
        c.multiplyScalar((.19+.49*rake+.52*up+.25*inside)*(m.shade?.(p,n)??1));
        c.g*=.875;c.b*=.755;
      }else{
        c.multiplyScalar(.33+.43*up+.19*rake);
      }
    }
    this.color.push(c.r,c.g,c.b);
    this.surface.push(m.metal??0,m.gloss??0,this.lit ? m.glow??0 : 0);
  }
  // Three's UV convention here matches the unflipped glTF samplers.
  mesh(name:string,g:T.BufferGeometry,m:Finish){
    const p=g.getAttribute('position'),n=g.getAttribute('normal'),uv=g.getAttribute('uv');
    const offset=this.position.length/3,first=this.count;
    for(let i=0;i<p.count;i++)this.add([p.getX(i),p.getY(i),p.getZ(i)],[n.getX(i),n.getY(i),n.getZ(i)],
      uv?.getX(i)??.5,uv?.getY(i)??.5,m);
    for(let i=0;i<(g.index?.count??p.count);i++)this.indices.push(offset+(g.index?.getX(i)??i));
    this.append(name,first);
    g.dispose();
  }
  // Planar cuts with mitred edges. Six faces, twelve chamfers and eight corners.
  block(name:string,c:V,d:V,m:Finish,bevel=0,angle=0){
    const first=this.count,b=Math.min(...d.map(x=>x*.48),bevel);
    const a=Math.cos(angle),s=Math.sin(angle);
    const rotate=([x,y,z]:V):V=>[a*x+s*z,y,a*z-s*x];
    const point=(i:number,sign:number,j:number,k:number):V=>{
      const v:V=[0,0,0];
      v[i]=sign*d[i]/2;
      v[(i+1)%3]=j*(d[(i+1)%3]/2-b);
      v[(i+2)%3]=k*(d[(i+2)%3]/2-b);
      return v;
    };
    const face=(ps:V[],out:V)=>{
      const p=ps.map(v=>new T.Vector3(...v));
      const normal=p[1].sub(p[0]).cross(p[2].sub(p[0])).normalize();
      if(normal.dot(new T.Vector3(...out))<0){ps.reverse();normal.negate()}
      const n=rotate(normal.toArray()),id=this.position.length/3;
      const skip=out.findIndex(v=>v!==0);
      let u=(skip+1)%3,v=(skip+2)%3;
      if(d[v]>d[u])[u,v]=[v,u];
      const isWood=m.rect===wood,ru=isWood?Math.min(1,d[u]/1.15):1,rv=isWood?Math.min(1,d[v]/1.15):1;
      const ou=(1-ru)*rand(c[0]*25+c[1]),ov=(1-rv)*rand(c[2]*27+c[1]);
      for(const q of ps)this.add(plus(c,rotate(q)),n,ou+ru*(q[u]/d[u]+.5),ov+rv*(q[v]/d[v]+.5),m);
      this.indices.push(id,id+1,id+2);
      if(ps.length===4)this.indices.push(id,id+2,id+3);
    };
    for(let i=0;i<3;i++)for(const j of signs){
      face([point(i,j,-1,-1),point(i,j,1,-1),point(i,j,1,1),point(i,j,-1,1)],axis(i,j));
      if(b)for(const k of signs){
        const t=(i+1)%3;
        face([point(i,j,k,-1),point(i,j,k,1),point(t,k,1,j),point(t,k,-1,j)],plus(axis(i,j),axis(t,k)));
      }
    }
    if(b)for(const x of signs)for(const y of signs)for(const z of signs)
      face([point(0,x,y,z),point(1,y,z,x),point(2,z,x,y)],[x,y,z]);
    this.append(name,first);
  }
  rod(name:string,c:V,k:number,r:number,h:number,m:Finish=brass,segments=8){
    const geo=new T.CylinderGeometry(r,r,h,segments);
    if(k===0)geo.rotateZ(Math.PI/2);
    if(k===2)geo.rotateX(Math.PI/2);
    this.mesh(name,geo.translate(...c),m);
  }
  make(){
    const g=new T.BufferGeometry();
    for(const [key,data] of Object.entries({position:this.position,normal:this.normal,uv:this.uv,color:this.color,finish:this.surface}))
      g.setAttribute(key,new T.Float32BufferAttribute(data,key==='uv'?2:3));
    g.setIndex(this.indices);
    g.userData.spans=this.spans;
    g.computeBoundingSphere();
    return g;
  }
}

export class Contacts {
  private points:number[]=[];
  private rgba:number[]=[];
  private indices:number[]=[];
  stamp(x:number,y:number,z:number,w:number,d:number,opacity=.65,power=1,angle=0){
    // A light penumbra around the physical footprint. Depth-tested, no shadow pass.
    const base=this.points.length/3;
    const n=16;
    for(let j=0;j<3;j++)for(let k=0;k<n;k++){
      const theta=k*Math.PI*2/n;
      const curve=(a:number)=>Math.sign(a)*Math.abs(a)**power*[0,.64,1][j];
      const u=curve(Math.cos(theta))*w,v=curve(Math.sin(theta))*d;
      this.points.push(x+u*Math.cos(angle)+v*Math.sin(angle),y+.00032,z+v*Math.cos(angle)-u*Math.sin(angle));
      this.rgba.push(.025,.008,.003,[opacity,.48*opacity,0][j]);
      const i=base+j*n+k,t=base+j*n+(k+1)%n;
      if(j)this.indices.push(i-n,t,i,i-n,t-n,t);
    }
  }
  make(){
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(this.points,3));
    g.setAttribute('color',new T.Float32BufferAttribute(this.rgba,4));
    g.setIndex(this.indices);
    return new T.Mesh(g,new T.MeshBasicMaterial({transparent:true,vertexColors:true,depthWrite:false}));
  }
}
