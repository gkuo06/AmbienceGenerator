# Phase 2B.2 - authored fireplace verification

The authored round trip is verified. Camera, collision, fallback and resource checks pass; frame-time tails remain above the investigation threshold.

## Deliverables

| Deliverable | File |
| --- | --- |
| Preserved original master | [winter-cafe-master.blend](../../blender/baselines/phase2b1/winter-cafe-master.blend) |
| New editable master | [fireplace-authored.blend](../../blender/authored/phase2b2/fireplace-authored.blend) |
| Optimized runtime working file | [fireplace-runtime.blend](../../blender/authored/phase2b2/fireplace-runtime.blend) |
| Browser asset | [fireplace-v1.glb](../../public/assets/fireplace/fireplace-v1.glb) |
| Original Camera D | [Original Three.js](original-D-1440x900.png) |
| Revised Camera D | [Authored Three.js](three-D-1440x900.png) |
| Browser before/after | [Matched comparison](comparison-D-1440x900.png) |
| Cycles 1440 x 900 | [Comparison still](cycles-D-1440x900.png) |
| Cycles 1920 x 1080 | [Cinematic reference](cycles-D-1920x1080.png) |
| Cycles detail | [1600 x 1200 close-up](cycles-Detail-1600x1200.png) |
| Entrance A | [Cycles](cycles-A-1440x900.png) / [Three.js](three-A-1440x900.png) / [original](original-A-1440x900.png) |
| Alignment overlay | [1440 x 900](overlay-D-1440x900.png) / [1920 x 1080](overlay-D-1920x1080.png) / [2560 x 1080](overlay-D-2560x1080.png) |
| Ultrawide reference | [Cycles](cycles-D-2560x1080.png) / [Three.js](three-D-2560x1080.png) |
| Technical audit | [Phase 2B.2 PDF](../../Winter-Cafe-Technical-Audit-Phase-2B.2.pdf) |

Scripts and complete commands are in [the authoring guide](../../blender/phase2b2/README.md). Blender binaries/source maps are deliberately outside the browser bundle and ignored by Git; back them up separately.

## Reconstruction and visual review

The editable fireplace contains 413 mesh objects and 49,876 triangles. It adds coursed limestone, beveled molding and slabs, an actual recessed brick firebox, solid mortar backing, soot, forged iron, brass, five split logs, end checks, growth rings, bark, char, embers and ash. The 3.15 x 0.96 m hearth and existing sign/finial anchors remain fixed. Only fireplace source objects are hidden; all surrounding geometry remains original.

Preview review rejected overly regular procedural wood grain and excessive interior illumination. CC0 photographed bark/timber detail, heat-darkening, stronger soot and lower firelight improved the next preview. A stationary volume flame study replaced flat ribbons in Cycles. Browser inspection then isolated a triangulated shading artifact to pre-decimation brick normals; flat geometric brick-face normals corrected it. The evidence directory retains previews and diagnostic comparisons. Final stills were visually inspected at D, A and the detail view. The room and original runtime flame shader remain visibly simpler than the authored fireplace.

## Materials and device selection

Rob Tuytel's [Bark Brown 01](https://polyhaven.com/a/bark_brown_01) and [Rough Wood](https://polyhaven.com/a/rough_wood) are used under [CC0](https://polyhaven.com/license). Eight downloaded source maps have [recorded URLs, sizes and checksums](external-sources.json). All geometry and the remaining node graphs are original project work. No external runtime service is needed.

Blender 5.3.1 successfully rendered on CPU, Intel Arc/oneAPI, RTX 4080 Laptop/CUDA and RTX 4080 Laptop/OptiX. Two original-scene 480 x 300 / 16-sample renders per backend selected CUDA by the warm result: 2.196 s, versus OptiX 2.430 s, oneAPI 3.107 s and CPU 4.298 s. [Device records](devices/selected.json) include cold times and device identities. This small local comparison is not a general hardware ranking. Final Cycles references use denoising, 0.006 adaptive threshold and 128-256 maximum samples.

## Runtime asset

The isolated GLB contains **25,798 triangles**, 11 material primitives and 34 embedded images. Download size is **4.845 MB**, including **2.652 MB** of encoded images. There are no separate texture downloads. Texture tiles are 256-1024 px; the image-storage estimate is **40.33 MiB**. Runtime JPEG normal/data maps trade some fidelity for size; lossless bakes remain in Blender development files. GPU-compressed KTX2 is not implemented for this asset.

The 26 replaced source meshes contain 1,776 triangles; the retained original sign adds two. The authored source has 49,876 triangles, reduced by 48.3% for the runtime export. Whole-view submitted counts below also include the unchanged room and runtime effects.

UV0 retains physical tiling; UV1 carries finite-distance contact AO. Vertex tints preserve stone variation and soot. AssetLibrary loads a validated fireplace-only asset, compacts only its labelled global instances, hides 26 original meshes and keeps the sign plus all 79 colliders. Failed loading preserves the original frame. Shared resources are library-owned and released/disposed with the world. The existing animated fire is retained with a small height adjustment and localized shadowed illumination.

| Camera D measure | Original | Authored |
| --- | ---: | ---: |
| Submitted triangles | 223,636 | 247,658 |
| Main render draw calls | 83 | 92 |
| Renderer resident textures | 15 | 50 |
| Material texture estimate | 28.35 MiB | 68.69 MiB |
| Additional asset download | 0 | 4.845 MB |
| Embedded texture download | 0 | 2.652 MB |

Texture objects may share a single image/upload allocation. Material storage estimates deduplicate that state, assume RGBA8 plus mipmaps, and exclude environment/render targets, shadow maps and driver overhead. Renderer resident texture counts include those render resources. Resident fallback resources are retained intentionally. Counts above come from matched steady Camera D frames, not initial shadow-map rendering.

## Camera alignment

The original world and projection matrices are the source of truth. Camera D remains at (-1.73, 1.14, -3.45), targeting (0.55, 1.04, -5.34), with 67-degree vertical FOV and 0.055 / 90 m clips. Blender uses vertical 24 mm sensor fit and an 18.130022 mm lens. Source coordinates convert once with (x, y, z) -> (x, -z, y); the GLB exporter converts back once. Runtime placement is identity, in metres.

| Landmark | Blender pixel, upper-left | Exact Three.js difference, px | Rounded reference difference, px |
| --- | --- | ---: | ---: |
| Sign center | 572.5148, 87.2599 | 0.000041 | 0.5504 |
| Left brass finial | 440.5715, 691.3181 | 0.000093 | 0.5337 |
| Right brass finial | 785.0266, 583.3760 | 0.000082 | 0.3769 |
| Coffee surface | 896.0183, 618.1611 | 0.000035 | 0.1621 |

Maximum exact discrepancy across 1440 x 900, 1920 x 1080 and 2560 x 1080: **0.000131 px**. Both reimported GLB finial anchors match the authored mesh origins with zero reported positional discrepancy. All supplied rounded references remain within 2 px. Wide formats preserve vertical FOV and add lateral context. The test is geometry-derived projection verification, not automated pixel feature recognition. Lighting and materials intentionally differ. [Alignment JSON](alignment.json), [actual browser profiles](browser-profiles.json), [interaction/camera record](browser-verification.json).

## Matched performance

Three 60-second Camera D runs per variant; 180 warmup frames; 1440x900, DPR1, Balanced, motion enabled, 60 FPS app cap. Alternating order. No Cycles render during measurement.

Browser: 161.0.8219.4. WebGL device: ANGLE (Intel, Intel(R) Arc(TM) Graphics (0x00007D55) Direct3D11 vs_5_0 ps_5_0, D3D11). CPU: Intel(R) Core(TM) Ultra 9 185H. The browser device differs from the chosen Cycles device. Runs use fresh contexts, alternate order and wait for asset settlement and seating before warmup. No Blender render or other browser test ran during these six measurements; ordinary desktop background activity was not disabled.

| Variant / run | Seconds | Frames | Median ms | p95 ms | p99 ms | Gaps >33.3 ms | GPU median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| original 1 | 60.054 | 3561 | 16.70 | 20.80 | 25.60 | 10 | 7.345 |
| authored 1 | 60.000 | 3499 | 16.70 | 20.90 | 29.00 | 19 | 9.800 |
| authored 2 | 60.008 | 3382 | 16.70 | 24.70 | 37.40 | 52 | 9.968 |
| original 2 | 60.004 | 3564 | 16.70 | 17.10 | 22.20 | 11 | 6.557 |
| original 3 | 60.012 | 3595 | 16.70 | 17.00 | 20.70 | 2 | 6.863 |
| authored 3 | 60.009 | 3553 | 16.70 | 20.80 | 25.20 | 11 | 9.862 |

Both versions exceed 20 ms p99. Authored runs record 82 gaps above 33.3 ms, versus 23 original; the worst authored frame is 616.1 ms.

Shadow-off profiling saves 0.73 ms median GPU time but still yields 29.2 ms p99. The sampled CPU is mostly idle; the long-stall cause remains unresolved.

**Finding:** The 20 ms p99 goal is not met on this Intel Arc run set. The authored fireplace increases GPU cost and tail latency; intermittent stalls need further profiling before claiming stable 60 FPS.

[Raw six-run results](performance/results.json) retain frame distributions, GPU query distributions, CPU submission statistics, long-gap records, long tasks, hardware, camera matrices and resource counts. [Investigation](performance/assessment.json) records the interpretation and qualifications. GPU timing uses asynchronous EXT_disjoint_timer_query_webgl2; CPU submission time is not GPU duration, and frame interval includes browser/display scheduling.

The supplementary [cached-shadow profile](performance/diagnostics/cached-shadow.json) and [shadow-disabled profile](performance/diagnostics/shadow-disabled.json) retain their CPU profiles alongside the JSON. Long-task observers and CPU sampling include warmup as well as the measured period; they provide diagnostic context, not precise attribution of every long frame. The shadow was retained because removing it did not eliminate the tail spikes and would weaken occlusion of firelight by solid surfaces.

## Verification and preservation

- 20 unit tests passed, including batch restoration, invalid/pending assets, duration-based timing and existing physics/scheduler tests.
- 19 browser tests passed with zero failed, skipped or flaky cases. They include the full walk/seating circuit, D sit/suspend/resume/stand, real input, reduced motion, exact D matrices, unchanged colliders, fallback image equivalence and actual GLB/PBR/disposal behavior.
- Five additional motion-enabled [D recovery cycles](recovery-five-cycles.json) passed: zero suspended draws/animation advance, zero first-resume simulation delta, unchanged camera, safe standing and stable resident geometry/texture counts.
- TypeScript and the final production build passed. [Bundle verification](bundle-verification.json) confirms identical public/dist GLB hashes and no Blender/source files in production output.
- All 67 archived source/baseline evidence files still match [their original SHA-256 records](baseline-preservation.json). Neither Phase 2B.1 master nor its comparison artifacts were regenerated.

[Unit output](unit-tests.txt), [browser results](browser/reports/browser-results.json), [verification summary](verification.json).

## Remaining limits and next steps

The 20 ms p99 goal is unmet on the tested Intel Arc WebGL device. Runtime lighting and fire remain approximate; surrounding room assets are unchanged. Mobile and other browsers are not performance-validated.

The final stills are useful architectural references, but the untouched furniture and room retain their existing procedural appearance. The flame study is stationary, not a physical combustion simulation. WebGL does not reproduce Cycles GI or reflections exactly. The asset is optimized for the current desktop target, not validated on mobile or low-end hardware. The next planned artistic work is furniture/surrounding detail; a separate measured optimization pass can evaluate KTX2, material consolidation and further LOD work. Preserve the original and named authored masters before future edits.
