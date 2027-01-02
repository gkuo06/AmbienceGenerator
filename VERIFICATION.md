# World 01 — verification record

## Phase 2B.3G.1 · 1 January 2027

[West guide](PHASE2B3G1.md) · [Audit](Winter-Cafe-Technical-Audit-Phase-2B.3G.1.pdf) · [Build hashes and timing groups](Winter-Cafe-Technical-Audit-Phase-2B.3G.1.json)

- **Build and unit tests** — TypeScript passed. 34 tests passed. All 57 build hashes match.
- **Browser regression** — 41 passed including navigation, fallback and disposal.
- **Support and timing** — 19 utility tests, 345 checks and 6 injected faults passed.
- **Handoff and recovery** — 23 handoff and 7 preservation tests passed.
- **Artwork** — 130 verified locally. R2 matches 56 images and 80 matrices.
- **Parent baseline** — 126 files and 101 stored objects verified. Four local additions.

Hardware trials used private-desktop Chromium on Intel Arc, 1440 × 900, DPR 1 and Balanced at 60 FPS. The ten pre-edit and rebuilt controls matched exactly on the same device. All ten west views and three native High pairs use matching matrices. The offline series uses original 3C. The release and support replay retain 79 colliders and all five seat records. The review checks 345 relationships and catches all six injected failures. No screenshot threshold changed.

At the glass West reached 20.9, 17.4 and 18.7 ms p99. The primary 558.1 ms pause at D has no trace. Separate 533–562 ms stalls in both versions overlapped Chromium’s CollectDawnInfo near 120 seconds. The shorter misses remain unresolved. The walking trace recorded 545.9 ms, the West close-up 532.6 ms and Progressive close-up 561.9 ms. Their GPU collection calls lasted 543.6, 541.7 and 561.2 ms. Starts were 119.586, 119.666 and 119.648 s after the recorded harness start. Absolute clock drift stayed below 0.13 ms with no reported loss, visibility change, new network resources, shader links, uploads or readbacks during those probes. The close West probe observed 13 draws over 20 ms. Four included one browser callback interval over 20 ms. The instrumented p99 was only 17.7 ms. A joinery-only diagnostic also reached 20.9 ms p99 without any display. Removing the glass alone cannot establish a fix. Preserve the earlier 3F evidence and qualify the short misses independently.

The second device is pending. Preserve raw runs outside Git. Use the [Windows procedure](PHASE2B3G1.md#qualify-a-second-computer) with the same release files and an unused local destination.

## Phase 2B.3F · 31 December 2026

[Guide](PHASE2B3F.md) · [Checks and named browser cases](artifacts/phase2b3f/verification.json) · [Hardware record](artifacts/phase2b3f/qualification.json) · [Audit JSON](Winter-Cafe-Technical-Audit-Phase-2B.3F.json) · [Proof check](artifacts/phase2b3f/audit-check.json)

- TypeScript and the production build passed. All 48 outputs matched the [timed build](artifacts/phase2b3f/build.json) by SHA-256. The production scripts, styles and HTML passed the local-path scan. All 34 unit checks and 38 invisible browser cases passed with no skips or retries. Functional runs contribute no hardware timings.
- Browser checks include cameras A–F, navigation, collisions, stairs in both directions, sitting, standing, live effects and old modes. The new tests exercised delayed shader and geometry readiness, retries, missing fireplace or lightmap, corrupt KTX2, unavailable compression, dual surface failure, shared texture replacement and disposal, navigation cancellation, bad settings, resize and WebGL loss and restoration.
- The [placement replay](artifacts/phase2b3f/visual/supports.json) retained 180 earlier relationships, checked 11 contacts and the five-log stack, and rejected six deliberate faults. All 56 comparison frames across eight modes and seven poses matched the reference world and projection matrices and collider records. Balanced preserved the inset lamp and shelf pixel for pixel.
- [Three rotations](artifacts/phase2b3f/primary/) of eight one-minute trials used real Intel Arc D3D11 Chromium in the background at 1440 × 900, DPR 1 on AC. [Startup](artifacts/phase2b3f/boot/) includes 36 observations. The 38 shorter resolution observations use actual drawing-buffer dimensions. The [30-minute seat](artifacts/phase2b3f/endurance/soak.json) and [12 returns](artifacts/phase2b3f/repeat/lifecycle.json) held stable resources. [Real tab hiding](artifacts/phase2b3f/native/hidden.json) and manual suspension submitted zero frames. A [trace](artifacts/phase2b3f/trace/B-Walk-2.json) explains two specific overlaps. Several untraced intervals over 500 ms remain open.
- All 23 simulated handoff, seven preservation, eight placement and four power-history tests passed. The earlier inventories verified 15 and eight files respectively. Deep verification passed for 126 protected files. Blender 5.3.1 opened 3B, 3C and 3E r2 with 46, 56 and 56 packed images. The r2 digest, packed image decoding, external dependencies and A/D/F transforms passed independently. Existing public assets, 326 earlier evidence files, the 3E JSON and 11 PDFs matched preflight.
- Local tracking showed main at 6484efa with existing work, zero ahead or behind the cached upstream. No missing or conflicting objects were reported. Handoff status recorded 1,356,655,865 pending outgoing bytes, zero restore bytes and no receiving receipt. The dry send stopped at the dirty source gate. No cloud publication, baseline, deployment or Git change was requested from the handoff tools.
- The local end-to-end run of `npm.cmd run runtime:qualify -- --suite quick` produced eight cases and an identical build. Second-computer performance remains pending. Run the [Windows procedure](blender/phase2b3f/README.md) on matching source and assets. Keep the active worktree independent of OneDrive.

### Additional diagnostic checks

The [Automatic walk](artifacts/phase2b3f/trace-auto/C-Walk-2.json) and [Balanced walk](artifacts/phase2b3f/trace/B-Walk-2.json) both recorded a long GPU capability query near 120 seconds after harness initialization. The two specific overlaps were 562.5 and 550 ms intervals. The traces had no reported loss or quality changes. Other long intervals remain unresolved. The [evidence index](artifacts/phase2b3f/README.md) separates these runs from the principal averages.

The [qualification schema tests](blender/phase2b3f/test_benchmark.py) passed all three cases. The original timed observations stored CDP samples in the processor field. The reconstructed CPU identity matches all 36 startup records. All 68 original trial digests and every recorded performance value were unchanged. A [second local launcher run](artifacts/phase2b3f/launcher/verified/qualification.json) independently confirmed the corrected processor and activity fields in eight cases.

## Phase 2B.3E · 31 December 2026

[Checks and named browser tests](artifacts/phase2b3e/verification.json) · [Visual study](PHASE2B3E.md) · [Release inventory](artifacts/phase2b3e/release.json) · [Material ledger](artifacts/phase2b3e/textures.csv) · [Audit data](Winter-Cafe-Technical-Audit-Phase-2B.3E.json)

- TypeScript and the production build passed. All 26 application and 32 hidden browser tests passed, with zero skips or retries. Tests include A–F, real keyboard and pointer movement, collisions, the gallery stairs, seating and standing, repeated loading, disposal, missing geometry and maps, texture retries, motion settings, page suspension and reload after context restoration. Headless functional timings are excluded from performance claims.
- The [physical replay](artifacts/phase2b3e/release/supports.json) checked 180 carried relationships, 11 new measured supports and the revised five-log stack. Six deliberate placement errors were rejected. Eight legacy placement tests and four power history tests passed. All 18 browser poses and colliders match across eight sets. The largest of four landmark errors is 0.551 px rounded up. Across 12 poses the offline world matrix elements agree within 0.000001. The viewer passed checks for 120 images plus two wide and 16 motion frames.
- The [18 final one-minute measurements](artifacts/phase2b3e/qualified/primary/trials.csv) used a real Intel Arc D3D11 window on a private Windows desktop at 1440 × 900, Balanced, DPR 1. The [power record](artifacts/phase2b3e/qualified/power.json) shows AC throughout. The [pre-finish series](artifacts/phase2b3e/primary/trials.csv) is separate. The live seat reached 59.96 FPS with median GPU 12.53 ms and typical p99 17.0 ms. The [15-minute check](artifacts/phase2b3e/endurance/soak.json) kept allocations stable and still registered 42 gaps over 33.3 ms. The [independent trace](artifacts/phase2b3e/trace/C-Walk-2.json) ties one 550.8 ms event to GPU discovery. Other pauses, the third static seated minute, fresh-process load cost and 1080p performance remain open. Second-machine qualification is pending.
- All 23 isolated handoff tests and seven preservation tests passed. The retained release and new catalog verified. The deep check covered 126 artistic files and reopened 3B and 3C with 46 and 56 packed images. The [3E edition](artifacts/phase2b3e/reference/edition.json) was independently reopened with 56 matching images and zero transform error. The local status has no missing approved assets, uncovered files or accepted baseline. The dry send stopped on the dirty source tree. No transfer was made.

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
