# Phase 2B.2 - authored limestone fireplace

This milestone reconstructs only the fireplace. The approved room, Camera D and collision shapes remain fixed. Scripts and authored work use separate paths from Phase 2B.1.

## Ownership and preservation

- `blender/baselines/phase2b1/` holds a byte-for-byte archive of the verified GLB, manifest, camera JSON and original master.
- `artifacts/phase2b2/baseline-preservation.json` records SHA-256 checksums for that copy, the original generated files, Phase 2A/2B.1 evidence and the earlier audits. `node blender/phase2b2/preserve.mjs` verifies them without overwriting an existing archive.
- `blender/authored/phase2b2/` contains the new high-detail Blender scene, procedural material sources and baking intermediates. Phase 2B.1 commands cannot write there.
- `public/assets/fireplace/` contains the optimized browser asset and its attribution notice. Source `.blend` files and high-resolution source textures never belong in `public/`.
- `artifacts/phase2b2/` is the evidence directory for previews, final references, browser captures, alignment, tests and performance. Earlier evidence is preserved.

Authored and baseline binary directories are ignored by Git. Keep a separate backup of artistic work. Re-running the explicit Phase 2B.2 authoring command regenerates its scripted master; preserve manual edits under another filename first.

## Material sources

All geometry is authored for this project. Limestone combines sediment, pores and calcite details; firebrick uses clay aggregate and spatial soot tints; end grain, char, ash, mortar, aged iron and brass use editable node graphs. Split timber and bark incorporate Rob Tuytel's [Rough Wood](https://polyhaven.com/a/rough_wood) and [Bark Brown 01](https://polyhaven.com/a/bark_brown_01), both under [Poly Haven's CC0 license](https://polyhaven.com/license). The eight downloaded 2K maps, URLs, sizes and SHA-256 checksums are recorded in `artifacts/phase2b2/external-sources.json`. Source images are packed into the authored `.blend` and kept outside `public/`. The timber patterns are rescaled to the log's 0.65 m UV tile and heat-darkened; they are not an exact botanical species scan.

`download-sources.ps1` downloads and checks the original files. It requires network access only during development. The application loads one local GLB with embedded textures and makes no requests to Poly Haven.

Technical references: [Cycles GPU rendering](https://docs.blender.org/manual/en/5.1/render/cycles/gpu_rendering.html), [Cycles texture baking](https://docs.blender.org/manual/en/latest/render/cycles/baking.html). Device availability is checked by actual rendering, not enumeration alone.

## Repeatable commands

Run from the repository root with Blender 5.3.1 and the existing Node dependencies. Set `BLENDER_PATH` if the executable is elsewhere.

```powershell
npm.cmd run fireplace:preserve
npm.cmd run fireplace:devices
powershell -NoProfile -File blender/phase2b2/download-sources.ps1
npm.cmd run fireplace:author
npm.cmd run fireplace:bake
npm.cmd run fireplace:export
npm.cmd run fireplace:verify
npm.cmd run fireplace:render -- --view D --width 1440 --height 900 --scale 50 --samples 64 --name preview-D
npm.cmd run fireplace:final
npm.cmd run build
# In a separate terminal, if the existing preview is not running:
npm.cmd run preview
# Against the production preview:
npm.cmd run fireplace:capture
node blender/phase2b2/compare.mjs
$env:CAFE_TEST_OUTPUT='artifacts/phase2b2/browser'
npm.cmd test
npm.cmd run test:browser
npm.cmd run fireplace:benchmark
# Supplementary tail profiling and repeated interaction recovery:
node blender/phase2b2/diagnose.mjs
node blender/phase2b2/recovery.mjs
```

Device benchmarks are cached under `artifacts/phase2b2/devices/`. Archive that directory before benchmarking changed hardware. CUDA on the RTX 4080 Laptop GPU was fastest in the measured warm reference: 2.196 s, versus OptiX 2.430 s, oneAPI 3.107 s and CPU 4.298 s. These are two-run 480 x 300 / 16-sample comparisons, not a general GPU ranking. The browser chooses its own WebGL device; its hardware is recorded separately with each benchmark.

## Asset and camera contracts

The authored fireplace contains 413 mesh objects and 49,876 triangles before simplification. The hearth remains 3.15 x 0.96 m and 0.21 m high. The firebox has a 1.96 m opening and a back face at Z = -5.875 m. The sign stays at its original position. Both brass finial mesh origins remain at (+/-0.82, 0.43, -5.18). Original geometry remains hidden in `Reference_OriginalFireplace`; unrelated collections remain in their approved positions.

Camera D and A use actual exported matrices. The sole source-to-Blender conversion is `(x, y, z) -> (x, -z, y)`. Camera matrices use `C * M`; the glTF exporter performs the reverse conversion once. There is no runtime rotation or scale correction. Camera D uses a vertical 24 mm sensor, 18.130022 mm lens, 67-degree vertical FOV, 0.055 / 90 m clipping and its preserved pose. Wide references change only aspect ratio. `verify.py` checks stored cameras before rebuilding alternate projections, actual mesh landmark origins and reimported GLB anchors.

`export.py` copies only `Authored_Fireplace`, simplifies its geometry, creates physical tiling UV0 plus an unwrapped UV1 and bakes 0.18 m local contact occlusion. The isolated export scene excludes all other scene data before glTF serialization. `optimize.mjs` rejects extra meshes or out-of-bounds geometry, shares one UV1 occlusion map, preserves vertex tints and packs 256-1024 pixel browser textures. High-quality JPEG is used for runtime color/data maps, including normal maps; lossless source bakes remain in the authoring directory. This is a deliberate download-size tradeoff, not GPU-compressed KTX2. A shared image may have multiple Three.js texture objects for different UV channels; memory estimates deduplicate matching image/upload state and exclude driver overhead and shadow targets.

The runtime GLB contains 25,798 triangles and 11 material primitives. `AssetLibrary` owns loading, cache reuse and disposal. Replacement compacts only labelled Fireplace instances inside the existing global batches, hides 26 original visible meshes, keeps the sign and all 79 independent colliders, and preserves the existing animated fire shader. The original geometry stays available until a validated asset has loaded and remains the fallback after any load failure. `?test=1&fireplace=original` selects the original for matched benchmarks. It is a local development override, not a production UI option.

## Lighting, evidence and limits

The Cycles study uses shadowed sources inside the cavity, soft reflected fill, a restrained cool edge, indirect bounces, AgX and a stationary procedural volume flame study. It has no fluid simulation or animated cache. The runtime keeps the existing shader flame animation and uses a stationary cached point-light shadow inside the firebox. Battery quality disables shadow maps. Static emissive ember textures remain visible in both renderers.

Final references are `cycles-D-1440x900.png`, `cycles-D-1920x1080.png`, `cycles-Detail-1600x1200.png`, `cycles-A-1440x900.png` and an additional ultrawide D frame in `artifacts/phase2b2/`. Matching Three.js frames, originals, overlays, preview iterations, device timings, alignment JSON, browser results and six one-minute performance runs live beside them. See [the milestone record](../../PHASE2B2.md) and [the evidence report](../../artifacts/phase2b2/REPORT.md) for measured results.

Cycles and WebGL are not lighting-equivalent. Cycles has indirect illumination and the separate stationary flame study; WebGL uses the existing room lighting, environment map, local AO and simplified animated flames. Fireplace detail is authored; surrounding furniture, books and room materials remain procedural. High-quality stills expose those remaining limitations. No furniture reconstruction, whole-room art pass, music, video or additional world is included.

The authoring scene is editable and retained separately from the optimized file. Avoid saving manual work over the scripted master before re-running `fireplace:author`; save a named artistic revision first. Back up ignored `.blend` files and source images independently of Git.

The technical report is generated by `node blender/phase2b2/report.mjs` after the evidence and reviewed `performance/assessment.json` exist. `audit.py` creates the eight-page PDF beside the earlier audits; `review-audit.py` renders every page and checks text bounds. They require Python with ReportLab, Pillow, pdfplumber and PDFium; temporary dependencies can be installed under `tmp/pdfs/python`. The review uses the installed PDFium renderer. Keep the original audit files unchanged.
