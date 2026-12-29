# L’hiver — World 01 development handoff

Updated 29 December 2026, Pacific time. Read [AGENTS.md](AGENTS.md), [DESIGN.md](DESIGN.md) and this handoff. Preserve the original brief and [floor plan](Cafe-Plan.svg). Record design decisions in DESIGN.md before updating this file.

## Start here

**Phase 2A is complete locally. The next visual work starts at Camera D, the left fireplace armchair.** Finish and evaluate the hearth from that seat and the aisle before reusing improvements across the café. The art pass has not started. The café still uses procedural visuals. Preserve the existing layout, framing, navigation, seating and public UI.

- **Workspace.** Work at `C:\Users\garok\OneDrive\Desktop\AmbienceGenerator`. At handoff, `main` and `origin/main` pointed to `105c306`. Phase 2A, the subsequent railing fix, reports and artifact moves are in the **uncommitted working tree**. Check `git status --short --branch` and include untracked files in your review. A checkout of the commit alone omits this work.
- **Live build.** The [production preview](http://127.0.0.1:4173/) was listening at handoff. Use the [developer preview](http://127.0.0.1:4173/?dev=1) for diagnostics. The current scene revision is `winter-cafe/105c306-rail1` in [config.ts](../src/world/config.ts). Advance it for changes to geometry, materials, lighting or camera poses.
- **Latest fix.** [architecture.ts](../src/world/architecture.ts) interpolates the top of each of the nine brass stair posts between the actual handrail endpoints. Both ends of the walnut rail now meet the end posts. The stair ramp, 79 collision shapes and all seat poses stayed unchanged.
- **Evidence.** Start with pages 4–8 of the [Phase 2A audit](../Winter-Cafe-Technical-Audit-Phase-2A.pdf), [hearth measurements](../artifacts/phase2a/hearth.json) and [developer guide](../PHASE2A.md). The [Phase 1 audit](../Winter-Cafe-Technical-Audit-Phase-1.pdf) describes an older three-seat layout. A is the standing entrance. B through F are the five current seats.

## Next work at the fireplace

1. **Capture the current scene first.** At 1440 × 900, Balanced, 1×, walk straight from A until “Sink into the armchair” appears and press E. Confirm D in F3. Use reduced motion for stills, F4 for a clean PNG and F6 for all camera records. Save these under the current revision separately from the audit [D image](../artifacts/phase2a/reference/D.png) and [camera export](../artifacts/phase2a/cameras.json). Those predate the rail correction.
2. **Lock the framing.** D’s eye is `(-1.73, 1.14, -3.45)` m, looking at `(0.55, 1.04, -5.34)`. Keep the slight upward adjustment, rightward framing, 67° vertical FOV and exposure 1.12. The coffee table stays at Z = −4.12. Keep the mug, fire and opposite chair visible. Audit page 6 and `hearth.json → landmarks` give four projected points. Use the exported Three.js matrices. Walking yaw and pitch are stale when seated.
3. **Start with the firebox and surround.** The recess is a flat dark slab, the three logs are rods, and the stone shares a 256 × 256 plaster map. Test depth, charred log ends and distinct limestone at real scale. Preserve the opening and collision footprint. Then review indirect light, contact shadows, the nine flame planes and moving point light. Finish the mug, walnut edge and upholstery after the main forms read well. See [materials.ts](../src/world/materials.ts), [lighting.ts](../src/world/lighting.ts) and [furniture.ts](../src/world/furniture.ts).
4. **Compare before expanding.** Check D at 960 × 729 and 1920 × 1080 as well. The audit proposes a two-pixel tolerance for unchanged landmarks at 1440 × 900, three one-minute 60 FPS trials, and investigation if frame p99 exceeds 20 ms or gaps over 33.3 ms recur. Repeat five sit, suspend, resume and stand cycles. These are proposed checks for this machine.
5. **Reuse selectively.** Check the silhouette from A, the overhead view and staircase from C, and the diagonal view from F. Try shared wood and ceramics at B and E under both window and lamp light before applying them to the other tables. Keep the hearth’s baked lighting local.

## Verification and open issues

| Scope | Latest evidence |
| --- | --- |
| After the stair fix | Production build, strict TypeScript and all 14 unit tests passed. A focused Chromium run walked A → B → upstairs C → downstairs D, checked standing, blur and all 79 colliders against the saved snapshot. Inspected the rail from the floor and landing. The local check and images are under `.local/rail/` and are ignored by Git. |
| Before the stair fix | All 15 [browser tests](../artifacts/phase1/reports/browser-results.json), both benchmark and camera checks, and 14 standalone waypoints passed. The regular [circuit](../artifacts/phase1/reports/runtime-report.json) includes E between B and C. F has a separate test. The green-lamp assertion now finds E by heading. See [VERIFICATION.md](../VERIFICATION.md). |
| Audit baseline | Windows, headless Chromium, RTX 3060 Ti, ANGLE D3D11, Balanced at 1440 × 900. The audit covered six views and 30 runs, 20 at D. The one-minute seated run averaged 60.00 FPS, median 16.7 ms, p99 17.0 ms and maximum 21.0 ms. D submitted 83 calls and 223,636 triangles. The standing return near D has different counters. |
| Recovery | Five suspensions produced zero new draws and no animation advance. Each first resumed frame had zero simulation delta. Direct visits to D held 47 geometries and 15 textures. Visiting other seats first raised these to 62 and 26. Use identical routes for memory comparisons. |

- **Pacing.** One 24 FPS trial had a 166.6 ms interval. Three repeats peaked at 45.9, 42.0 and 42.0 ms. The cause remains unknown. Preserve the outlier and watch for recurrence. Chromium also logged Direct3D shader precision warning `X4122` without application errors.
- **Performance limits.** Uncapped runs reached the browser’s apparent 240 Hz ceiling. CPU time includes submission waits. GPU time comes from asynchronous WebGL queries and varied with test order. Neither establishes spare capacity on slower machines. Check an integrated GPU, Firefox, Safari and a long seated session before setting wider budgets.
- **Assets.** The loader tests use a tiny GLB and a 4 × 4 compressed texture. A production Blender asset, bake calibration, load time and sustained memory use still need validation. Media fields are placeholders. No playback, new world, backend or deployment has been implemented.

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
await window.__cafe.benchmark({ warmup: 120, samples: 3600, uncapped: false })
window.__cafe.setSeatedRate(null)
```

**Preserve the original evidence.** `npm.cmd run benchmark` runs [the standard suite](../tests/phase2a.bench.ts) for timings at A–D and references at A–F. It overwrites `after.json`, `cameras.json` and PNGs in [artifacts/phase2a](../artifacts/phase2a/). If `.local/before/` exists it also compares older frames and may rewrite `comparison.json`. Archive the audit files or use a separate output directory before rerunning. Intentional geometry changes can trip that comparison. The extended 30-run fireplace audit was a separate measurement session.
