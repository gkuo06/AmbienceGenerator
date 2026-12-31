# World 01 — verification record

## Phase 2B.3D.1 · 31 December 2026

Use the [verification record](artifacts/phase2b3d1/verification.json), [physical checks](artifacts/phase2b3d1/physical/validated/placement.json), [runtime inventory](artifacts/phase2b3d1/textures.csv) and [trial data](Winter-Cafe-Technical-Audit-Phase-2B.3D.1.json). The primary performance matrix ran on an invisible D3D11 desktop. Headless Chromium supplied functional tests only. All 27 browser tests, 25 application tests, 23 handoff tests, seven preservation tests, eight placement cases and four simulated power histories passed. All 180 measured relationships passed after face sampling recovered four overhanging book supports. The 36 accepted AC runs retain their long intervals. Six superseded originals are labeled in the [power history](artifacts/phase2b3d1/primary-power.json). Two [trace correlations](artifacts/phase2b3d1/timing-evidence.json) identify a half-second GPU capability query in Chromium. The original 3D figures below describe v1. This experiment starts from the corrected v2 lamp.

## Phase 2B.3D · 31 December 2026

For the [v2 shelf lamp](artifacts/phase2b3d/compare.html#lamp), TypeScript, the production build, 22 unit tests and three targeted browser tests passed. Checked the GLB vertices, five matched camera poses, the [packed v2 file](artifacts/phase2b3d/v2/working-edition.json) and 125 local handoff files. The v1 benchmark remains the performance record.

The [v1 verification record](artifacts/phase2b3d/verification.json) covers the production build, strict TypeScript, 22 unit tests, 22 functional browser tests, seven preservation tests and 23 simulated handoff tests. New checks cover visibility, late disposal, missing model and map recovery, lower graphics quality, stairs both ways and the seated lifecycle. All 79 collider records and A–F transforms match. Four D landmarks remain within 0.56 px.

The [primary measurements](artifacts/phase2b3d/study/comparison.json) use real D3D11 rendering on an invisible desktop. The [raw runs](artifacts/phase2b3d/study/runs.csv) include initial loading, GPU queries and frame gaps. [Cycles references](artifacts/phase2b3d/reference/renders.json) use the unchanged 3C room. Correctness tests run headless and contribute no timing claims. See [PHASE2B3D.md](PHASE2B3D.md) for the decision and [reproduction instructions](blender/phase2b3d/README.md).

## Phase 2B.3B · 29 December 2026

The [preflight](artifacts/phase2b3b/preflight.json) verified the 3A and recovery masters, 16 source images, the earlier ZIP, both camera exports and the reference frames. The [versioned manifest](artifacts/phase2b3b/asset-manifest.v1.json) covers 34 checked files. All 26 file-backed images in the [reopened edition](artifacts/phase2b3b/master-check.json) are packed. The scene has no external library links.

- All six café camera transforms and the old detail camera matched the original. Maximum world matrix error against A–F exports was 1.94 × 10⁻⁷ rounded upward. The stored light records, 104 active lights, color settings and 6,575 protected mesh records matched. Chair origins and tabletop levels met a 0.01 mm tolerance. The geometry checks cover selected collections and supports. They do not establish that every smaller prop is intersection-free.
- The [second build](artifacts/phase2b3b/rebuild-check.json) ran in a new directory and Blender process on the same computer. All 25 compared fields matched, including geometry, UVs, assignments and placements. Blender file bytes differed. Cross-device rendering remains unverified.
- [Final runs](artifacts/phase2b3b/final.json) used Blender 5.3.1, OptiX on the RTX 3060 Ti and 16-bit PNG. A took 82.5 s at 1920 × 1080, D took 64.9 s at 1440 × 900 and C took 41.4 s at 1600 × 1000. Reviewed four preview rounds, six detail images, [matched comparisons](artifacts/phase2b3b/comparison.json) and all ten [audit pages](artifacts/phase2b3b/audit-check.json).

No browser source or runtime assets changed. This phase used offline checks only. Browser results below remain historical.

## Phase 2B.3A · 29 December 2026

The [offline master](blender/authored/phase2b3a/Winter-Cafe-2B3A.blend) reopened in Blender 5.3.1 with Camera A active and all 16 file-backed images packed. All six camera world matrices matched their pre-edit values. The independent [reopen check](artifacts/phase2b3a/master-check.json) compared A and D against the archived Three.js matrices after coordinate conversion.

| View | Final output | Render time | Maximum matrix element error |
| --- | --- | ---: | ---: |
| [A · Entrance](artifacts/phase2b3a/cycles-A-1920x1080.png) | 1920 × 1080 | 73.8 s | 1.30 × 10⁻⁷ |
| [D · Hearth](artifacts/phase2b3a/cycles-D-1440x900.png) | 1440 × 900 | 60.7 s | 1.19 × 10⁻⁷ |

The [final run](artifacts/phase2b3a/final.json) used OptiX on an RTX 3060 Ti with a 256-sample ceiling. Times exclude construction. The [comparison record](artifacts/phase2b3a/comparison.json) contains PNG hashes and display-luma percentiles. The [recovery checks](artifacts/phase2b3a/recovery/geometry.json) cover 10,216 exported meshes. The [reconstructed fireplace](artifacts/phase2b3a/recovery/authored-geometry.json) matches the original mesh and triangle counts. Binary identity with the unavailable master remains unverified.

The [revised audit](Winter-Cafe-Technical-Audit-Phase-2B.3A.pdf) passed page-count, US Letter size and text-boundary checks. All eight pages were visually reviewed. The 55-file archive passed its ZIP integrity test and the bundled PDF matched the standalone copy. Browser results below remain the Phase 2B.2 measurements.

## Phase 2B.2 addendum - 29 December 2026

The authored fireplace round trip is implemented. Final strict TypeScript and production build passed; **20 unit tests and 19 browser tests passed**, with no failed, skipped or flaky cases. Five additional motion-enabled Camera D sit/suspend/resume/stand cycles held the camera, produced zero suspended draws/animation advance, resumed with zero simulation delta, restored safe walking and kept resident resources stable. [Verification summary](artifacts/phase2b2/verification.json), [browser results](artifacts/phase2b2/browser/reports/browser-results.json), [five-cycle evidence](artifacts/phase2b2/recovery-five-cycles.json).

All 67 recorded original baseline/evidence files retain their SHA-256 values. The separate authored master contains 413 fireplace meshes / 49,876 triangles; the runtime GLB contains 25,798 triangles and is approximately 4.85 MB. Original source geometry and all 79 colliders remain intact. The original visible fireplace is restored if loading fails. Actual resource disposal, material channels and unchanged matrices are covered by browser tests.

Camera D alignment remains below 0.000132 pixels, rounded upward, against exact source projection across 1440 x 900, 1920 x 1080 and 2560 x 1080. All four rounded landmarks meet the two-pixel requirement. Cycles D comparison/cinematic, detail, entrance A and ultrawide renders were inspected, with previews and refinements recorded. [Complete report and artifacts](artifacts/phase2b2/REPORT.md).

Performance is qualified: three one-minute original runs measured p99 25.6 / 22.2 / 20.7 ms; three authored runs measured 29.0 / 37.4 / 25.2 ms on Intel Arc. D increases from 83 to 92 calls and 223,636 to 247,658 triangles. A supplementary shadow-off profile reduced median GPU work by 0.73 ms but did not eliminate tail spikes. The 20 ms p99 target is not met; the intermittent stall cause remains unresolved. [Raw runs](artifacts/phase2b2/performance/results.json), [investigation](artifacts/phase2b2/performance/assessment.json). The records below remain historical.

## Phase 2B.1 addendum — 29 December 2026

Strict TypeScript and the production build passed after adding export-only collection metadata and separate Blender development tools. All **16 unit tests and 16 Chromium browser tests passed**. The added browser check compares the actual seated production Camera D frame to the isolated exporter and checks all 79 colliders against the Phase 1 snapshot. The original navigation, focus-release, seating, scheduler and asset-loading tests remain included. New [browser evidence](artifacts/phase2b1/browser/reports/browser-results.json) and [runtime circuit](artifacts/phase2b1/browser/reports/runtime-report.json) are stored separately; the records below remain the historical Phase 2A results.

Blender 5.3.1 background import, camera construction and Eevee rendering succeeded. All 10,216 imported mesh transforms/bounds and 228,685 triangles passed validation. Camera D passed the two-pixel landmark threshold at 1440 × 900, 1920 × 1080 and 2560 × 1080. See the [Phase 2B.1 report](artifacts/phase2b1/REPORT.md), [geometry check](artifacts/phase2b1/geometry.json) and [camera check](artifacts/phase2b1/alignment.json). These are geometry/projection checks; supported light/material rendering differs from the Three.js reference as documented.

## Phase 2A record

Verified locally on 29 December 2026 against the optimized production build.

**Running preview:** http://localhost:4173/  
**Restart:** `npm run preview` from the project root. After source changes, run `npm run build` first. See [README.md](README.md) for installation and Windows PATH instructions.

## Observed results

| Check | Result |
| --- | --- |
| TypeScript strict type check | Passed |
| Vite production build | Passed. Initial app and Three.js chunks total about 658 kB, 177 kB gzip. The GLB and KTX2 loader chunk and Basis decoder files load on demand. |
| Physics tests | 8 passed, including circular collision bounds at the gallery tables |
| Chromium browser tests | 15 passed in 42.8 seconds on the optimized build |
| Scheduling, timing and resource tests | 6 passed, including hidden-tab recovery, fractional rates and missing or disjoint GPU timers |
| Benchmark and reference suite | 2 passed. A, B, C and D were timed with motion enabled. Live camera matrices matched the exported poses at B through F. |
| Developer tools | F3 overlay, F4 PNG, F6 JSON, F7 rate controls, F8 suspend/resume, F9 cancellation, resize, input freeze and disabled ordinary-preview controls passed. |
| Asset fixtures | GLB parsing, cached independent instances, PBR material and lightmap channels, KTX2 worker transcode, disposal and unchanged collision data passed. |
| West wall | Walked up to the solid bar and west window sill. Both stopped movement at their expected edges. Inspected the snowy intersection through the west and south glazing. |
| Window chairs | Both prompts follow the nearer chair and disappear farther into the aisle. Reached the new seat directly from the entrance, sat using both E and click, and stood using both Escape and Stand. Verified the welcome count and field guide. |
| Production preview | Rendered the café at `http://127.0.0.1:4173/` |
| Circulation | Walked both sides of the central aisle, both ways between chair backs in both columns and through the former stair table location. All 14 standalone route waypoints passed with the refreshed collision data. |
| Gallery | Verified three round tables, six facing chairs, a clear rear walkway, the first chair from the stairs and a railing that blocks movement less than half a metre beyond the bookcase faces. |
| Hearth | Held W from the entrance until the armchair prompt appeared and pressed E to sit. Confirmed the prompt on both sides of the chair and its absence farther down the aisle. |
| Furniture | Four chairs at each main table and two at the window table. The left tables span X = −2.83 to −0.58. The nearest window chair clears the sill by 0.265 m. |
| Application console errors / uncaught exceptions | None in the complete route test |
| Standing entrance and five seated camera views | Captured and visually inspected |
| Safe stand positions | B, C, D, E and F returned to walking with canvas focus and no collision or resume prompt |
| Stair traversal | Ascended from ground to Y=3.3; returned to Y=0 through the same stair |
| HUD / cursor / fixed seated camera | Verified in the seating circuit and the separate F check |
| Escape / focus release | Escape stood from the gallery after transient activation expired. Holding Escape at B allowed movement. A separate press paused. Blur cleared keys and velocity. |
| Mouse capture refusal | Simulated rejection on standing. Drag look and keyboard movement remained available. |
| Reduced motion | Fades disabled; preference applied; sit/stand remained functional |
| Battery saver | Setting applied, 0.8 render scale verified |

The complete circuit followed **A → B → E → east stair → C → east stair → D**. The deterministic route uses the production collision and gravity solver at 120 Hz through actual open floor and stair waypoints. Separate live browser input checks exercised W/D movement, mouse look, E, click-to-sit, Escape, and the Stand button. Focus-release assertions dispatch the browser’s blur event to the production event handler.

The browser circuit and standalone route share waypoints in `tests/routes.ts`. The window-to-stair leg now crosses the room directly at Z = 4.65. The cross-aisle test follows two lines 0.20 m either side of the aisle centre to check walking clearance.

## Captured views

- [Welcome screen](artifacts/phase1/images/00-welcome.png)
- [A — standing entrance](artifacts/phase1/images/01-entrance-A.png)
- [B — southwest window table](artifacts/phase1/images/02-window-B.png)
- [C — espresso bar from the gallery](artifacts/phase1/images/03-gallery-C.png)
- [D — hearth armchair](artifacts/phase1/images/04-hearth-D.png)
- [E — by the green lamp](artifacts/phase1/images/11-green-lamp-E.png)
- [F — candlelit corner](artifacts/phase1/images/14-candlelit-F.png)
- [Espresso bar view at the reference size of 1084 × 879](artifacts/phase1/images/12-espresso-view.png)
- [Cross-aisle facing the stairs](artifacts/phase1/images/05-cross-aisle.png)
- [Cross-aisle between the widened tables facing the bar](artifacts/phase1/images/13-left-tables.png)
- [Gallery at the reference size of 960 × 729](artifacts/phase1/images/06-gallery-overlook.png)
- [Fire, coffee and opposite armchair at 960 × 729](artifacts/phase1/images/07-hearth-coffee.png)
- [West windows and espresso bar](artifacts/phase1/images/08-west-windows.png)
- [Snowy street corner](artifacts/phase1/images/09-street-corner.png)
- [Round tables from the mezzanine landing](artifacts/phase1/images/10-mezzanine.png)
- [Visually inspected source floor plan](artifacts/phase1/images/floor-plan.png)

The six [clean captures](artifacts/phase2a/reference) show the live 3D room without the HUD. No obvious near-plane clipping was seen. [RGB comparison](artifacts/phase2a/comparison.json) and [seated camera JSON](artifacts/phase2a/cameras.json) record the visual checks.

## Performance observations

See the [Phase 2A performance report](PHASE2A.md) for the full before-and-after data and the five-region experiment. In the final capped circuit the standing return at D measured 60 FPS with 88 calls and 225,752 triangles. The separate seated D benchmark used the actual armchair pose, which submitted 83 calls and 223,636 triangles. The older entrance sample below predates Phase 2A.

The Direct3D shader compiler emitted a floating-point precision warning while compiling Three.js’s environment-map shader. The scene rendered successfully, and the application error collection was empty. The earlier deprecated shadow-filter setting was replaced with the supported PCF setting.

The [browser suite](artifacts/phase1/reports/browser-results.json) and [final circuit](artifacts/phase1/reports/runtime-report.json) are current. The [earlier capped entrance sample](artifacts/phase1/reports/performance.json) remains available for context.

## Known limits

- Visual and interaction testing used isolated Chromium. Firefox, Safari, touch input, and older integrated GPUs have not been tested. The milestone targets desktop keyboard and mouse.
- Furniture, street façades, fire and snow are intentionally procedural first-version assets. The exterior is a view through closed glazing; exploration is inside the café.
- No video, music, other audio, account system, database, monetization or deployment was introduced.
