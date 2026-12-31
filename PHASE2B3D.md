# Phase 2B.3D · Real-time browser integration study

[Follow-up · Phase 2B.3D.1](PHASE2B3D1.md) measures the corrected v2 baseline, compressed pair and two additional pieces. Use the following record for the original experiment.

**Recommendation — revise before wider use.** Keep the two-mesh conversion, source validation and reversible switch. The new chair reads better at walking height and the shelf lighting adds depth without extra draws. In the v1 benchmark, C averaged 59.99 FPS at the seat and 59.94 FPS in motion on the tested Intel Arc system. The 29.85 MiB increase in estimated texture storage for one pair and the walking stalls make a room-wide rollout premature. The default remains Phase 2B.2.

[Technical audit](Winter-Cafe-Technical-Audit-Phase-2B.3D.pdf) · [Interactive frame comparison](artifacts/phase2b3d/compare.html) · [Construction and test guide](blender/phase2b3d/README.md) · [Working edition](blender/authored/phase2b3d/Hearth-study-v2.blend) · [Sources](blender/phase2b3d/SOURCES.md)

## Shelf lamp revision · v2

B and C now place the 29.5 cm brass lamp directly on the middle shelf. Five books moved by 2.3–3.6 cm, leaving 3 cm on each side of the shade. All 83 volumes remain. The bake follows the smaller shade and excludes the old ledge. The [v2 inventory](public/assets/hearth/phase2b3d/v2/inventory.json) records the clearances and the two meshes, with 11,856 chair triangles and 6,434 bookcase triangles.

[Before](artifacts/phase2b3d/shelf-before/C-Shelf.png) · [After](artifacts/phase2b3d/v2/C-Shelf.png) · [Close-up](artifacts/phase2b3d/v2/C-Detail.png) · [Drag to compare](artifacts/phase2b3d/compare.html#lamp)

The five matched views have identical camera and projection matrices across the previous C and revised B and C captures. The original technical audit, Cycles images, timings and asset budget below remain the v1 record. No new performance series was run for the shelf adjustment.

## Inspect the three configurations

Run `npm.cmd run build` and `npm.cmd run preview` in the independent checkout. Open a single local tab. Choose Explore, walk straight down the aisle to the coffee table, then press E. Return to the original by removing the query. The URL parameter works only on loopback.

| URL | Geometry and shading |
|---|---|
| [A · Current room](http://127.0.0.1:4173/) | Unchanged 2B.2 visuals, including the authored fireplace. |
| [B · Materials](http://127.0.0.1:4173/?hearth=geometry) | One upholstered armchair and salon bay 03 with a shared PBR atlas. |
| [C · Local bake](http://127.0.0.1:4173/?hearth=baked) | The same GLB with a local diffuse and visibility atlas and a new chair contact mask. |

## Original v1 study · Matched frames

Open `artifacts/phase2b3d/compare.html` from the checkout for a draggable divider or use the full-size PNGs below. Browser stills use reduced motion. The Cycles column shows the entire approved offline room at 32 maximum samples with denoising on oneAPI.

| View | A · WebGL | B · WebGL | C · WebGL | 3C · Cycles |
|---|---|---|---|---|
| Fireplace D | [PNG](artifacts/phase2b3d/original/A-D.png) | [PNG](artifacts/phase2b3d/study/B-D.png) | [PNG](artifacts/phase2b3d/study/C-D.png) | [PNG](artifacts/phase2b3d/reference/Cycles-D.png) |
| Entrance A | [PNG](artifacts/phase2b3d/original/A-A.png) | [PNG](artifacts/phase2b3d/study/B-A.png) | [PNG](artifacts/phase2b3d/study/C-A.png) | [PNG](artifacts/phase2b3d/reference/Cycles-A.png) |
| Walking eye | [PNG](artifacts/phase2b3d/original/A-Walk.png) | [PNG](artifacts/phase2b3d/study/B-Walk.png) | [PNG](artifacts/phase2b3d/study/C-Walk.png) | [PNG](artifacts/phase2b3d/reference/Cycles-Walk.png) |

![Baked browser study from the walking route](artifacts/phase2b3d/study/C-Walk.png)

The [first conversion](artifacts/phase2b3d/pilot/C-Walk.png) exposed the inside of the shell and exaggerated the check pattern. Reversing its winding for one-sided rendering, filtering the fabric and recovering the 3A trim and lamp made the second pass substantially closer to Cycles. The warm shade and distinct gilded spines now hold up at D. The ledge visible in these v1 images was removed in v2.

B and C differ mainly in the shelf recesses, under the cushion and around the feet. In the fixed walking crop, mean 8-bit luma for the chair region changed from 138.87 to 136.43. See [crop measurements](artifacts/phase2b3d/visual-check.json) for the pixel rectangles. Use this to assess the size of the lighting change. Evaluate artistic fidelity from the images. The browser retains lighter floors, flatter surrounding furniture and fewer reflected highlights. The full offline lighting rig, plant canopy, new counter, room finishes and decorative tableware remain outside scope.

## Production assets · v1

| Selection | Placed Blender triangles | Browser triangles | Reduction | Approximation |
|---|---:|---:|---:|---|
| Oat armchair | 81,640 | 11,856 | 85.5% | Surface-grid reduction with tangent normal transfer. Separate piping, legs and ferrules. |
| Bookcase, lamp and contents | 138,648 | 6,506 | 95.3% | 83 book transforms, curved profiles, atlas lettering and tooling, simplified globe and lamp. |
| Total | 220,288 | 18,362 | 91.7% | 147 source placements, 30 source materials, 14,933 runtime vertices, two batches and one PBR material. |

[Inventory and SHA-256](public/assets/hearth/phase2b3d/v1/inventory.json) · [GLB](public/assets/hearth/phase2b3d/v1/salon.glb) · [Irradiance](public/assets/hearth/phase2b3d/v1/indirect.png) · [Contact](public/assets/hearth/phase2b3d/v1/contact.png)

The 1,266,324-byte GLB embeds 2048 × 1024 base color and tangent normals plus 1024 × 512 roughness/metalness and emission. WebP reduces transfer. C adds a 372,729-byte 768² linear map and a 10,176-byte 192² mask. Each UV1 chart has three pixels of padding. The bake traces 64 rays per texel against dense source geometry and proxy reflectors. It approximates a single diffuse bounce and occluded shelf lighting. The local shader replaces hemisphere diffuse and attenuates environment fill. It preserves direct lighting, reflections and the live fire. The existing rug receiver changes material.

The original two items cost 4,860 procedural triangles. The replacement adds 13,502 visible triangles and two draws at D. One material and atlas span both assets. Repeated spines share artwork. Distinct light UVs, book lean and finish favor consolidation here. The remaining room stays instanced. A second LOD would add switching and resource costs for a small selection. Test a distant shelf proxy and per-bay culling before extending this technique. Evaluate KTX2 on target devices before multiplying these decoded maps across the room.

## Performance evidence

Chromium 161.0.8219.4 on Windows, Core Ultra 9 185H, Intel Arc Graphics driver 32.0.101.8626, ANGLE D3D11. Chromium ran with hardware rendering on a separate invisible Windows desktop. The application remained active there. Headless test results are excluded from performance claims.

Three 60-second runs per mode and view used a production build, 1440 × 900 framebuffer, DPR 1, Balanced, normal motion and 180 warm-up draws. The seat uses D. The walk repeatedly drives the live controller forward and backward down the same aisle. A ran first against the unchanged production build. The B and C order reversed in round two. The first short visible series was interrupted when testing moved to the private desktop. That earlier evidence under `baseline/` and both visual preview series are excluded.

| Run | Mean FPS | Median ms | p95 | p99 | Worst | >20 | >33.3 | GPU median | GPU p99 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A-D | 59.97 | 16.7 | 16.8 | 16.8 | 87.3 | 6 | 2 | 10.69 | 13.53 |
| A-Walk | 59.74 | 16.7 | 16.8 | 16.9 | 541.6 | 17 | 9 | 9.18 | 13.28 |
| B-D | 59.98 | 16.7 | 16.8 | 17.0 | 58.4 | 4 | 2 | 10.66 | 13.10 |
| B-Walk | 59.74 | 16.7 | 16.8 | 17.6 | 541.4 | 50 | 7 | 8.83 | 13.16 |
| C-D | 59.99 | 16.7 | 16.8 | 17.0 | 33.4 | 10 | 1 | 10.51 | 13.24 |
| C-Walk | 59.94 | 16.7 | 16.8 | 16.9 | 50.1 | 22 | 7 | 9.16 | 12.34 |

The percentiles are the medians of the three run statistics. Worst is the maximum frame interval. Gap totals span all three runs. GPU times in ms come from WebGL elapsed queries around the full renderer submission.

| Run | Calls | Drawn tris | Renderer textures | Estimated uploads | Est. MiB | Asset MiB | Total transfer MiB | Ready s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A-D | 92.0 | 247658 | 50 | 54 | 68.69 | 4.62 | 4.84 | 1.653 |
| A-Walk | 102.8 | 250941 | 50 | 54 | 68.69 | 4.62 | 4.84 | 1.555 |
| B-D | 94.0 | 261160 | 54 | 58 | 95.35 | 5.83 | 6.04 | 1.612 |
| B-Walk | 104.8 | 264437 | 54 | 58 | 95.35 | 5.83 | 6.04 | 1.600 |
| C-D | 94.0 | 261160 | 56 | 60 | 98.54 | 6.19 | 6.41 | 1.681 |
| C-Walk | 104.8 | 264446 | 56 | 60 | 98.54 | 6.19 | 6.41 | 1.762 |

Counts use every fifteenth draw including warm-up, with medians across run means. Ready measures navigation through the first draw after both loaders settle in fresh contexts, with the browser process already running. These are loopback results. First captures for A, B and C took 12.54, 13.68 and 2.76 s respectively. C followed B in the same process, so these initial captures cannot rank the options. The texture estimate counts RGBA8 plus mip overhead by image and sampler, including scene resources outside the frustum. It excludes render targets and driver allocations.

### Investigating the tail

- B walking p99 was 20.7, 17.6, 17.5 ms, compared with 16.9, 16.9, 17 ms for A and 16.9, 17.1, 16.9 ms for C. The 2B.2 historical measurements used a different setup. Keep the original 20 ms p99 and 33.3 ms gap flags.
- 15 of 28 primary gaps above 33.3 ms followed a submission over 20 ms. Those figures include time spent waiting on the driver. The two roughly 541 ms walking gaps in A1 and B1 followed short submissions. No causal conclusion follows from the timer aggregates. Collect a synchronized browser and GPU trace on each machine before changing the renderer.
- The [additional material probe](artifacts/phase2b3d/material-probe.json) uses three 15-second pairs on D. Holding the B meshes and draw count fixed, the median whole-frame GPU time changed from 10.69 ms with constant finishes to 11.05 ms with the PBR maps. Lighting changed the primary D median by -0.15 ms. Signed differences this small are sensitive to cache and clock variation. A timer around each mesh would require separate instrumentation.

[All primary trials](artifacts/phase2b3d/study/runs.csv) · [Grouped measurements](artifacts/phase2b3d/study/comparison.json) · [Cycles poses and hashes](artifacts/phase2b3d/reference/renders.json)

## Regression and preservation · v1

A–F and the walking pose use identical transforms and projections across all three browser configurations. All 79 collider records match. D's largest discrepancy from the rounded reference pixels is 0.56 px or less. TypeScript, production build, 22 unit tests, 22 functional browser tests, seven preservation tests and 23 simulated handoff tests passed. The new cases cover repeated entry, teardown, missing GLB and bake recovery, stair travel, seated suspension, resume, stand and the lower battery tier. See [verification](artifacts/phase2b3d/verification.json).

The [packed working copy](artifacts/phase2b3d/working-edition.json) has six packed images. The 3B and 3C sources and earlier recovery material remain separate. The new ignored working file is covered by the handoff policy. The browser files belong with the Git source. The independent checkout was already on `main` at `099f7f4` with uncommitted 3C work and no accepted exchange baseline. The asset check found 124 readable files, 99 unique objects and zero uncovered paths. The 1,244,359,388 pending bytes reflect the missing accepted baseline. Git and OneDrive publication remain pending. No later artistic phase was started.
