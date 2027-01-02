# Phase 2B.1 — Blender interoperability

This directory contains development tools for exporting the existing café, constructing a Blender master, importing the five seated cameras, rendering Camera D and checking alignment. It does not supply browser runtime assets. The original procedural constructors, room dimensions, seat poses and public controls remain the source of truth. No art pass is included.

## West counter · Phase 2B.3G.1

[Working copy and camera replay](phase2b3g1/README.md) · [Provenance](phase2b3g1/provenance.json) · [Release](../PHASE2B3G1.md)

The approved 3C scene remains the reference for the service counter. The protected G.1 file isolates the walnut and croissant study. Generate any later edition in a fresh directory. The public GLB contains only the reduced scan. The remaining service geometry is assembled from indexed profiles in the browser. The interactive release and archival Cycles renders are separate.

## Browser runtime · Phase 2B.3F

[Runtime guide](../PHASE2B3F.md) · [Private Windows benchmark](phase2b3f/README.md) · [Entry assets](../public/assets/hearth/phase2b3f/v1/edition.json)

This pass creates browser derivatives from a measured 3E entrance and existing maps. The 3E r2 Blender reference, authored geometry, cameras, receivers and reconstruction inputs stay unchanged.

## Fireside study · Phase 2B.3E

The [edition recipe](phase2b3e/README.md) preserves the 3C master and adds an inset-lamp reference. Its two sets of Cycles views use live browser matrices. The runtime foreground and corrected fuel stack are independent derivatives. Use the [manifest](../artifacts/phase2b3e/release.json) to verify protected sources and Git assets separately.

## Shared surfaces and support checks · Phase 2B.3D.1

The [versioned conversion and validation tools](phase2b3d1/README.md) reuse the corrected 3D pair. A new low-detail bay comes from the adjacent 3C collection. The left chair shares the right chair's geometry. No artist master is written. See the [release and testing record](../PHASE2B3D1.md).

## Localized browser transfer · Phase 2B.3D

[Hearth study v2](phase2b3d/README.md) derives a single chair and adjacent equipped bookcase directly from the protected 3C edition. Its Blender working copy, optional browser GLB and bake are separate from this baseline import. The 2B.1 regeneration commands do not own those outputs. [Comparison and limits](../PHASE2B3D.md).

## Commands

Run from the repository root with the installed Node dependencies and Playwright Chromium. `npm.cmd` works in PowerShell when its script execution policy blocks `npm`.

```powershell
npm.cmd run blender:probe
npm.cmd run blender:export
npm.cmd run blender:build
npm.cmd run blender:cameras
npm.cmd run blender:render
npm.cmd run blender:verify
```

`npm.cmd run blender:pipeline` runs probe → export → build → render → verify in order. `blender:build` already imports the cameras; the separate `blender:cameras` command refreshes them in an existing master. Render and verify require a completed build. Verify also creates image overlays, so it follows render.

The exporter starts its own temporary Vite server on an available loopback port and an isolated headless Chromium instance, then closes both. It needs no running app preview. It serves `blender/export.html` in development mode. The ordinary production page has no scene-export API or additional controls.

Blender discovery checks `BLENDER_PATH`, PATH, standard Windows Blender Foundation directories and the standard macOS application path. To choose a specific installation:

```powershell
$env:BLENDER_PATH = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
npm.cmd run blender:probe
```

Blender runs with `--background --factory-startup --python-exit-code 1`. The pipeline gives it repository-local config and extension-cache directories and does not save user preferences. A failing importer or verification exits nonzero. The Blender Python script also works directly:

```powershell
& $env:BLENDER_PATH --background --factory-startup --python-exit-code 1 --python blender/scene.py -- build --root $PWD.Path
```

The full pipeline regenerates its own outputs. Copy a manually edited master to `blender/source-assets/` before rebuilding. `source-assets/` is ignored by Git; keep an appropriate separate backup for authored work.

## Generated files

| Location | Contents |
| --- | --- |
| `blender/generated/cafe.glb` | Ordinary glTF mesh nodes, shared geometry, material/color variants, embedded textures and punctual lights |
| `blender/generated/manifest.json` | Source matrices, bounds, collection labels, instance indices, collider data, exclusions and bound landmark objects |
| `blender/generated/cameras.json` | Five cameras at 1440 × 900 using the existing camera-export function |
| `blender/generated/cameras-{width}x{height}.json` | Camera records for each tested aspect ratio |
| `blender/generated/winter-cafe-master.blend` | Packed, editable Blender scene; Camera D active at 1440 × 900 |
| `artifacts/phase2b1/three-D-*.png` | Fresh WebGL-only source images, motion frozen |
| `artifacts/phase2b1/blender-D-*.png` | Eevee reference renders of the imported original geometry |
| `artifacts/phase2b1/overlay-D-*.png` | 50/50 image overlays with independently projected landmark markers |
| `artifacts/phase2b1/*.json` | Installation, export, geometry, camera and render evidence |
| `artifacts/phase2b1/browser/` | Browser regression results captured separately from Phase 1 evidence |

`generated/`, `source-assets/`, Python caches and Blender-local configuration are excluded from Git. Neither these folders nor the exporter HTML/TypeScript/Python files are reachable from the production entry's dependency graph. Vite's normal build still emits only the app, Three.js, lazy asset loaders, Basis decoders and favicon. Do not put Blender source files in `public/` or import them from `src/main.ts`.

## Geometry and material transfer

The exporter calls the same `createWorld` used by the application, with optional semantic metadata enabled. `Builder.collection` records per-instance labels while leaving batching keyed by geometry and material. With metadata disabled, it immediately executes the original construction callbacks and records no labels. The unit tests check identical instance transforms, colors and colliders with the feature on and off. A browser regression compares the actual seated production Camera D capture against the isolated exporter image.

Every visible static mesh is exported in world space. Each `InstancedMesh` instance becomes an ordinary mesh node using `matrixWorld × instanceMatrix`. Geometry buffers remain shared. Instance colors multiply the source material's linear color and use cached material variants; colored books are preserved without relying on Blender support for GPU-instancing extensions. Original normals, UVs, canvas textures, texture transforms, material slots and compatible PBR/unlit properties follow the glTF exporter. The road's Lambert material is represented by a rough Standard material.

The master contains Architecture, Fireplace, Furniture, Bookshelves, Mezzanine, Lighting, Exterior and Decorations collections, plus Cameras. Labels come from the construction scopes, not a spatial guess made after import. All 79 colliders stay as data in the manifest; they are never made into scene meshes. The geometry checker compares every imported object's world transform and bounds with its exported source and also checks collection membership, mesh count and triangle count. Its maximum tolerated bound difference is 0.0002 m.

Blender constructs shader nodes for supported glTF material properties. The format's material conventions and importer behavior are described in the [Blender glTF manual](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html). Geometry alignment is checked independently of shading.

## Coordinates and camera contract

Source units are metres, Y up, north −Z. Blender units remain metres with Z up. The conversion is:

```text
(x, y, z)Three → (x, −z, y)Blender

C = [1  0  0  0]
    [0  0 −1  0]
    [0  1  0  0]
    [0  0  0  1]
```

Blender's glTF importer applies this once to geometry, including mesh vertices and object transforms. The script does not rotate the imported collection or add a conversion parent. Imported mesh transforms are checked against `C × M × inverse(C)` because the importer also converts their local vertex axes.

Camera JSON is separate from the GLB. Both applications use camera-local −Z forward and +Y up, so the Blender camera matrix is `C × exportedWorldMatrix`. The script does not derive a second rotation from the target, walking yaw/pitch or a Blender tracking constraint. Re-importing cameras overwrites the pose from the original JSON each time.

The existing `exportCameras` function supplies the world and projection matrices, clips, drawing-buffer resolution and source revision. Matrices are column-major. The importer uses a **24 mm vertical sensor**, `sensor_fit = VERTICAL`, and focal length `24 × projectionMatrix[5] / 2`. This evaluates to **18.130022 mm** for the current 67° vertical FOV. Near and far distances are recovered from the projection matrix and checked against the metadata. The evaluated Blender projection matrix is checked against the exported matrix as a separate assertion. Shifted/skew or non-perspective matrices fail explicitly rather than producing an approximate match. See the [Blender Camera API](https://docs.blender.org/api/current/bpy.types.Camera.html) for sensor-fit and clipping properties.

The reference profiles are 1440 × 900, 1920 × 1080 and 2560 × 1080. They use square pixels and 100% render resolution. The development capture explicitly requests these drawing-buffer sizes at 1×; it bypasses the application's viewport-dependent render-scale ceiling, without changing the public quality controls. Vertical framing stays fixed while horizontal coverage increases.

The four points in `landmarks.json` come from the supplied Phase 2A audit. Export requires each point to match exactly one source mesh origin. Verification projects the corresponding **actual imported object** with Blender's `world_to_camera_view` and compares it with Three.js's projection. Coordinates have their origin at the upper-left. It reports both the exact floating-point difference and the difference from the supplied rounded pixel coordinates at 1440 × 900. Every landmark must remain in frame and within two pixels. The overlay uses cyan circles for Three.js and magenta crosses for Blender; its labels are measurements, not image-derived feature detections.

## Rendering limitations

The reference render uses the original supported lights with Blender's glTF **Unitless / COMPAT** convention: sun strength `I`, point-light power `4πI`. This is a fixed interoperability conversion; light positions, colors and relative intensities are not tuned. Source light shadow flags are retained. Blender's World background has zero illumination, Standard view transform, exposure 0 and gamma 1. These settings deliberately expose the transferred rig. The Three.js reference retains ACES filmic tone mapping and exposure 1.12. Color/illumination agreement is not the two-pixel acceptance test.

These effects have no direct equivalent in this transfer:

- Nine animated GLSL flame planes are omitted. Logs, embers, firebox geometry and the frozen fire point light transfer.
- The 1,800 camera-sized snow particles and eight additive lamp-halo sprites are omitted. Snowbanks, street geometry, lamps and trees transfer.
- Hemisphere sky/ground fill, the generated PMREM reflection environment and fog are omitted.
- Three.js shadow filtering, light range falloff, additive blending, depth-write/polygon-offset behavior and tone mapping do not map exactly to Eevee. Transparent glass and contact-shadow planes retain their supported material properties but can shade differently.
- Animation, baked GI, new PBR source assets and artistic material work are outside this milestone.

The result is an alignment/reference master. Future artistic work should begin on a copy, preserving this baseline. Keep collision shapes authored separately when eventually bringing revised models back through `AssetLibrary`.

## Regression checks

```powershell
npm.cmd test
npm.cmd run build
npm.cmd run preview
# In another terminal; preserve the earlier audit files:
$env:CAFE_TEST_OUTPUT = 'artifacts/phase2b1/browser'
npm.cmd run test:browser
npm.cmd run blender:verify
```

The additional production browser test needs the reference image in `artifacts/phase2b1/`; regenerate it with `blender:export` after intentional visual changes. The ordinary preview remains http://127.0.0.1:4173/. Benchmarks from Phase 2A are preserved, not rerun into their archived paths.

See [the technical results](../artifacts/phase2b1/REPORT.md) for the actual installation, measured errors, test outcomes and known limitations of this run.
