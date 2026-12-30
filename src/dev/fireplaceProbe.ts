import { InstancedMesh, Matrix4, Mesh, Vector3, type Scene, type PerspectiveCamera, type WebGLRenderer } from 'three';
import { modelMetrics } from '../world/fireplaceAsset';

/** Development evidence from actual scene objects / instance transforms, not a second camera rig. */
export function fireplaceProbe(scene: Scene, camera: PerspectiveCamera, renderer: WebGLRenderer) {
  scene.updateMatrixWorld(true); camera.updateMatrixWorld(true);
  const targets: [string, number[], string?][] = [
    ['Sign center',[0,2.48,-5.64]],
    ['Left brass finial',[-.82,.43,-5.18],'Landmark_LeftBrassFinial'],
    ['Right brass finial',[.82,.43,-5.18],'Landmark_RightBrassFinial'],
    ['Coffee surface',[-.23,.686,-4.15]],
  ];
  const landmarks = targets.map(([name, expected, anchor]) => {
    const matches: { position: Vector3; source: string }[] = [];
    const authored = anchor && scene.getObjectByName(anchor);
    if (authored) matches.push({ position: authored.getWorldPosition(new Vector3()), source: 'Authored GLB anchor: '+anchor });
    else scene.traverseVisible(object => {
      if (!(object instanceof Mesh)) return;
      const target = new Vector3(...expected as [number,number,number]);
      if (object instanceof InstancedMesh) {
        const matrix = new Matrix4();
        for (let i=0;i<object.count;i++) {
          object.getMatrixAt(i,matrix); matrix.premultiply(object.matrixWorld);
          const position = new Vector3().setFromMatrixPosition(matrix);
          if (position.distanceTo(target)<.00001) matches.push({ position, source: `Instance ${i} / ${object.userData.sourceCollections?.[i]}` });
        }
      } else {
        const position=object.getWorldPosition(new Vector3());
        if(position.distanceTo(target)<.00001)matches.push({position,source:object.name||object.userData.sourceCollection});
      }
    });
    if(matches.length!==1)throw new Error(`Expected one actual ${name}, found ${matches.length}`);
    const {position,source}=matches[0], ndc=position.clone().project(camera);
    return {name,world:position.toArray(),pixel:[(ndc.x+1)*renderer.domElement.width/2,(1-ndc.y)*renderer.domElement.height/2],source};
  });
  let originalVisible=0;
  scene.traverseVisible(object=>{
    if(object instanceof InstancedMesh) originalVisible+=(object.userData.sourceCollections as string[]|undefined)?.filter(x=>x==='Fireplace').length??0;
    else if(object instanceof Mesh && object.userData.sourceCollection==='Fireplace')originalVisible++;
  });
  return {landmarks,originalVisible,resources:modelMetrics(scene),resolution:[renderer.domElement.width,renderer.domElement.height]};
}
