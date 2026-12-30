# Winter Café · Phase 2B.3B authoring and synchronization

[Visual index](../../PHASE2B3B.md) · [Audit](../../output/pdf/Winter-Cafe-Technical-Audit-Phase-2B.3B.pdf) · [Asset manifest v1](../../artifacts/phase2b3b/asset-manifest.v1.json) · [Verification](../../artifacts/phase2b3b/master-check.json)

Open [Winter-Cafe-2B3B.blend](../authored/phase2b3b/Winter-Cafe-2B3B.blend) in Blender 5.3.1. Camera A opens at 1920 × 1080. Select Camera_D at 1440 × 900 or Camera_C at 1600 × 1000. Keep vertical sensor fit. The six extra cameras start with `Study`. Save artistic changes under a new filename.

## Move the project to another computer

1. Back up the [3B handoff ZIP](../authored/phase2b3b/Winter-Cafe-2B3B-handoff.zip) and keep its [digest](../../artifacts/phase2b3b/handoff.json) separately. The archive includes both packed editions, the earlier reconstruction, maps, glTF input and sidecars, camera exports, scripts, audit, comparisons, evidence and guide. It excludes the earlier ZIP and the new ZIP’s own receipt.
2. Check the SHA-256 with `Get-FileHash -Algorithm SHA256 -LiteralPath Winter-Cafe-2B3B-handoff.zip`. Extract into an empty folder, preserving the relative directories including `.local`. Opening the packed 3B scene needs only Blender. The included folder is also a standalone offline authoring root. A checkout is needed to run the separate browser app.
3. Use the checks below before copying into a working tree. Keep authored changes in a new revision. Avoid unpacking a delivery over local edits. Git alone cannot restore either packed master. The original photograph or illustration in chat serves as an artistic reference only and is absent from the archive.

### Git exclusions that matter

| Path | Retention |
| --- | --- |
| `blender/authored/phase2b3a/Winter-Cafe-2B3A.blend` | Required input for all new scene generation. Preserve the approved bytes. |
| `blender/authored/phase2b3a/recovered-2B2.blend` | Reconstruction used in the source check. The original 2B.1 and 2B.2 ignored masters were absent. This reconstruction is sufficient for the approved 3A lineage. |
| `blender/authored/phase2b3a/Winter-Cafe-2B3A-handoff.zip` | Keep as the prior independent archive. Preflight tests it if present. The 3B archive already includes the required inputs. |
| `blender/source-assets/phase2b3a/` | All six wood and plaster maps and two print files. |
| `.local/recover/blender/authored/phase2b2/sources/` | All eight historic bark and split-timber maps. The manifest locks these paths for the provenance check. |
| `blender/source-assets/phase2b3b/` | All twelve files, including the three wool maps, glTF, binary, three croissant maps under `textures/`, three letterpress plates and the woven rug image. Keep the hierarchy. |
| `blender/authored/phase2b3b/` | The packed master, ZIP and any manual revisions. Future manual work requires its own backup. |
| Other ignored files | Blender safety copies, Python dependencies, OptiX caches, isolated test builds and temporary proofs can be regenerated. Keep any historical originals under `blender/baselines/`, `blender/authored/phase2b2/` or custom `blender/source-assets/` if found on another workstation. They are outside the 3B build. |

The manifest lists individual filenames, SHA-256 values, source URLs and credits. The [build record](../../artifacts/phase2b3b/build.json) holds the saved master digest. The ZIP and the master live on this workstation until independently copied to another device.

## Reproduce locally

Use PowerShell from the extracted root. Adapt the two executable paths to the installation. The Blender scripts use bundled modules. The plain Python check uses Python 3.11 or newer. No network access, accounts, external fonts or Blender add-ons are required for scene generation with the delivered inputs.

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
$python = 'C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe'
& $python blender/phase2b3b/transfer.py check
& $blender -b --factory-startup --python-exit-code 1 -P blender/phase2b3b/preflight.py
& $blender -b --factory-startup --python-exit-code 1 -P blender/phase2b3b/verify.py
```

Build under an unused alphanumeric copy name. `final none` builds and packs without rendering. Omit `none` to render all nine frames during construction. `render` reopens the specified packed edition for selected views. `preview` generates fresh reduced-size studies directly from 3A. Set `CAFE_DEVICE` to `CPU` for a CPU run. Otherwise the script looks for OptiX, CUDA, HIP, Metal and oneAPI before falling back to CPU.

```powershell
$env:CAFE_3B_COPY = 'Study01'
& $blender -b -t 8 --factory-startup --python-exit-code 1 -P blender/phase2b3b/studio.py -- final none
& $blender -b --factory-startup --python-exit-code 1 -P blender/phase2b3b/verify.py
& $blender -b -t 8 --factory-startup --python-exit-code 1 -P blender/phase2b3b/studio.py -- render A D C
Remove-Item Env:CAFE_3B_COPY
```

Find the copy in `blender/authored/phase2b3b/Study01/`. The build refuses to replace an existing master. Renders written by `render` and `preview` go in the matching subdirectory of the edition, away from the audit evidence. Available views are A, D, C, Lounge, Library, Bentwood, Folio, Reading and Cafe. The v1 through v4 evidence preserves earlier artistic iterations. The checked-in generation scripts reproduce the final design.

### Independent verification and recovery

- `transfer.py isolated` copies a clean set of inputs into a new `.local/3b-isolated/` directory. From that root run `studio.py -- final none` and `verify.py` with Blender as above, with the copy variable unset. Return to the primary root and run `transfer.py compare` to compare the two reopen records. The [recorded rebuild](../../artifacts/phase2b3b/rebuild-check.json) matched 25 fields. Serialized Blender bytes can differ. The mesh digest includes positions, normals’ source topology, UVs, material slots and placements. It does not prove pixel equality on a different GPU.
- `transfer.py fetch` can recover missing new Poly Haven inputs from pinned HTTPS URLs. It validates SHA-256 before writing and never replaces existing files. Restore the older assets from backup. The previous [3A recovery guide](../phase2b3a/README.md) is for historic reconstruction in a separate workspace. Recreating a scene from scratch may change its file hash.
- `letterpress.py` and `weaver.py` document the original typography and rug generation. Keep the pinned output files from the archive for a normal build. Regenerating maps in a scratch copy can vary across font renderers or image libraries. Record any intentional input revision in a new manifest.
- For recalculating the evidence in a separate copy, run `compare.py` and `audit.py` with Python and ReportLab 5.2.0, Pillow 13.0.0 and pypdfium2 5.16.1. The rug generator uses NumPy 2.3.4. The optional audit uses Georgia and Segoe on Windows with PDF standard font fallbacks. Package with `transfer.py package` in a release workspace with an unused archive filename. It verifies each archived member against disk and writes a separate receipt. The audit and comparison commands refresh the delivery paths.

## Asset choices

- [Wool Boucle](https://polyhaven.com/a/wool_boucle) by colormass and Rico Cilliers supplies color, roughness and OpenGL normals. The shader quiets the contrast and uses a smaller check to suit the armchairs. [Croissant](https://polyhaven.com/a/croissant) by Dario Barresi and Greg Zaal supplies a scanned 2K glTF model, color, normal and packed data channels. Both are [Poly Haven CC0 assets](https://polyhaven.com/license) with voluntary credit. The source data and modified scene travel together.
- Also considered [ambientCG Fabric 019](https://ambientcg.com/view?id=Fabric019), the [Poly Haven Victorian chair](https://polyhaven.com/a/ArmChair_01), [potted foliage](https://polyhaven.com/a/potted_plant_02) and a [BlenderKit sculptural armchair](https://www.blendkit.com/asset-gallery-detail/ec21e4fd-3257-4d9f-bf29-8ad8aa90a9bf/). The [royalty-free chair license](https://www.blenderkit.com/docs/licenses/) was a poor fit for a portable source collection. The custom shells retain the exact seating anchors, tapered legs and free access to the original geometry. Only the two new Poly Haven assets were acquired.
- The inherited [material records](../../artifacts/phase2b3a/sources.json) and [prints](../../artifacts/phase2b3a/prints.json) cover 14 prior CC0 maps and two Art Institute of Chicago public-domain Monet images. No paid assets or external models are referenced at runtime by this offline pass.

## Editing and export

The Outliner collection `3B | The furnished cafe` separates hearth seating, bentwood, tables, each of ten cases, service, foliage, cut flowers and six inspection cameras. The original rug mesh retains its support height with a new surface. Old replacements remain hidden in the copied scene. Export only the selected visible assets. Preserve the source version before simplifying.

Work in metres with Blender Z up. The studio uses the geometry and camera conversion already present in the 3A master. The glTF exporter can convert to Y up once. Bake material graphs and small lettering separately, share binding meshes, keep UV0 for surface detail and reserve unique UV1 for any static lightmaps. Preserve the browser’s independent collision proxies. The authoring geometry is too dense for direct adoption without profiling.
