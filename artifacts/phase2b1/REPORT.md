# Phase 2B.1 — interoperability results

Completed locally on 29 December 2026, Pacific time, from scene revision `winter-cafe/105c306-rail1` and repository base `2d61909`. The live café geometry, dimensions, lighting values, furniture, seat poses, navigation and public UI are unchanged. Phase 2B.2 artistic work has not begun.

## Deliverables

| Resolution | Three.js source | Blender reference | Alignment overlay |
| --- | --- | --- | --- |
| 1440 × 900 | [PNG](three-D-1440x900.png) | [PNG](blender-D-1440x900.png) | [PNG](overlay-D-1440x900.png) |
| 1920 × 1080 | [PNG](three-D-1920x1080.png) | [PNG](blender-D-1920x1080.png) | [PNG](overlay-D-1920x1080.png) |
| 2560 × 1080 | [PNG](three-D-2560x1080.png) | [PNG](blender-D-2560x1080.png) | [PNG](overlay-D-2560x1080.png) |

The local [packed master](../../blender/generated/winter-cafe-master.blend), [GLB](../../blender/generated/cafe.glb), [manifest](../../blender/generated/manifest.json) and [five-camera export](../../blender/generated/cameras.json) are generated files, excluded from Git and the browser bundle. Regenerate them with `npm.cmd run blender:pipeline`. The [pipeline guide](../../blender/README.md) documents all individual commands and file ownership.

The Three.js images are fresh, UI-free captures from the original source constructors at reduced motion. They include the previously completed stair handrail fix. The earlier Phase 2A reference images and camera records were preserved.

## Installation and execution

| Item | Observed result |
| --- | --- |
| Executable | `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` |
| Blender | 5.3.1, build `6dba84d904e6` |
| Python | Blender's bundled Python 3.13.13 |
| Host | Windows 11 |
| Cycles device discovery | Intel Core Ultra 9 185H CPU; Intel Arc Graphics through oneAPI |
| Reference renderer | Eevee, background mode |
| Source browser | Chromium 161.0.8219.4, ANGLE Direct3D 11, Intel Arc Graphics |

Background Python, GLB import, `.blend` save/load, camera refresh, three renders and independent verification all completed. Camera configurations were re-imported into the saved master and verification passed again, with identical projected values. [Installation evidence](blender-installation.json) records the executable and detected devices. Cycles device enumeration is not a Cycles render benchmark. The previous RTX 3060 Ti results concern a different machine.

Blender reported unavailable OptiX/HIP backends during discovery; CPU and oneAPI devices remained available. Restricted-environment font-cache warnings did not prevent overlay creation, and a Blender temporary-file cleanup warning did not prevent the three PNGs or successful exit. All output images were inspected. Vite required execution outside the filesystem sandbox because its configuration scanner attempted to read a restricted parent directory; the subsequent build and localhost preview succeeded.

## Geometry preservation

The export contains **10,216 ordinary mesh nodes**, **228,685 triangles**, embedded canvas textures and the supported punctual lights. GPU instances become ordinary nodes with shared geometry and material/color variants, preserving each placement and tint. This removes dependence on GPU-instancing extension support in Blender. The GLB is **7,150,944 bytes**; the packed master is approximately **5.19 MB**.

| Blender collection | Mesh objects |
| --- | ---: |
| Architecture | 621 |
| Fireplace | 27 |
| Furniture | 611 |
| Bookshelves | 3,620 |
| Mezzanine | 134 |
| Lighting | 39 |
| Exterior | 5,121 |
| Decorations | 43 |

Five camera objects occupy the additional Cameras collection. Lighting also contains the imported light objects. All **79 collision records** were excluded from visible export geometry.

Every imported mesh was checked against its source matrix, world-space bounds, collection and triangle count. Maximum transform-element difference was **0.000000759**; maximum bounds difference was **0.000001982 m**. There were no missing or unexpected meshes and no triangle-count mismatch. The bounds tolerance was 0.0002 m. See [geometry.json](geometry.json) and [export.json](export.json).

Only metadata scopes were added to the original construction code. Global instancing remains unchanged in the browser. A unit regression checks that tagged and ordinary construction produce identical instance matrices, colors and collision data. A production browser regression checks the actual seated D image against the separate exporter image and compares all colliders with the prior saved snapshot.

## Camera D alignment

The camera is reconstructed from the actual exported world and projection matrices. Its Three.js position remains `(-1.73, 1.14, -3.45)` m and its target remains `(0.55, 1.04, -5.34)`. The Blender position is `(-1.73, 3.45, 1.14)` m after `(x, y, z) → (x, -z, y)`. Geometry conversion belongs to the glTF importer; the camera JSON receives that conversion once, separately.

The Blender camera uses a **24 mm vertical sensor**, **18.130022 mm lens**, **67° vertical FOV**, square pixels and **0.055–90 m** clipping. Focal length comes from the projection matrix rather than a rounded hand-entered lens. The largest element difference between Blender's evaluated projection and the source matrix was **0.0000001192**.

At **1440 × 900**, all pixel coordinates use the upper-left origin:

| Landmark | Supplied reference | Blender projection | Error vs supplied reference |
| --- | --- | --- | ---: |
| Sign center | (573, 87) | (572.5148, 87.2599) | 0.5504 px |
| Left brass finial | (441, 691) | (440.5715, 691.3181) | 0.5337 px |
| Right brass finial | (785, 583) | (785.0266, 583.3760) | 0.3769 px |
| Coffee surface | (896, 618) | (896.0183, 618.1611) | 0.1621 px |

**Every landmark meets the two-pixel target.** The supplied coordinates are rounded. The independent comparison against exact Three.js projections gives these maximum Euclidean errors:

| Resolution | Maximum error | Landmark visibility |
| --- | ---: | --- |
| 1440 × 900 | 0.000093 px | All four inside frame |
| 1920 × 1080 | 0.000132 px | All four inside frame |
| 2560 × 1080 | 0.000110 px | All four inside frame |

The numbers are geometric projection measurements from the imported landmark objects, not feature matching inferred from image colors. Blender's projection is evaluated independently of Three.js. The overlays blend the images 50/50 and draw cyan source circles and magenta Blender crosses at those locations. See [alignment.json](alignment.json) for full precision and [source landmark records](three-landmarks-1440x900.json).

Visual inspection found matching fireplace, shelf, table and stair silhouettes in the 1440 × 900 overlay. The ultrawide view reveals more of the side bookshelves and the opposite armchair while preserving vertical framing. All four landmarks remain visible in the 16:9 and ultrawide profiles; no camera shift, doubled conversion or additional landmark clipping was observed. Existing edge crops of the wider environment remain part of the original composition.

## Rendering differences and scope

This is the original geometry rendered in Eevee with the transferable material/light data. The importer uses Blender's unitless glTF compatibility convention: original sun intensity, and point power equal to `4π × source intensity`. No positions, light colors or relative source intensities were adjusted artistically. [Render settings](render-settings.json) record the chosen convention and display transform.

The nine custom GLSL flame planes, 1,800 snow particles and eight additive lamp-halo sprites are excluded and recorded in the export manifest. Logs, embers, snowbanks, trees, streets and lamp geometry remain. Hemisphere illumination, the generated PMREM environment/reflections and fog do not transfer. Three.js shadow filters, light-range falloff, transparency/depth behavior and ACES display mapping differ from Eevee's Standard view. Consequently the Blender reference is darker and more orange, and contains the original firewood without animated flames. These differences are documented renderer limitations; they do not indicate geometry or camera displacement.

The phase adds no replacement assets, artistic material pass, GI baking, video, audio, backend or deployment. Blender development files and high-resolution source assets remain outside `public/` and the production dependency graph. The production build contains no `GLTFExporter`, `__blender`, Blender HTML or master file.

## Application verification

| Check | Result |
| --- | --- |
| Strict TypeScript | Passed |
| Vite production build | Passed, 40 modules; app and Three.js initial JS about 658.48 kB / 177.74 kB gzip |
| Unit tests | **16 passed**, including two export-metadata regressions |
| Chromium browser suite | **16 passed**, 96.8 seconds, zero skipped/flaky/failed tests |
| Production/exporter D image comparison | Passed the existing image-comparison bounds |
| Collision data | All 79 shapes equal to the saved baseline |
| Navigation and seat circuit | A → B → E → C → D passed; F tested separately |
| Application errors during circuit | None |
| Browser draw counters on standing return at D | 88 calls / 225,752 triangles, unchanged from the recorded prior circuit |
| Camera re-import | Saved successfully; all three profiles passed verification again |
| Blender geometry/projection checks | Passed |

New [browser results](browser/reports/browser-results.json), [circuit report](browser/reports/runtime-report.json) and screenshots are stored under this phase rather than overwriting the earlier evidence. The production preview was left available at **http://127.0.0.1:4173/**. Restart with `npm.cmd run preview` from the repository root; rebuild first after implementation changes.

No extended performance benchmark was run for this milestone. A passing regression suite on the current Intel Arc machine does not establish a new frame-time budget for an art overhaul.

## Next steps

1. Preserve this generated alignment baseline and copy the master into an authored working location before Phase 2B.2; rebuilding the pipeline replaces the generated master.
2. Begin the separately authorized fireplace reconstruction in that copy. Preserve D's camera matrix, opening, collision footprint and the four landmark anchors.
3. Validate any revised asset in the existing Three.js asset library with physical texture scale, material color-space rules and independent colliders. Recheck the three aspect ratios and runtime performance when real asset replacements are introduced.

The repeatable commands and conversion details are in [blender/README.md](../../blender/README.md). The source brief in `WinterCafe/AGENTS.md` and all pre-existing reference assets remain intact.
