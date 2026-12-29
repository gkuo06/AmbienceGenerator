# Phase 2A · Rendering and asset infrastructure

The [Phase 2A technical audit](Winter-Cafe-Technical-Audit-Phase-2A.pdf) compares all six views and sets out the proposed fireplace work. Its [Camera D measurements](artifacts/phase2a/hearth.json) include a six-view circuit, frame pacing, repeated suspension and return, and quality and viewport comparisons. These additional tests are separate from the before-and-after runs below.

Verified 29 December 2026 on the existing winter café. **Keep the global instanced batches.** The five-region trial increased draw calls at all four cameras. Both versions hit the browser's approximate 240 Hz ceiling. The app still defaults to 60 FPS on Balanced and High, and 30 FPS on Battery saver.

## Local developer controls

Open the [developer preview](http://127.0.0.1:4173/?dev=1). The ordinary [production preview](http://127.0.0.1:4173/) has no panel, developer hotkeys or global debugging API. Vite development mode enables them on loopback. The separate `?test=1` URL also enables the deterministic traversal bridge.

| Key | Action |
| --- | --- |
| F3 | Toggle diagnostics. Shows rolling draw FPS, frame interval, main-thread time through submission, latest draw calls and submitted triangles, resident geometry and texture counts, drawing-buffer pixels, mode, seat and 3D state. |
| F4 | Download one WebGL-only PNG of the current camera. All DOM, including the panel and seat controls, stays out. Resume drawing and finish any benchmark first. |
| F6 | Download JSON with all five seated cameras at the current resolution and exposure. The live camera stays in place. |
| F7 | Cycle the seated limit through 60, 30, 24, 15 and automatic. Automatic follows the quality setting. This override lasts until reset or reload and only applies while seated. |
| F8 | Suspend or resume 3D. The last rendered scene stays on screen. Input motion, the environmental clock and draws stop. The UI remains available. Standing also resumes rendering. |
| F9 | Start a timed run with the app cap lifted. Wait for a JSON download, or press again to cancel. The previous rate returns automatically. Keep the view still and the tab visible. |

The localhost console exposes `window.__cafe`. For a longer sample or a capped comparison, run the following commands separately.

```js
const cafe = window.__cafe
cafe.stats()
cafe.currentCamera()
cafe.cameras()
await cafe.benchmark({ warmup: 120, samples: 600, uncapped: true })
cafe.setSeatedRate(24)
await cafe.benchmark({ warmup: 24, samples: 120, uncapped: false })
cafe.setSeatedRate(null)
```

`capture()` returns a PNG data URL. `suspend()`, `resume()` and `cancel()` are the corresponding programmatic controls. Changes in mode, visibility, quality, viewport, suspension or target rate cancel a run. The reported pose is taken at the start. Walking or looking around during a manual benchmark changes the workload.

## Before and after

Measurements used Windows, Playwright Chromium 161.0.8219.4 in headless mode, ANGLE Direct3D 11, NVIDIA GeForce RTX 3060 Ti, Balanced, 1440 × 900 physical pixels at 1×. Snow and fire ran normally. The panel was closed. At revision `105c306` the original loop was instrumented with the same timing probe and its app cap bypassed for measurement. The final build uses the scheduler’s temporary override. The automated runner enters at A and follows collision-checked routes to sit using the real application transitions at B, C and D.

Each camera has two runs per build. Each run warms up for 60 draws, takes an anchor timestamp, then measures 180 intervals. Means combine both equal-sized samples. FPS is 1,000 divided by the mean interval in ms. The percentile column shows the higher of the two per-run values for each statistic. [Before](artifacts/phase2a/before.json) and [after](artifacts/phase2a/after.json) include each individual distribution, maxima, sample counts and renderer counters.

| Camera | Build | Calls | Triangles | Mean frame ms | FPS | Median / p95 / p99 ms | CPU mean ms | GPU mean ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A · entrance | before | 107 | 229,322 | 4.189 | 238.7 | 4.2 / 4.3 / 4.3 | 1.031 | 2.665 |
| A · entrance | after | 107 | 229,322 | 4.178 | 239.4 | 4.2 / 4.3 / 4.4 | 0.830 | 2.668 |
| B · window | before | 75 | 203,874 | 4.166 | 240.0 | 4.2 / 4.3 / 4.3 | 0.939 | 1.134 |
| B · window | after | 75 | 203,874 | 4.166 | 240.0 | 4.2 / 4.3 / 4.3 | 0.519 | 1.134 |
| C · gallery | before | 127 | 230,074 | 4.166 | 240.1 | 4.2 / 4.3 / 4.3 | 1.290 | 3.149 |
| C · gallery | after | 127 | 230,074 | 4.166 | 240.0 | 4.2 / 4.3 / 4.3 | 0.801 | 1.174 |
| D · hearth | before | 83 | 223,636 | 4.166 | 240.0 | 4.2 / 4.3 / 4.3 | 0.952 | 1.002 |
| D · hearth | after | 83 | 223,636 | 4.165 | 240.1 | 4.2 / 4.3 / 4.3 | 0.483 | 1.141 |

**Reading the numbers**

- Frame time measures the interval between rendered `requestAnimationFrame` timestamps. A median of 4.2 ms across both builds is consistent with a browser clock near 240 Hz. Browser scheduling, timestamp precision and display synchronization remain in effect. The ceiling hides spare capacity. These samples cannot establish a maximum throughput or a user-visible FPS gain.
- CPU measures main-thread wall time with `performance.now()` from frame tasks through WebGL submission. It includes driver waits and instrumentation overhead and excludes later compositor work. The mean was lower at all four cameras in this run. It does not measure exclusive CPU execution time.
- GPU measures asynchronous WebGL 2 elapsed-time queries around the draw. Each run returned 180 valid samples. Unsupported or disjoint clocks produce a null result with a reason. Delayed queries may yield fewer samples. No GPU duration is inferred from CPU or frame intervals. CPU and GPU can overlap.
- The largest GPU change was at C. Repeat runs showed order-dependent GPU timings even with matching scene counts. GPU clock speeds and other system load were uncontrolled. Treat the values as observations on this machine.
- In a separate seated test at B the requested limits of 60, 30, 24 and 15 yielded 60.02, 30.00, 24.00 and 15.00 FPS. During a 300 ms suspension the draw counter and animation clock stayed fixed. Automated tests also cover resuming, cancelling a run, standing from suspension and discarding stale input.

## Spatial instancing experiment

The original `Builder` groups primitives by geometry and material. A larger group can remain visible when only part of its bounding sphere intersects the frustum. The experimental build appended a region to the batch key. It separated the main hall, fireplace and lower shelves, mezzanine and stair, espresso counter and exterior. It preserved geometry, materials, standalone meshes, lighting and colliders.

We measured [global](artifacts/phase2a/global.json) followed by [regional](artifacts/phase2a/regions.json), then reversed the order with [regional first](artifacts/phase2a/regions-reverse.json) and [global second](artifacts/phase2a/global-reverse.json). Each cell below goes from **global → regional**. Times average four runs per strategy per view, 720 intervals each.

| View | Draw calls | Submitted triangles | Mean frame ms | CPU mean ms | GPU mean ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · entrance | 107 → 159 | 229,322 → 228,426 | 4.171 → 4.172 | 0.789 → 0.842 | 1.911 → 1.979 |
| B · window | 75 → 84 | 203,874 → 169,086 | 4.166 → 4.166 | 0.558 → 0.610 | 1.064 → 1.052 |
| C · gallery | 127 → 184 | 230,074 → 230,074 | 4.166 → 4.165 | 0.743 → 0.832 | 1.179 → 1.268 |
| D · hearth | 83 → 113 | 223,636 → 213,828 | 4.166 → 4.166 | 0.513 → 0.584 | 1.108 → 1.043 |

B submitted 34,788 fewer triangles (17.1%) and D submitted 9,808 fewer (4.4%). C saved none. The extra batches increased mean main-thread time at every view. At A, GPU time fell from 2.69 to 1.02 ms in the first sequence, then fell from 2.94 to 1.13 ms with the order reversed. This prevents attributing that difference to partitioning. The experimental implementation was removed. Revisit culling when denser meshes arrive or a target device shows a repeatable GPU bottleneck.

## Camera handoff and visual check

[Camera JSON](artifacts/phase2a/cameras.json) includes B through F. [A](artifacts/phase2a/reference/A.png), [B](artifacts/phase2a/reference/B.png), [C](artifacts/phase2a/reference/C.png), [D](artifacts/phase2a/reference/D.png), [E](artifacts/phase2a/reference/E.png) and [F](artifacts/phase2a/reference/F.png) are UI-free PNGs with reduced motion for comparisons.

- The camera module applies the same Three.js `lookAt` path to a clone for each seat. It updates world and projection matrices before reading world position and quaternion. The automated runner compares every export to the camera while actually seated and checks the forward axis against the target.
- One unit is one metre. Y is up, north is −Z, camera forward is local −Z. Quaternions are XYZW. Matrices are column-major. `up` is the Three.js up reference and `worldUp` is the rotated local Y axis. Vertical FOV is in degrees. Resolution records the drawing buffer. Exposure is the ACES filmic renderer setting.
- The audit captures use `SCENE_REVISION` `winter-cafe/105c306`, before the stair handrail correction. The current revision lives in `src/world/config.ts`. Advance it for geometry, material, lighting or camera changes. Regenerate records for the desired aspect and resolution.
- [RGB comparison](artifacts/phase2a/comparison.json) against the six pre-refactor frames found at most 332 of 1,296,000 pixels changed per view (0.026%). The largest channel difference was 7 of 255. Mean absolute error stayed below 0.00012 channel units. Repeated still draws also show minor pixel variation. Reference images were visually checked for clipping, framing and UI.

## Implementation notes

`FrameScheduler` owns separate player, environment and draw deadlines. UI and an optional future media callback have independent switches. `setChannel('render', false)` stops drawing alone. Full suspension also stops simulation and animation while preserving the scene, renderer and pose. Hidden tabs skip frame tasks. Resuming resets deadlines, so the first delta is zero. Player deltas are bounded to 50 ms and environmental deltas to 100 ms to support the 15 FPS setting. Fractional deadlines allow 24 FPS on a 60 Hz clock. No media player or new world was added.

### Assets and Blender conventions

`createWorld` owns one `AssetLibrary`. The existing procedural scene requires no models or decoder downloads. GLTFLoader, KTX2Loader and SkeletonUtils load on demand. Vite packages Three’s Basis JavaScript and WASM locally. The browser fixture exercises real GLB parsing, PBR factors, a 4 × 4 UASTC KTX2 transcode in a worker, caching and disposal.

1. Work in metres and apply transforms in Blender. Export glTF 2.0 GLB with the exporter’s Y-up conversion. Keep a stable local pivot. Use UV0 for the surface and unique, non-overlapping UV1 for a bake. Register walkable bounds and obstacles separately in world code. Loading or replacing visuals must leave the solver unchanged.
2. Use `await world.assets.loadModel(url)` for a fresh hierarchy sharing immutable geometry, materials and maps. Position and attach it explicitly. Call `world.assets.release(root)` when removing one instance. Edit a cloned material for a per-instance override. Dispose custom overrides you own. Refresh the cached shadow map when adding a caster.
3. Use `await world.assets.material({ maps, scale })` for new standard PBR surfaces. Base color (`map`) and emissive are sRGB. Normal, roughness, metalness and AO are data maps. Standalone maps follow glTF orientation (`flipY = false`). Match the encoded transfer function to the map role. Use `lightMap` for a linear-sRGB bake on UV1 and set `lightMapIntensity` explicitly if needed.
4. For normalized UV0, set `scale: { surfaceMetres: [3, 2], tileMetres: [0.5, 1] }` to repeat a half-metre by one-metre texture six times across and twice vertically. Omit scale if UVs already encode physical repetition. Lightmaps never inherit tiling. Prefer embedded GLB maps for model materials. Standalone textures accept normal image URLs or `.ktx2`.
5. Concurrent requests share the load. The source cache is keyed by URL, sampler variants by URL, color space and repeat. Shared assets stay resident until world disposal. Teardown releases model instances, geometry, materials, textures, instance buffers, skeletons, bitmaps, KTX2 workers, shadow and environment resources. Large production models, bake calibration, sustained memory pressure and device-specific format support remain to be evaluated.

## Reproduce

From the repository root run `npm.cmd run build`, then `npm.cmd run preview` if port 4173 is free. In another terminal use `npm.cmd test`, `npm.cmd run test:browser` and `npm.cmd run benchmark`. The benchmark suite refreshes `after.json`, the camera export and clean images. Local baselines in `.local/before/{A…F}.png` enable the optional comparisons. The archived before and partitioning runs stay separate. For a fair comparison keep browser, GPU, quality, resolution, motion settings and camera fixed. Retest on integrated hardware and other browsers before setting a performance budget.
