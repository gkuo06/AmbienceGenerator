# Phase 2B.3D.1 · Resource optimization, scale and placement

**Conditionally approve reuse in small, measured groups.** The first conversion now adds 9.10 MiB of estimated material textures. The opposite chair and a different fitted case together add 4.69 MiB more. The original Phase 2B.2 environment remains the default. Qualification on the second computer, a plan for progressive loading and a better understanding of the half-second pauses are still necessary before a whole-room rollout.

[Illustrated audit](Winter-Cafe-Technical-Audit-Phase-2B.3D.1.pdf) · [Machine-readable audit](Winter-Cafe-Technical-Audit-Phase-2B.3D.1.json) · [Image comparison](artifacts/phase2b3d1/compare.html) · [Build and validation procedure](blender/phase2b3d1/README.md) · [Verification](artifacts/phase2b3d1/verification.json)

## Inspect the room

Use `npm.cmd run preview` after `npm.cmd run build` if the loopback preview has stopped. Open one version at a time. Enter the room and walk toward the fireplace. The seat at the viewer’s left is Camera D. Use the image divider to inspect the exact same seat and walking poses without moving a live camera.

| URL | Visible substitution |
| --- | --- |
| [A · Original](http://127.0.0.1:4173/) | Authored 2B.2 fireplace, original room and furnishings |
| [B · Geometry](http://127.0.0.1:4173/?hearth=geometry) | 3D v2 oat chair and adjacent bookcase with PBR |
| [C · Corrected bake](http://127.0.0.1:4173/?hearth=baked) | B plus the v2 light atlas and contact receiver |
| [D · Optimized](http://127.0.0.1:4173/?hearth=optimized) | Same triangles as C, external shared PBR, smaller emission, improved cushion bake |
| [E · Expanded](http://127.0.0.1:4173/?hearth=expanded) | D plus the loden chair and neighboring bay 04 |

H is an instrumented intermediate step between D and E. The harness uses `?test=1&hearth=chair` solely to measure the second seat. Unknown selections use A. Content is selected when the world is created. No menu, quality preset, collision or input changes are required.

## The baseline is the inset lamp edition

The [earlier audit](PHASE2B3D.md) measured 18,362 converted triangles in v1. The local source already had the smaller lamp. Its v2 GLB has 18,290 triangles. The [pre-edit capture](artifacts/phase2b3d1/preflight/C-D.png), [v2 baseline](artifacts/phase2b3d1/baseline/C-capture.json) and [original 3C reference](artifacts/phase2b3d1/reference/Cycles-Detail.png) distinguish those versions. The 3C scene still includes the projecting lamp platform. It remains preserved. All experiments retain the live authored fireplace, fire effects and direct light.

## Resource accounting

The [texture ledger](artifacts/phase2b3d1/textures.csv) was built from the live scene, WebGL storage calls, image sources and GLB buffer views. Each row lists the purpose, dimensions, encoded format and bytes, GPU format, color space, mip levels, estimated bytes, sampler references, image identity and reuse. Embedded sizes are already included in the GLB transfer. Canvas textures have zero network bytes. IDs are local to a capture. The measurement counts each distinct source and upload state once.

| Texture | C MiB | D MiB | Decision |
| --- | ---: | ---: | --- |
| Color | 10.67 | 2.67 | 2048 × 1024, UASTC → BC7 sRGB, 12 levels |
| Normal | 10.67 | 2.67 | 2048 × 1024, linear BC7, 12 levels |
| Roughness and metalness | 2.67 | 0.67 | 1024 × 512, linear BC7, 11 levels, G and B |
| Shade emission | 2.67 | 0.67 | 1024 × 512 to 512 × 256, sRGB WebP, 10 levels |
| Indirect light and visibility | 3.00 | 2.25 | 768² linear RGBA8, one level |
| Receiver | 0.19 | 0.19 | Existing 192² v2 contact mask with mips |
| **Increase over A** | **29.85** | **9.10** | **20.75 MiB saved, 69.5% of the increase** |

Compressed download and device payload are separate quantities. C was mostly JPEG and PNG decoded into four-byte texels. The harness saw actual sRGB and linear BPTC storage on Intel Arc (0x8E8D and 0x8E8C). The three Basis images occupy roughly 6 MiB including levels. This machine’s JS and WASM decoder fetch adds 542,502 encoded bytes. D transfers 3.58 MiB more than C on first use. The estimates retain the prior mesh-material definition for comparison. The separate whole-scene survey adds about 0.005 MiB for points. Both exclude shadows, render targets, alignment, transient decode memory and driver overhead. Three.js renderer counters reflect the resources actually allocated by a particular view.

### Quality choices

The [encoder comparison](artifacts/phase2b3d1/options/metrics.json) uses the same pilot lighting and cameras. [The fabric strips](artifacts/phase2b3d1/options/Cloth.png) read left to right as UASTC, ETC1S, half dimensions, smaller light and emission, full emission and WebP. ETC1S reduced network cost with the same BC7 residency, but introduced colored speckle on cream cloth. Halving the color, normal and finish sheets softened the weave and small lettering. Shrinking light and emission together lost precision in close contacts. Full emission alone changed the seat by 0.0001 levels on average, so the selected shade map saves 2 MiB. Normals and the full color atlas remain at source dimensions. No alpha is required on the opaque Basis surfaces. Only the light atlas needs a fourth channel for visibility.

The half-size pilot also probes the low-frequency material properties. Further reductions to the finish map alone, channel-specific codecs and reductions to distant architecture remain unqualified. The original fireplace and room were outside the conversion boundary.

### Ownership and placement lighting

[AssetLibrary](src/assets/library.ts) owns image sources, sampler clones, GLB resources and the transcoder per world. [The study](src/world/hearthStudy.ts) borrows those resources and owns its lit materials and contact receivers. Both geometry-only files omit embedded bitmaps. A through C do not request the new maps. D omits the eastern mesh and both extra bakes. H omits the bay. E fetches four surfaces once and never downloads the v2 salon GLB. The v2 contact mask remains shared. Unsupported devices or codec errors try WebP. Partial compressed loads can remain cached until the world closes. A complete WebP pair is about 95.8 MiB in the survey and misses the reduction goal. Missing required geometry or lighting restores the procedural set. Every fulfilled clone is released, including late successes, before world disposal.

Runtime identity checks show a single geometry for both chairs. All four meshes point to the same albedo, normal, finish and emissive texture objects. The east bay uses its own mesh. Three lit materials bind three distinct light atlases. The two UV sets separate reusable surface information from placement. The left chair tints only the cloth region. UV1 carries indirect RGB with visibility in alpha. The shader replaces local hemisphere diffuse, attenuates diffuse image-based illumination and leaves direct fire and specular response intact. Three-texel gutters and bilinear sampling at base level avoid neighboring UV islands at small display sizes. Surface maps and contact masks retain mip chains. Single-level lightmaps can still alias at a distance.

The pilot showed dark marks on curved cloth. Relighting only the three cushion charts per seat from dense source grids prevented inward rays from starting at short polygon chords. The first bookcase and lamp pixels were preserved. The additional 768² case map packs 1,051 islands with 273,556 shaded pixels. The [source and substitutions](public/assets/hearth/phase2b3d1/v1/extension/placements.json) identify 17 remapped bindings and the independent arrangement of 77 titles. A pinned landscape and a celadon swatch use two idle title cells. No commercial artwork was acquired.

## The cost of each substitution

| Version | Texture MiB | Wire MiB | Geometry¹ | Textures¹ | Geometry² | Textures² | Draws | Triangles |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A seat | 68.69 | 4.838 | 71 | 54 | 58 | 50 | 92 | 247658 |
| B seat | 95.35 | 6.042 | 73 | 58 | 60 | 54 | 94 | 261088 |
| C seat | 98.54 | 6.420 | 73 | 60 | 60 | 56 | 94 | 261088 |
| D seat | 77.79 | 10.005 | 73 | 60 | 60 | 56 | 94 | 261088 |
| H seat | 80.23 | 10.133 | 73 | 62 | 60 | 58 | 95 | 270892 |
| E seat | 82.48 | 10.716 | 74 | 63 | 61 | 59 | 96 | 273620 |

¹ Scene inventory. ² Renderer counters at Camera D. Wire totals include the page, scripts, loaders, payloads and resource timing overhead. Local delivery and a CDN may encode the same files differently.

| Increment | Gross triangles | Net rendered | Draws | New geometries | New textures | MiB resident | MiB delivered | GPU seat / walk ms | Install ms³ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| D minus A | 18,290 | 13,430 | 2 | 2 | 6 | 9.10 | 5.167 | +0.58 / +0.18 | 1,294 total |
| H minus D | 11,856 | 9,804 | 1 | 0 | 2 | 2.44 | 0.128 | +0.10 / +0.21 | +15 |
| E minus H | 5,512 | 2,728 | 1 | 1 | 1 | 2.25 | 0.583 | −0.13 / +0.47 | −25 |

³ Differences of warm-process medians across the two views. These times include overlapping loads. A negative result is smaller than the observed run-to-run variability and does not establish a speedup. The second chair uses its own light and contact. The second bay adds only its lightmap and mesh. E replaces 490 original visible instances with four meshes and three lit materials. Its 35,658 triangles include a second draw of the same chair. The 81,640-triangle authored chair and 76,502-triangle case and contents were the sources for the second group. The shared shell preserves pose with up to 4.44 mm variation from the second authored high surface.

## AC performance series

The primary series ran on a Core Ultra 9 185H with Intel Arc integrated graphics, driver 32.0.101.8626, Chromium 161.0.8219.4 and ANGLE D3D11. The panel reported 2560 × 1600 at 240 Hz. The actual drawing buffer was 1440 × 900 at DPR 1 with Balanced graphics, Windows Balanced and the existing 60 FPS cap. Chromium used a private, non-interactive Windows desktop. Headless browser tests supply functional results only.

Three 60-second seat trials and three route trials per configuration followed 180 warm-up draws each. The order rotated by round and alternated the route and seat order. The route reverses at z = −2.45 and 4.25 m with the same pitch. Contexts were new, with the same production HTML hash and controls. Reported FPS pools all samples. Timing columns are median per-run percentiles or the maximum where labeled. CPU measures submission. GPU uses asynchronous elapsed queries. Event counts are totals across about three minutes per row. The [machine-readable results](Winter-Cafe-Technical-Audit-Phase-2B.3D.1.json) include exact frequencies per minute and [the CSV](artifacts/phase2b3d1/primary/trials.csv) names the raw records.

| View | FPS | p50 | p95 | p99 | Worst p99 | Max | >20 | >33.3 | CPU | GPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A seat | 59.99 | 16.7 | 16.8 | 16.9 | 17.0 | 50.1 | 8 | 1 | 1.60 | 9.87 |
| A walk | 59.77 | 16.7 | 16.8 | 17.0 | 17.5 | 545.7 | 11 | 5 | 1.70 | 8.49 |
| B seat | 59.85 | 16.7 | 16.8 | 16.9 | 20.9 | 79.2 | 84 | 5 | 1.60 | 10.59 |
| B walk | 59.76 | 16.7 | 16.8 | 16.9 | 17.1 | 532.8 | 20 | 8 | 1.80 | 8.79 |
| C seat | 59.91 | 16.7 | 16.8 | 17.1 | 17.6 | 75.0 | 42 | 7 | 1.60 | 10.47 |
| C walk | 59.87 | 16.7 | 16.8 | 17.2 | 20.9 | 83.3 | 440 | 12 | 1.80 | 8.90 |
| D seat | 59.95 | 16.7 | 16.8 | 17.0 | 17.2 | 62.5 | 17 | 5 | 1.60 | 10.45 |
| D walk | 59.94 | 16.7 | 16.8 | 16.9 | 17.0 | 54.2 | 22 | 6 | 1.90 | 8.66 |
| H seat | 59.92 | 16.7 | 16.8 | 17.0 | 17.1 | 100.0 | 14 | 4 | 1.70 | 10.54 |
| H walk | 59.96 | 16.7 | 16.8 | 17.1 | 17.4 | 84.0 | 47 | 3 | 1.90 | 8.87 |
| E seat | 59.93 | 16.7 | 16.8 | 16.9 | 20.9 | 100.0 | 236 | 5 | 1.70 | 10.42 |
| E walk | 60.00 | 16.7 | 16.8 | 16.9 | 17.0 | 29.2 | 9 | 0 | 1.80 | 9.35 |

Three of 36 individual trials exceeded the 20 ms p99 guide. C walking trial 1, E seated trial 3 and B seated trial 3 each reached 20.9 ms. At 240 Hz, five display intervals take 20.83 ms. That spacing is consistent with a missed callback deadline. It does not identify why it happened. E adds about 0.45 ms of median GPU time while walking compared with C. All median GPU timings remain below 13 ms on this machine. Variability prevents attributing small changes to any one material or mesh.

### Replacement of the power-disrupted trials

[Windows power events](artifacts/phase2b3d1/primary-power.json) record loss of AC at 14:06:59, entry to standby at 14:11:05, wake at 14:13:00 and return to AC at 14:13:45 PST. The interruption crossed A walk 2, B seat 2, H seat 3 and H walk 3. A seat 2 and B walk 2 were entirely on battery. A new Chromium process repeated both routes in B, H, A order. [All six repeats](artifacts/phase2b3d1/repeat-power.json) ran on AC without any power or sleep transition. The one-for-one mapping is in the audit JSON. All 42 observations remain available, including the standby-affected 81.94 s gap. Runs were excluded by power history alone.

### First usable draw

| Mode | New process, s | Warm process, s | Decoder ms | Surfaces ms | Install ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 12.88 | 1.52 | — | — | — |
| B | 13.35 | 1.73 | — | — | — |
| C | 13.87 | 1.73 | — | — | — |
| D | 13.87 | 2.00 | 624 | 1288 | 1294 |
| H | 14.57 | 2.11 | 670 | 1305 | 1309 |
| E | 14.46 | 1.93 | 673 | 1279 | 1284 |

One new Chromium process per cold launch, without clearing OS or driver caches. The warm median pools subsequent new contexts and excludes first navigations A seated 1 and the replacement B seated 1. All 36 trials still count for warmed frame intervals. The harness waits for assets and the first subsequent draw. This is a reproducible readiness proxy. It does not measure real-user network latency or the first possible interaction. Decoder time runs through loader initialization, surfaces include fetch, transcode and worker startup, and install also waits on models, lights and the fireplace. The stages overlap. In cold E the decoder path took 4.70 s and the surface path 11.49 s, even though individual Basis script and WASM requests were below 40 ms. Browser initialization, main-thread scheduling and rendering overlap these timers. There is no isolated measurement of native decoder CPU time.

### Interpreting long frames

In the original 3D study the first A and B walks paused for 541.6 and 541.4 ms. The corrected C preflight produced a 537.3 ms pause. The AC matrix reproduced 545.7 ms in the A walk and 532.8 ms in the B repeat. Both occurred about 120 seconds after each Chromium process started. Previous CPU submissions were 3.3 and 1.5 ms respectively. The asynchronous GPU samples were 546.9 and 10.5 ms. GPU elapsed queries can include queue stalls and scheduling time. There is no evidence of a uniform half-second scene traversal.

The [calibrated traces](artifacts/phase2b3d1/timing-evidence.json) recorded two instances of Chromium’s `gpu_info_collector::CollectDawnInfo` on `CrGpuMain`.

| Separate diagnostic | Time after launch metadata | Browser GPU task | Observed effect |
| --- | ---: | ---: | --- |
| C walk 2 | 119.50 s | 544.51 ms | 533.3 ms between callbacks during warm-up |
| A seat 2 | 117.20 s | 590.15 ms | 583.5 ms between callbacks, 591.8 ms between draws |

On the seated control the GPU task began about 1 ms before the affected interval. The previous CPU submission was 3.3 ms and the previous elapsed GPU query 18.75 ms. No long JavaScript task overlapped it. The renderer remained visible. Neither movement nor the new assets were necessary. This is a direct observation for the two traces, and a likely explanation for the earlier untraced cluster. The power interruptions are a separate failure mode. No benchmark suppresses this browser work.

Two walking traces and the seated trace had less than 0.06 ms of clock drift and no reported buffer loss. No new resource fetch, shader compile, program link, GL buffer creation, texture upload, readback or forced GPU finish was recorded during those intervals. Smaller gaps have mixed signatures. A 99.8 ms C walking interval overlapped a 61.8 ms GPU paint pass. Another 75 ms interval overlapped a 73.4 ms renderer callback, 69.2 ms GPU elapsed time and a delayed host timer. Neither showed a GC event in that window. A 100 ms E seated interval in the primary series followed 98.1 ms of CPU submission. These overlap measurements cannot isolate a driver wait or an external process. The walking harness samples scene counters and positions, which adds work. Browser tracing also adds overhead. No evidence justifies adding a blocking fence, changing the simulation cadence or removing visual detail. Temperature, driver scheduling and system-wide contention were not instrumented.

`observe.mjs` captures DevTools timing rows without user content, records page callbacks and counts GL operations only for diagnostics. `timeline.py` correlates the retained timestamp rows with page time, including pre-measurement warm-up. The first walking trace has no discovery event. Avoid conflating a callback with an application draw on a 240 Hz display. The game limits rendered frames to 60.

### Secondary resolutions and headroom

These are additional checks, each using one seated and one walking trial per mode. FPS, median GPU time and p99 are shown as **seat / walk**. The JSON retains every individual metric.

| Buffer and duration | Mode | FPS | GPU ms | p99 ms |
| --- | --- | ---: | ---: | ---: |
| 1280 × 720 · 12 s | C | 60.00 / 59.92 | 7.93 / 7.84 | 17.1 / 16.9 |
| 1280 × 720 · 12 s | D | 60.01 / 60.00 | 8.43 / 7.38 | 18.2 / 17.0 |
| 1280 × 720 · 12 s | E | 60.00 / 60.00 | 7.73 / 7.76 | 17.2 / 17.9 |
| 1920 × 1080 · 12 s | C | 57.17 / 59.11 | 15.37 / 12.56 | 29.2 / 22.1 |
| 1920 × 1080 · 12 s | D | 46.48 / 53.05 | 16.51 / 13.54 | 142.4 / 33.4 |
| 1920 × 1080 · 12 s | E | 51.61 / 57.44 | 16.08 / 13.00 | 32.3 / 29.2 |
| 1080p reverse · 30 s, competing load | E | 24.16 / 23.54 | 33.42 / 33.11 | 54.0 / 62.5 |
| 1080p reverse · 30 s, competing load | D | 21.25 / 54.24 | 37.70 / 13.83 | 62.7 / 29.2 |
| 1080p reverse · 30 s, competing load | C | 54.18 / 58.43 | 15.81 / 12.37 | 22.4 / 25.0 |
| 1080p reverse · 12 s, monitored | E | 54.13 / 57.89 | 15.84 / 12.51 | 25.1 / 24.9 |
| 1080p reverse · 12 s, monitored | D | 56.50 / 58.40 | 14.97 / 12.14 | 32.1 / 26.2 |
| 1080p reverse · 12 s, monitored | C | 53.54 / 58.04 | 15.28 / 12.26 | 32.4 / 28.9 |

720p preserved roughly 60 FPS. At 1080p the initial D seat reached 295.2 ms for one interval after 1.0 ms of CPU submission. No synchronized trace covered it. The longer reverse sequence began with E and slowed markedly. During the D seat, [three successive counter samples](artifacts/phase2b3d1/1080-check/utilization.json) showed 52–58% concurrent utilization of the same 3D engine outside the recent Chromium processes. These snapshots show interference during part of the series. They cannot establish the cause of every interval. No AC or standby transition was recorded.

The [additional monitored repeat](artifacts/phase2b3d1/monitor1080.json) retained the 12-second duration with E, D, C ordering. Other activity was generally 1–2% when Chromium was busy. D improved, and C recorded a 547.4 ms spike. The expanded scene still missed the 60 FPS and p99 targets. Its 1080p seat used 15.84 ms median GPU time. Keep these series separate. At 1440 × 900, removing only the application cap for 15 seconds yielded 68.31 FPS in C and 72.80 FPS in E at Camera D. The uncapped comparison cannot establish a sustained advantage.

### Stationary endurance

A separate [15-minute continuous session](artifacts/phase2b3d1/endurance/soak.json) sampled E at Camera D once per minute. It averaged 59.82 FPS across the 15 intervals. Median GPU samples ranged from 10.46 to 12.07 ms. The session contained 30 gaps above 33.3 ms including a 558.6 ms pause in the second minute. Its timing resembles the traced event. The endurance run did not trace GPU thread activity.

Renderer counts held at 59 textures and 61 geometries, with 19 resource requests, 310 DOM nodes, one document and 63 listeners. Used JS heap fluctuated from 9.56 to 15.87 MiB, ending at 9.61 MiB. Total V8 heap capacity rose from 12.39 to 25.14 MiB. Backing storage stayed close to 19.77 MiB. There was no monotonic rise in live scene resources. A stationary run cannot establish memory safety for every workload or track private driver allocations. No forced garbage collection or GPU synchronization was used.

## Visual and physical verification

[The image divider](artifacts/phase2b3d1/compare.html) includes ten matched 1440 × 900 views per edition. A, D, F and the original walking-height inspection retain their established transforms. The closer views show both chairs, the two cases, the inset lamp and the foot on the rug. The original A, D and Walk Cycles frames use 32 samples. Seven new 24-sample frames use the same 3C source. All six browser sets match world and projection matrices at every pose. All six original cameras and 79 collision records agree. The maximum reference landmark error is 0.55 pixels. At 720p and 1080p all 60 frames preserve world transform and vertical FOV with the new aspect ratio.

C to D mean absolute 8-bit channel differences are 0.17 at Camera D and 0.27 in the walking view. The [cloth crop](artifacts/phase2b3d1/compare/Cloth.png) measures 1.55 and the [shelf crop](artifacts/phase2b3d1/compare/Shelf.png) 2.39. The [closer lettering crop](artifacts/phase2b3d1/compare/Detail.png) measures 2.46. These averages measure change and include unrelated pixels. In the direct comparison the gold type softens slightly and the piping remains distinct. The final bake removes dark spots on the seat. Fine book text still breaks up at distance, and the browser retains lighter walnut, a simpler rug, less convincing reflections and less pronounced warm–cool contrast than Cycles.

### Contact tests

In [the final geometry report](artifacts/phase2b3d1/physical/validated/placement.json) all 180 relationships pass, including 160 books, four ornaments, two lamp joints, eight shoes and six table or service items. The foot and stem meet their supports to reported precision. The shade clears the books by 29.97 mm on either side. The lamp base is 32.90 mm behind the front of the board. Both foot receivers register strong mask values at all eight shoes. Comparison of every lamp and bookcase light chart against the corrected bake is exact. The largest runtime matrix component error is below 0.0000005.

The [validator](blender/phase2b3d1/placement.py) uses real gravity-ray intersections, projected convex footprints and triangle checks on the converted objects and supports. It compares the GLB bytes against the chart geometry and uses the application’s transformed support triangles. The [first pass](artifacts/phase2b3d1/physical/placement.json) flagged four books overhanging the stack underneath. Corner rays reached the distant shelf. Sampling actual bottom triangle interiors found the supporting cover in each case, within 0.0002 mm. Neither assets nor tolerances changed. No free-object crossing remained. Deliberate 20 mm lift, 10 mm penetration and 75 mm sideways lamp collision each triggered the expected failure. Attachment, suspension, explicit offset, tilted surfaces and overhanging covers also have synthetic regressions. The rules tolerate 0.5 mm for lamp joints, 1 mm for feet and 2 mm for books and ornaments. The 1.5 mm general tolerance is separate from declared sockets. Cabinet joinery and footings are intentional. Checks cover the specified relationships. A nested volume can evade a triangle crossing test.

In the [16-position approach](artifacts/phase2b3d1/grazing/E-grazing.png) from 27.4° through 58.8° the lamp stayed on the board and no abrupt light leak, mip discontinuity or disappearing face was apparent. Check [C](artifacts/phase2b3d1/grazing/C-grazing.png) against [D](artifacts/phase2b3d1/grazing/D-grazing.png). These are samples along a walking route. They cannot exclude transient shimmer between poses.

## Validation and project boundaries

[Application verification](artifacts/phase2b3d1/verification.json) records the functional test counts and caveats. The production build and TypeScript checks passed. Tests cover both stair directions, collisions, camera matrices, seat / suspend / resume / stand transitions, fire, unavailable geometry, unavailable maps, WebP recovery, repeated entry, late loads and shared disposal. The lower graphics preset received a functional shader check. Performance numbers above use Balanced only. Context loss uses the existing stop and reload flow. There is no guarantee of seamless position restoration.

[Asset policy](ASSET_MANAGEMENT.md) and [handoff instructions](HANDOFF.md) still apply. The [release](artifacts/phase2b3d1/release.json) includes the approved 3C master hash, seven previously pinned surface inputs, one previously pinned print, the v2 mask and checksums for 15 derivatives. No new protected Blender input or master was necessary. The approved artistic scenes, prior browser studies, historical assets, backups and restoration packages were left in place. The 3B and 3C masters reopened with 46 and 56 packed images. Local verification covers the 125-file artistic inventory. It does not certify the state of every archived backup.

The active development checkout began with unrelated work and earlier 3C and 3D changes on main at `099f7f4`. Its locally recorded upstream was the same. There is no accepted shared baseline. The handoff preview is blocked by uncommitted work. The initial 1,246,140,049-byte prospective send is an estimate for the protected catalog. It is unrelated to the browser payload. No handoff was published, Git history remains unchanged and no shared baseline was initialized.

### Files and reproducibility

- Runtime selection, loading, contact receivers and batch replacement live in `src/main.ts`, `src/assets/library.ts`, and `src/world/{createWorld,architecture,lighting,hearthStudy,fireplaceAsset}.ts`. Per-gap timing is in `src/dev/benchmark.ts`. Regression coverage is in `tests/hearth.test.ts` and `tests/hearth.browser.ts`.
- The [new tooling](blender/phase2b3d1/) builds the pair and east GLBs, encodes KTX2 and WebP, bakes and patches lighting, validates real supports, records the resource inventory and builds the audit. The shared [irradiance utility](blender/phase2b3d/irradiance.py) accepts additional receivers. The [versioned browser files](public/assets/hearth/phase2b3d1/v1/) live separately from earlier assets. The raw extension bake and placement ledger are build inputs and are not fetched by the runtime.
- [Study evidence](artifacts/phase2b3d1/) contains the preflight, untouched A–C baseline, compression options, pilot, final studies, corrected H capture, reference frames, traces, per-run records, alternate resolutions, contacts and verification. The incomplete early `before/` sequence and stale `final/H-Fen.png` are superseded by `baseline/` and `chair-check/`. The comparison viewer uses the complete matched sets.
- The root README, verification and asset records, 3D follow-up, Blender guide and WinterCafe design and progress records link this experiment. [Build steps and commands](blender/phase2b3d1/README.md) include the exact Blender and Python requirements and output guards.

## Reproduce on the other Windows computer

Second-computer validation is pending. Use the same full source, including the local work and derived release. A clean clone of the recorded base commit alone lacks these files. Keep both repositories outside OneDrive. Follow the existing handoff process for protected inputs if rebuilding derivatives. Browser benchmarking needs only the matching project files and dependencies.

```powershell
Set-Location C:\Development\ambienceGenerator
npm.cmd ci
npx.cmd playwright install chromium
$run = Join-Path $env:USERPROFILE ("WinterCafe-Work\Scale-" + (Get-Date -Format yyyyMMdd-HHmmss))
py -3 -B blender/phase2b3d1/benchmark.py $run --suite all
```

Use Python 3.11 or newer. A Blender-only installation can use its embedded Python as described in the build guide. Keep AC connected and avoid concurrent GPU work. Compare the build and release hashes, `display.json`, hardware and extension records, timing evidence, `benchmark.json` and CSV. A different refresh or GPU format warrants a separate series. Retain high-tail samples. On a machine without GPU timers compare frame intervals and mark GPU time unavailable.

## How far the result can scale

| Cumulative case | Texture MiB | Gross triangles | Gross calls | Delivered at once, MiB |
| --- | ---: | ---: | ---: | ---: |
| E, measured peak walk and estimated memory | 82.48 | 279,018 | 119 | 10.72 |
| Lean planning case | 180.36 | 559,114 | 166 | 35.99 |
| Dense planning case | 267.26 | 829,210 | 219 | 62.74 |
| Provisional guide | 256 | 750,000 | 200 | 15 |

The remaining eight physical cases imply between eight and sixteen east-bay equivalents for triangles, wire cost and lighting. The 1,161 remaining books equal about 15.1 of these 77-book sets. Allow eight draws for consolidated cases. Assume two or four new 6.67 MiB surface families at 3.72 MiB encoded each. For 24 dining chairs, four stools and nine tables, assume 3,000 or 6,000 triangles each, 12 or 37 draws and 25% or 60% of the measured chair lighting and transfer per item. Reserve 32 MiB, 80–120k triangles and 12–20 calls for a future bar. Other props get 12–36 MiB, 45–120k triangles and 15–35 calls. Non-repeated geometry, bar and prop delivery add 12–25 MiB. The figures add gross placements to measured E without culling or subtracting replaced primitives. These are sensitivity estimates. The study does not establish full-room FPS or a guaranteed upper bound.

**Recommendation — conditionally approve.** Reuse compatible surfaces, local receivers, byte-pinned conversion and physical validation. Keep new areas behind independent switches. Qualify a second adapter, reduce process-cold cost, control 1080p pacing, test smaller lighting allocations and plan area-based delivery before a broad conversion. The dense projection exceeds all four resource targets. Both cases require staged loading. No work on 2B.3E is included.
