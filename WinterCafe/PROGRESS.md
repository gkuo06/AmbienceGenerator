# L’hiver — World 01 development handoff

Updated 1 January 2027, Pacific time. Read [AGENTS.md](AGENTS.md), [DESIGN.md](DESIGN.md) and this handoff. Preserve the original brief and [floor plan](Cafe-Plan.svg). Record design decisions in DESIGN.md before updating this file.

## Start here

**Phase 2B.3G.1 is the current opt-in review.** Use the [west counter](../PHASE2B3G1.md) with Progressive. 3F remains the comparison build. The [3E fireside setting](../PHASE2B3E.md) remains the artistic reference. The [3C espresso master](../blender/authored/phase2b3c/Winter-Cafe-2B3C.blend) remains the approved interior. Keep it intact. The separate [3E r2 copy](../blender/authored/phase2b3e/Winter-Cafe-2B3E-r2.blend) carries the inset lamp into the offline reference. The interactive reading table, stacked logs and surface treatment live in the browser project. Use the independent Git working tree outside OneDrive. The original 2B.2 browser setting is still the default.

## Phase 2B.3G.1 · 1 January 2027

- [West at 60 FPS](http://127.0.0.1:4173/?hearth=progressive&quality=balanced&rate=60&counter=west) · [Comparison](http://127.0.0.1:4173/?hearth=progressive&quality=balanced&rate=60) · [Audit](../Winter-Cafe-Technical-Audit-Phase-2B.3G.1.pdf) · [Measurements](../Winter-Cafe-Technical-Audit-Phase-2B.3G.1.json) · [Reproduction](../blender/phase2b3g1/README.md)
- The 14 door fronts, stone slab, brass, glass and two tiers replace the earlier counter. The room, service equipment, stools, controls and colliders stay put. The original 3C master remains the offline reference. The new working copy and selection file are protected locally.
- Across 30 Intel Arc minutes the largest median GPU increase was 0.28 ms. The maximum addition was five draws and 20,798 triangles. The BC7 increase was 1.67 MiB. All ten Progressive captures match the pre-edit build. West preserves the Camera D PNG exactly.
- **CONDITIONALLY APPROVE.** The close-up p99 was 18.7 ms against 18 ms. Qualify the second computer and investigate shorter pacing misses before adding to the service area. Keep the local evidence, prior approved editions and shared baseline separate. No publication accompanied this review.

## Phase 2B.3F · 31 December 2026

- [Runtime guide](../PHASE2B3F.md) · [Technical audit](../Winter-Cafe-Technical-Audit-Phase-2B.3F.pdf) · [Data](../Winter-Cafe-Technical-Audit-Phase-2B.3F.json) · [Qualification](../blender/phase2b3f/README.md) · [Test record](../artifacts/phase2b3f/verification.json)
- Try [Progressive Balanced](http://127.0.0.1:4173/?hearth=progressive&quality=balanced&rate=60) or [Automatic](http://127.0.0.1:4173/?hearth=progressive&quality=auto&limit=high&rate=60). **Settings** controls quality, the Automatic ceiling and 60, 30 or 24 FPS while seated. Walking still targets 60. Use [the live comparison](http://127.0.0.1:4173/?hearth=fireside) for 3E.
- A real entrance poster covers shader preparation. The safe room costs 7.57 MiB, then 6.96 MiB upgrades five surfaces. Fresh-process navigation reached first paint in 0.80 s and full detail in 6.92 s, down from 6.54 and 28.02 s. A new context in a warm browser opens the completed layout in 1.81 s. The earlier path allowed movement through interim furniture sooner.
- On integrated Arc at 1440 × 900, fixed Balanced delivered 60.00 FPS seated and 59.97 walking. The 1080p seat reached 60 by rendering 1517 × 853. The 30 FPS seat sustained 29.98 FPS for 30 minutes with stable renderer counts. Reducing seat cadence lowered measured GPU work per second. Electrical savings are unknown.
- **Conditionally approve.** Keep the default. Repeat on the other computer, trace long gaps and address the limited GPU margin before broadening the room. The approved 3E r2 file reopened unchanged. Source remains uncommitted, the dry run stopped, and no shared assets were published.

## Phase 2B.3E · 31 December 2026

- [Art and engineering study](../PHASE2B3E.md) · [Matched viewer](../artifacts/phase2b3e/compare.html) · [Native seat](../artifacts/phase2b3e/release/C-D.png) · [Illustrated review](../Winter-Cafe-Technical-Audit-Phase-2B.3E.pdf) · [Data](../Winter-Cafe-Technical-Audit-Phase-2B.3E.json)
- Choose `?hearth=fireside` on loopback for the live setting or `?hearth=still` for the fixed local effects. Existing `?hearth=expanded` is the control. The two chairs, bay placements, player camera and collisions are unchanged. New work includes the rounded walnut table, reading objects, rug, continuous herringbone, log support, layered flame, steam and localized lighting.
- The live seat averaged 59.96 FPS on integrated Intel Arc at 1440 × 900 Balanced, DPR 1. The median GPU sample was 12.53 ms. The 15-minute seat held steady renderer counts. A fresh process needed 28.46 seconds to reach a finished live draw. The short 1080p seat averaged 50.01 FPS. A 551.97 ms Chromium GPU discovery call overlapped one separate 550.8 ms diagnostic gap. Other long intervals remain unresolved.
- **Conditionally approve.** Keep the study optional. Address first-use latency, stair and rug depth and second-device pacing before a wider conversion. Follow the [Windows procedure](../blender/phase2b3e/README.md) and preserve both offline masters. There is no shared exchange baseline. No new area has been started.

## Phase 2B.3D.1 · 31 December 2026

- [Study and decision](../PHASE2B3D1.md) · [Visual comparison](../artifacts/phase2b3d1/compare.html) · [Technical audit](../Winter-Cafe-Technical-Audit-Phase-2B.3D.1.pdf) · [Measured runs](../artifacts/phase2b3d1/primary/trials.csv)
- The browser defaults to 2B.2. C is the corrected 3D experiment. D and E use shared GPU-compressed surfaces, placement lighting and direct light from the existing fire. E adds just the other chair and bay 04.
- Estimated material texture memory measured by the study fell from 98.54 MiB in C to 77.79 MiB in D. E reached 82.48 MiB. The browser downloads more data for UASTC. Second-machine qualification and the source handoff remain open. No wider integration was started.

## Phase 2B.3D · 31 December 2026

- [Shelf lamp revision](../artifacts/phase2b3d/compare.html#lamp) · B and C now load v2. Removed the projecting ledge, fitted the 29.5 cm lamp between the books and rebaked local light. The pair uses 18,290 triangles. [Packed working copy](../blender/authored/phase2b3d/Hearth-study-v2.blend).

### Original v1 study

- [Real-time proof of concept](../PHASE2B3D.md) · [Technical audit](../Winter-Cafe-Technical-Audit-Phase-2B.3D.pdf) · [Matched frames](../artifacts/phase2b3d/compare.html) · [Rebuild](../blender/phase2b3d/README.md)
- The default room remains 2B.2. On localhost use `/?hearth=geometry` or `/?hearth=baked`. The new pair uses 18,362 triangles, two draws and a shared atlas. The 3C master remains the source. The [packed study](../blender/authored/phase2b3d/Hearth-study-v1.blend) is a separate reduced edition.
- On Intel Arc, C averaged 59.99 FPS at D and 59.94 FPS walking. Estimated texture memory grew by 29.85 MiB. See the [18 trials](../artifacts/phase2b3d/study/runs.csv) for p99 and isolated stalls. Retain the workflow for study and revise the texture budget before expanding.
- TypeScript, production build, 22 unit tests and 22 functional browser tests passed. A–F, 79 colliders, seated lifecycle and both stair directions were checked. The [local verification record](../artifacts/phase2b3d/verification.json) distinguishes the existing uncommitted 3C work and absent exchange baseline. No publication or next phase.

## Phase 2B.3C · 31 December 2026

- The west bar now has a three-group machine, paired grinders, hand brew equipment, two-tier pastry case, new stone and cabinetry, shelf stock and original printed artwork. Three rounds of studies informed the final Cycles views.
- Reopening matched all 14,269 inherited mesh objects, all 13 existing camera poses and the 122-light rig. The archived replacement set numbers 154. The 3C [inventory](../artifacts/phase2b3c/master-check.json) has 319 new placements and 56 packed images across the full edition. The [isolated rebuild](../artifacts/phase2b3c/rebuild-check.json) matched 29 fields.
- The [transfer plan](../artifacts/phase2b3c/handoff-readiness.json) includes the new master and ten source plates. Local integrity passed. The dry run stopped at uncommitted source changes. Confirm a shared baseline before switching computers. Keep a full independent copy in addition to the exchange.

## Earlier furnished baseline

**Phase 2B.3B is complete in a separate Blender scene.** For the previous state, use a named copy of the [furnished master](../blender/authored/phase2b3b/Winter-Cafe-2B3B.blend). The [visual index](../PHASE2B3B.md) links the [entrance comparison](../artifacts/phase2b3b/comparison-A.png), [hearth comparison](../artifacts/phase2b3b/comparison-D.png), [gallery](../artifacts/phase2b3b/cycles-C-1600x1000.png), six detail renders and [ten-page audit](../Winter-Cafe-Technical-Audit-Phase-2B.3B.pdf). The browser remains at `winter-cafe/hearth-2b2-v1`. The local Vite preview will show the older furniture.

## Phase 2B.3B completed · 29 December 2026

- **Preservation.** The original 3A master and its reconstructed baseline passed SHA-256 checks. The [3B handoff ZIP](../blender/authored/phase2b3b/Winter-Cafe-2B3B-handoff.zip) contains 102 verified members. Compare its [receipt](../artifacts/phase2b3b/handoff.json) after copying. Git excludes the archive, masters and sources. Follow the [sync guide](../blender/phase2b3b/README.md) and [manifest v1](../artifacts/phase2b3b/asset-manifest.v1.json). Keep the 3A ZIP separately.
- **Art pass.** A pair of upholstered lounge chairs, 24 bentwood chairs, four stools and nine tables share the approved layout. Ten cases hold 1,321 books using 48 reusable bindings. Individual settings add original illustrated covers and page text, cups, foam, pastries, writing tools, spectacles, pottery and greenery. The new third-party assets are CC0 wool bouclé and a croissant scan.
- **Verification.** The [saved scene](../artifacts/phase2b3b/master-check.json) contains 26 packed file-backed images. All six café cameras, the earlier detail camera, the lighting and 6,575 protected meshes matched 3A. [Rebuilding in isolation](../artifacts/phase2b3b/rebuild-check.json) reproduced the geometry and placements on the same host. Four rounds of previews and [nine final Cycles renders](../artifacts/phase2b3b/final.json) were inspected. Cross-machine results remain open.
- **Next work.** Evaluate the 2B.3C palette, contrast and shadow distribution against the supplied reference at A, D and C before changing any camera. Recurring book titles, procedural foliage, the illustrative globe, static flames and the simple exterior remain visible. Any browser transfer needs lower-detail assets, material baking and renewed validation. The 2,647,846 placed triangles in the new collections are offline counts. No new runtime benchmark was taken.

## Phase 2B.3A source and recovery

**Phase 2B.3A is an offline Cycles lighting and materials study.** See the [audit](../Winter-Cafe-Technical-Audit-Phase-2B.3A.pdf), [rebuild guide](../blender/phase2b3a/README.md), [entrance comparison](../artifacts/phase2b3a/comparison-A.png) and [hearth comparison](../artifacts/phase2b3a/comparison-D.png). Six study pairs precede the final renders. The browser and its performance baseline remain at 2B.2.

The 2B.1 and 2B.2 work is committed in `315dad7`. This checkout lacked the earlier ignored Blender files. A separate recovery used the exporter, checksum-verified textures and the existing authoring scripts. Treat that recovery as a reconstruction. Keep the [packed master](../blender/authored/phase2b3a/Winter-Cafe-2B3A.blend) and [handoff archive](../blender/authored/phase2b3a/Winter-Cafe-2B3A-handoff.zip) backed up independently of Git. The historical status below describes the previous session.

## Phase 2B.3A completed · 29 December 2026

- **Review the final renders.** [A · Entrance](../artifacts/phase2b3a/cycles-A-1920x1080.png) and [D · Hearth](../artifacts/phase2b3a/cycles-D-1440x900.png) are the 3A lighting references. The [milestone record](../PHASE2B3A.md) links the studies, sources and measurements.
- **Visual development.** Six paired studies addressed bright tables, balcony floor overhang, glare in the aisle, opaque glass rims, porcelain facets and flame shape. The final pass added warmer embers and corrected the cup and saucer contact.
- **Delivery.** The revised eight-page audit follows the Phase 2B.2 template. The verified 55-file ZIP includes the revised PDF, scripts, texture inputs, recovered scene, final master and renders. Git ignores the ZIP and both Blender files.
- **Continuing the art pass.** Open a named copy of the final master. Running `studio.py -- final` rebuilds from the recovery and overwrites the scripted output. The earlier exporter starts from the procedural room. Keep both sets of reference renders intact.
- **Open work.** The upholstery, repeated book rows, street detail and static flames still limit realism. Browser transfer remains a proposal. No new runtime performance measurements were taken.

## Phase 2B.2 handoff

**Phase 2B.2 fireplace reconstruction and the authored asset round trip are implemented and verified locally.** See the [milestone record](../PHASE2B2.md), [authoring pipeline](../blender/phase2b2/README.md), [evidence report](../artifacts/phase2b2/REPORT.md) and [technical audit](../Winter-Cafe-Technical-Audit-Phase-2B.2.pdf). Camera D, layout, navigation, seating and all 79 colliders remain fixed. Performance remains qualified: authored p99 is 25.2-37.4 ms on Intel Arc, above the 20 ms investigation target.

- **Workspace.** Phase 2B.1 began at `2d61909`. Commit `315dad7` contains both Phase 2B.1 and Phase 2B.2. Check `git status --short --branch` for later work.
- **Live build.** The [production preview](http://127.0.0.1:4173/) serves the authored fireplace. Use the [developer preview](http://127.0.0.1:4173/?dev=1) for diagnostics. The scene revision is `winter-cafe/hearth-2b2-v1` in [config.ts](../src/world/config.ts). Advance it for future geometry, material, lighting or camera changes.
- **Visual baseline.** Original procedural geometry remains intact as the failure fallback and Phase 2B.1 export source. The original audit verified 67 files. This checkout lacked 14 generated or archived Blender pipeline files from that list. Keep the original checksum record separate from the reconstruction.
- **Evidence.** Start with pages 4–8 of the [Phase 2A audit](../Winter-Cafe-Technical-Audit-Phase-2A.pdf), [hearth measurements](../artifacts/phase2a/hearth.json) and [developer guide](../PHASE2A.md). The [Phase 1 audit](../Winter-Cafe-Technical-Audit-Phase-1.pdf) describes an older three-seat layout. A is the standing entrance. B through F are the five current seats.

## Phase 2B.1 results and handoff

- Blender **5.3.1** was found at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` and exercised with background Python. Cycles discovery reports the Intel Core Ultra 9 185H CPU and Intel Arc graphics through oneAPI. The reference renders use Eevee. This machine differs from the earlier RTX 3060 Ti audit machine.
- The generated [master](../blender/generated/winter-cafe-master.blend) contains **10,216 mesh objects / 228,685 triangles** in the eight requested collections, plus the five cameras. The GLB is approximately 7.15 MB and the packed master 5.19 MB. These reproducible binaries are ignored by Git; run `npm.cmd run blender:pipeline` after a fresh checkout.
- Every imported mesh passed transform/bounds checks; maximum world-bounds error was **0.000001982 m**. D uses a **24 mm vertical sensor / 18.130022 mm lens**, the exported world/projection matrices, and the original 0.055–90 m clipping interval. Coordinate conversion is applied once.
- The largest discrepancy from the supplied rounded 1440 × 900 landmarks was **0.551 pixels** (rounded upward). Against exact source projections, the maximum across all three profiles was **0.000132 pixels** (rounded upward). All four landmarks remain in frame at 1440 × 900, 1920 × 1080 and 2560 × 1080. See [alignment.json](../artifacts/phase2b1/alignment.json).
- Production build and strict TypeScript passed. **16 unit tests and 16 Chromium browser tests passed**, including the original circuit, production/exporter Camera D image parity and unchanged colliders. Fresh browser evidence is in [phase2b1/browser](../artifacts/phase2b1/browser/reports/browser-results.json), preserving the earlier audit files.
- The reference Blender render omits unsupported shader flames, snow particles, halo sprites, hemisphere/PMREM fill and fog. The transferred material textures and light rig are a starting point; color/lighting equality is not claimed. No art pass, GI bake, revised furniture or media work was added.

The commands `blender:probe`, `blender:export`, `blender:build`, `blender:cameras`, `blender:render` and `blender:verify` are available through npm. `blender:pipeline` runs the complete sequence. Rebuilding overwrites the generated master, so copy it to an authored source location before making artistic edits. Keep original geometry and cameras as the alignment reference.

## Phase 2B.2 results and next work

- The separate authored master has 413 fireplace meshes / 49,876 triangles. The optimized GLB has 25,798 triangles, 11 material primitives and a 4.85 MB download. It includes limestone molding, individual firebricks, soot, grate/brass, split timber, bark, end grain, checks, char, embers and ash. Photographed bark/timber maps are CC0; sources and checksums are documented.
- Cycles 5.3.1 device trials selected CUDA on the RTX 4080 Laptop GPU. Final D 1440 x 900, D 1920 x 1080, detail 1600 x 1200, A and ultrawide references are saved. The browser uses Intel Arc through ANGLE D3D11. Do not compare its timings directly with the historical RTX 3060 Ti audit.
- D's actual exported pose and projection remain unchanged. All four rounded reference landmarks meet 2 px; the maximum exact Blender/Three.js difference is 0.000132 px rounded upward. Verify the actual source matrices rather than seated walking yaw/pitch.
- Final TypeScript/build, 20 unit tests and 19 browser tests passed. Five extra motion-enabled D recovery cycles passed with stable resident resources and zero first-resume simulation delta. Missing GLB fallback and real authored-resource disposal are tested.
- Three matched one-minute runs per variant show 83 -> 92 draw calls and 223,636 -> 247,658 submitted triangles at D. Authored p99 is 29.0, 37.4 and 25.2 ms; original p99 is 25.6, 22.2 and 20.7 ms. Tail spikes remain unresolved. A profiled shadow-off check saved 0.73 ms median GPU time but did not remove them. Keep the raw results and investigate browser/OS/GPU stalls before claiming stable 60 FPS.
- Preserve `blender/baselines/phase2b1/` and named backups of `blender/authored/phase2b2/`. Phase 2B.1 regeneration cannot write to the authored path. The explicit Phase 2B.2 author command rebuilds its scripted master, so save manual revisions separately first.
- Further furniture/ceramic work belongs to the next artistic phase. No unrelated furnishings, room redesign, music, video or new world was added here. Use `fireplace:benchmark` for current comparisons; historical benchmark commands can overwrite old evidence unless explicitly isolated.

## Verification and open issues

| Scope | Latest evidence |
| --- | --- |
| Phase 2B.3B | [Preservation](../artifacts/phase2b3b/preflight.json), [reopened master](../artifacts/phase2b3b/master-check.json), [rebuild](../artifacts/phase2b3b/rebuild-check.json), [comparison plates](../artifacts/phase2b3b/comparison.json) and [handoff](../artifacts/phase2b3b/handoff.json). |
| Phase 2B.3A | [Final Cycles runs](../artifacts/phase2b3a/final.json), [packed scene and pose checks](../artifacts/phase2b3a/master-check.json), [matched-frame measurements](../artifacts/phase2b3a/comparison.json) and [eight-page audit](../Winter-Cafe-Technical-Audit-Phase-2B.3A.pdf). |
| Phase 2B.2 | [20 unit / 19 browser checks](../artifacts/phase2b2/verification.json), [five recovery cycles](../artifacts/phase2b2/recovery-five-cycles.json), [alignment](../artifacts/phase2b2/alignment.json), [six minute runs](../artifacts/phase2b2/performance/results.json) and [tail investigation](../artifacts/phase2b2/performance/assessment.json). |
| After the stair fix | Production build, strict TypeScript and all 14 unit tests passed. A focused Chromium run walked A → B → upstairs C → downstairs D, checked standing, blur and all 79 colliders against the saved snapshot. Inspected the rail from the floor and landing. The local check and images are under `.local/rail/` and are ignored by Git. |
| Before the stair fix | All 15 [browser tests](../artifacts/phase1/reports/browser-results.json), both benchmark and camera checks, and 14 standalone waypoints passed. The regular [circuit](../artifacts/phase1/reports/runtime-report.json) includes E between B and C. F has a separate test. The green-lamp assertion now finds E by heading. See [VERIFICATION.md](../VERIFICATION.md). |
| Audit baseline | Windows, headless Chromium, RTX 3060 Ti, ANGLE D3D11, Balanced at 1440 × 900. The audit covered six views and 30 runs, 20 at D. The one-minute seated run averaged 60.00 FPS, median 16.7 ms, p99 17.0 ms and maximum 21.0 ms. D submitted 83 calls and 223,636 triangles. The standing return near D has different counters. |
| Recovery | Five suspensions produced zero new draws and no animation advance. Each first resumed frame had zero simulation delta. Direct visits to D held 47 geometries and 15 textures. Visiting other seats first raised these to 62 and 26. Use identical routes for memory comparisons. |

- **Pacing.** One 24 FPS trial had a 166.6 ms interval. Three repeats peaked at 45.9, 42.0 and 42.0 ms. The cause remains unknown. Preserve the outlier and watch for recurrence. Chromium also logged Direct3D shader precision warning `X4122` without application errors.
- **Performance limits.** Uncapped runs reached the browser’s apparent 240 Hz ceiling. CPU time includes submission waits. GPU time comes from asynchronous WebGL queries and varied with test order. Neither establishes spare capacity on slower machines. Check an integrated GPU, Firefox, Safari and a long seated session before setting wider budgets.
- **Assets.** Tests now cover both the fixture GLB/KTX2 paths and the authored fireplace's actual PBR textures, cache reuse, failure fallback and disposal. Multi-hour memory behavior and low-end/mobile hardware remain unverified. Media fields are placeholders; no playback, new world, backend or deployment was added.

## Implementation decisions

- [main.ts](../src/main.ts) coordinates modes and transitions. [hud.ts](../src/hud.ts) and [settings.ts](../src/settings.ts) handle the public controls and preferences. [config.ts](../src/world/config.ts) owns spawn, floor queries, stair dimensions and seat records. [physics.ts](../src/engine/physics.ts) uses a 0.24 m radius, 1.72 m standing height and a continuous stair ramp.
- [FrameScheduler](../src/engine/scheduler.ts) separates player simulation, animation, WebGL, UI and an optional media callback. Full suspension preserves the pose and resources while UI controls stay available. Standing restores drawing. Balanced and High default to 60 FPS, Battery saver to 30.
- [AssetLibrary](../src/assets/library.ts) belongs to the world. Load GLB and KTX2 on demand, share immutable resources and release instances when removed. Use metres, sRGB color and emissive maps, raw data maps and non-overlapping UV1 for linear lightmaps. Keep collision shapes independent of loaded visuals. Refresh cached shadows when casters change.
- Keep [global instancing](../src/world/builder.ts) by geometry and material. The five-region trial added 9–57 draw calls across A–D without a consistent frame-time gain. At D it saved 9,808 triangles but raised calls from 83 to 113. The experimental path was removed.

## Seating and layout to preserve

The coordinates are standing feet in metres, ordered X, Y, Z. The links show earlier views. The live `SEATS` records drive prompts, the field guide and the welcome count.

| View | Approach | Where to find it and what to preserve |
| --- | --- | --- |
| [A · Entrance](../artifacts/phase1/images/01-entrance-A.png) | `(0, 0, 5)` | Standing spawn looking north down the central aisle. |
| [B · The window table](../artifacts/phase1/images/02-window-B.png) | `(-3.57, 0, 3.65)` | North chair at the southwest table. Looks southeast through the front windows. |
| [C · Above the pages](../artifacts/phase1/images/03-gallery-C.png) | `(3.71, 3.3, -7.05)` | First gallery chair on the left from the landing. Looks along the rail toward the espresso bar. Keep the mug clear of the Stand button. |
| [D · By the fire](../artifacts/phase1/images/04-hearth-D.png) | `(-2.68, 0, -2.68)` | Left armchair, reachable straight from A. Keep the fire, mug and opposite armchair in frame. |
| [E · By the green lamp](../artifacts/phase1/images/11-green-lamp-E.png) | `(-3.57, 0, 5.05)` | South chair opposite B, front window behind the player. Higher view over the lamp and book toward the west street and bar. |
| [F · The candlelit corner](../artifacts/phase1/images/14-candlelit-F.png) | `(2.7175, 0, 4.385)` | Turn right at the entrance. The outer chair on the near side of the first long table looks across the café toward the bar, gallery and fire. |

- B, E and F use 0.95 m from each chair footprint. The nearer chair wins where ranges overlap. D uses 1.35 m from its armchair footprint. C uses 1.3 m from its approach. All require less than 0.35 m of vertical separation. F follows `HALL_TABLES[3]`.
- E or click sits. Escape or **Stand up** resumes walking at the safe approach with cleared velocity and canvas focus. Escape while walking pauses. Preserve the repeat guard, delayed pointer-unlock handling, blur release and drag/arrow fallback. Reduced motion skips fades and bob and freezes fire and snow.

- **Shell and gallery.** Ground floor 14 × 12 m, ceiling 7 m. Y is up and north is −Z. The entrance is south, fireplace north, bar west and stairs east. The ground floor kept its length. Only the upper floor extends behind the fire. The gallery and stair moved 3.15 m north from the original plan. The gallery spans Z = −9.15…−5.15 at Y = 3.3. Its rail projects about 39 cm past the bookcase faces.
- **Upstairs.** The 18 east stair treads rise north from Z = 0.45 to −5.15. Keep the ramp, railing opening and landing aligned. The [three round tables](../artifacts/phase1/images/10-mezzanine.png) are 1.30 m across, with facing chairs, offset green lamps and circular collision bounds. Keep Z = −7.05 walkable behind them.
- **Main hall.** All four rectangular 2.25 × 0.85 m tables seat four each. The [left pair](../artifacts/phase1/images/13-left-tables.png) grew 0.90 m toward the centre, keeping the bar-side edge at X = −2.83. Maintain the 1.61 m central aisle and the [1.20 m gap between chair backs](../artifacts/phase1/images/05-cross-aisle.png) at Z = 1.15. The separate window table seats two, with 0.265 m to the sill. The former stair-side table stays removed. Z = 4.65 leads across the room to the stairs.
- **Corner windows.** Four [west arches](../artifacts/phase1/images/08-west-windows.png) overlook a [snowy crossroads](../artifacts/phase1/images/09-street-corner.png) shared with the south frontage. The middle two start above the opaque back bar. Keep the counter, wall and cabinetry solid. Outdoor geometry is scenery behind closed windows.

## Run and verify locally

Use PowerShell from the root. Dependencies and Playwright Chromium are installed here. For a fresh checkout see [README.md](../README.md). Preview serves `dist/`, so rebuild after source edits.

```powershell
git status --short --branch
npm.cmd test
npm.cmd run build
netstat.exe -ano | Select-String '127.0.0.1:4173 .*LISTENING'
# Start only if the preview is down
npm.cmd run preview
```

In a second terminal run `npm.cmd run test:browser`. The [localhost test page](http://127.0.0.1:4173/?test=1) exposes `window.__world`. Its route helper steps the production solver at 120 Hz and checks height. After collision changes, run `node.exe scripts/inspect.mjs` before `npx.cmd tsx scripts/verify-route.ts`. The latter reads [colliders.json](../artifacts/phase1/reports/colliders.json). Browser and inspection outputs go to the Phase 1 [images](../artifacts/phase1/images/) and [reports](../artifacts/phase1/reports/) folders.

On the developer preview, F3 toggles diagnostics, F4 saves a UI-free PNG, F6 exports cameras, F7 cycles seated 60/30/24/15/auto, F8 suspends or resumes 3D and F9 starts or cancels an uncapped benchmark. For a matched one-minute test, enable motion, sit at D, keep the tab visible and run these console commands.

```js
window.__cafe.setSeatedRate(60)
await window.__cafe.benchmark({ warmup: 180, durationMs: 60000, uncapped: false })
window.__cafe.setSeatedRate(null)
```

**Preserve the original evidence.** `npm.cmd run benchmark` runs [the standard suite](../tests/phase2a.bench.ts) for timings at A–D and references at A–F. It overwrites `after.json`, `cameras.json` and PNGs in [artifacts/phase2a](../artifacts/phase2a/). If `.local/before/` exists it also compares older frames and may rewrite `comparison.json`. Archive the audit files or use a separate output directory before rerunning. Intentional geometry changes can trip that comparison. The extended 30-run fireplace audit was a separate measurement session.
