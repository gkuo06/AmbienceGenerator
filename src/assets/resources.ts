import { InstancedMesh, Line, Material, Mesh, Points, SkinnedMesh, Sprite, Texture, type Object3D } from 'three';

type Disposable = { dispose(): void };

// Own shared graphics resources exactly once, even across multiple glTF scenes.
export class Resources {
  private items = new Set<Disposable>();
  private bitmaps = new Set<ImageBitmap>();

  add(item: Disposable) {
    if (this.items.has(item)) return;
    this.items.add(item);
    if (item instanceof Material) {
      for (const value of Object.values(item)) if (value instanceof Texture) this.add(value);
    }
    if (item instanceof Texture && typeof ImageBitmap !== 'undefined' && item.image instanceof ImageBitmap) {
      this.bitmaps.add(item.image);
    }
  }

  collect(root: Object3D, instanceOnly = false) {
    root.traverse(node => {
      if (node instanceof InstancedMesh) this.add(node);
      if (node instanceof SkinnedMesh) this.add(node.skeleton);
      if (instanceOnly) return;
      if (node instanceof Mesh || node instanceof Points || node instanceof Line || node instanceof Sprite) {
        this.add(node.geometry);
        for (const mat of Array.isArray(node.material) ? node.material : [node.material]) this.add(mat);
      }
    });
  }

  release(item: Disposable) {
    if (this.items.delete(item)) item.dispose();
  }

  dispose() {
    this.items.forEach(item => item.dispose());
    this.bitmaps.forEach(bitmap => bitmap.close());
    this.items.clear();
    this.bitmaps.clear();
  }
}
