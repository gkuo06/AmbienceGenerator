# L’hiver · World 01

A traversable winter bookshop café built with Three.js, TypeScript, and Vite, with a Blender-authored limestone fireplace and a procedural room. The reading gallery sits above and behind the fireplace. Arched windows along the entrance and espresso bar look onto two snowy streets that meet outside the southwest corner. All runtime assets are served locally; no external network services, audio or video are required.

## West counter and pastry display · Phase 2B.3G.1

[West counter](http://127.0.0.1:4173/?hearth=progressive&quality=balanced&rate=60&counter=west) · [Same room before](http://127.0.0.1:4173/?hearth=progressive&quality=balanced&rate=60) · [Guide](PHASE2B3G1.md) · [Illustrated audit](Winter-Cafe-Technical-Audit-Phase-2B.3G.1.pdf) · [Hardware results](Winter-Cafe-Technical-Audit-Phase-2B.3G.1.json)

Choose Explore, walk toward the fire and turn left. The local experiment adds an oiled walnut front, dark stone, a brass rail and a two-level pastry case. The existing espresso equipment, route and seats remain. The default link still opens 2B.2. Run `npm.cmd run west:qualify -- --suite quick` for a short hardware check on Windows. See the [workshop](blender/phase2b3g1/README.md) for the source edition and contact tests.

## Progressive entrance and seated efficiency · Phase 2B.3F

[Automatic](http://127.0.0.1:4173/?hearth=progressive&quality=auto) · [Balanced](http://127.0.0.1:4173/?hearth=progressive&quality=balanced&rate=60) · [30 FPS at a seat](http://127.0.0.1:4173/?hearth=progressive&quality=balanced&rate=30) · [24 FPS at a seat](http://127.0.0.1:4173/?hearth=progressive&quality=balanced&rate=24) · [Runtime guide](PHASE2B3F.md) · [Review](Winter-Cafe-Technical-Audit-Phase-2B.3F.pdf) · [Data](Winter-Cafe-Technical-Audit-Phase-2B.3F.json)

The loopback experiment opens the same fireside setting with compact initial textures and a Camera A poster. Adjust quality and seated frame rate in **Settings**. Use [the saved setting](http://127.0.0.1:4173/?hearth=progressive) on later visits. The frame-rate choice only applies once seated. The public default and [live 3E comparison](http://127.0.0.1:4173/?hearth=fireside) remain available. See [measurement instructions](blender/phase2b3f/README.md) for the separate Windows qualification.

## By the fire · Phase 2B.3E

[Open the live slice](http://127.0.0.1:4173/?hearth=fireside) · [Hold the effects still](http://127.0.0.1:4173/?hearth=still) · [Matched views](artifacts/phase2b3e/compare.html) · [Study](PHASE2B3E.md) · [Audit](Winter-Cafe-Technical-Audit-Phase-2B.3E.pdf) · [Reproduce](blender/phase2b3e/README.md)

After `npm.cmd run build`, use `npm.cmd run preview`. Click **Come inside**, walk to the near edge of the rug and press **E** when the armchair prompt appears. **Stand up** returns to the approach. Mode letters are local to each audit. The baseline for this study is [3D.1 expanded](http://127.0.0.1:4173/?hearth=expanded). The [default](http://127.0.0.1:4173/) remains 2B.2. Run `node blender/phase2b3e/viewer.mjs` in a second terminal to [use the divider](http://127.0.0.1:4188/phase2b3e/compare.html).

## Resource and placement study · Phase 2B.3D.1

[Results and limits](PHASE2B3D1.md) · [Compare the five versions](artifacts/phase2b3d1/compare.html) · [Technical audit](Winter-Cafe-Technical-Audit-Phase-2B.3D.1.pdf) · [Second computer](blender/phase2b3d1/README.md) · [Hardware data](Winter-Cafe-Technical-Audit-Phase-2B.3D.1.json)

The default stays at 2B.2. On the local preview use [D · optimized](http://127.0.0.1:4173/?hearth=optimized) to inspect the corrected pair with GPU compression, or [E · expanded](http://127.0.0.1:4173/?hearth=expanded) to include the second chair and the fitted bay beneath the stair. The older comparisons below remain available.

## Local browser study · Phase 2B.3D

The [fireside experiment](PHASE2B3D.md) converts one upholstered chair and one fitted bay. Run `npm.cmd run build` and `npm.cmd run preview` from the independent checkout. Open [A · original](http://127.0.0.1:4173/), [B · authored geometry](http://127.0.0.1:4173/?hearth=geometry) or [C · local bake](http://127.0.0.1:4173/?hearth=baked). Use one tab at a time. The selector is restricted to loopback and no study assets are requested by default.

[Audit](Winter-Cafe-Technical-Audit-Phase-2B.3D.pdf) · [Matched frames and shelf revision](artifacts/phase2b3d/compare.html) · [Blender recipe](blender/phase2b3d/README.md) · [Run data](artifacts/phase2b3d/study/runs.csv)

## Latest offline milestone · Phase 2B.3C

The [espresso bar](PHASE2B3C.md) brings the three-group machine, grinders, porcelain and glass pastry display into the furnished Blender café. Review the [room](artifacts/phase2b3c/cycles-F-1600x1000.png), [workstation](artifacts/phase2b3c/cycles-Station-1920x1080.png) and [technical audit](Winter-Cafe-Technical-Audit-Phase-2B.3C.pdf). Use the [authoring guide](blender/phase2b3c/README.md) for the packed edition and new source plates. The playable scene remains at Phase 2B.2.

## Phase 2B.3B

The offline [furniture and environmental realism study](PHASE2B3B.md) includes the [authored scene](blender/authored/phase2b3b/Winter-Cafe-2B3B.blend), [ten-page audit](Winter-Cafe-Technical-Audit-Phase-2B.3B.pdf), entrance and hearth comparisons, gallery view and six details. See the [transfer guide](blender/phase2b3b/README.md) for ignored assets and the verified rebuild. The browser still displays the playable Phase 2B.2 scene.

## Phase 2B.3A

The [architectural lighting study](PHASE2B3A.md) is complete in Blender Cycles. Review the [entrance](artifacts/phase2b3a/cycles-A-1920x1080.png), [hearth](artifacts/phase2b3a/cycles-D-1440x900.png) and [eight-page technical audit](Winter-Cafe-Technical-Audit-Phase-2B.3A.pdf). The [Blender guide](blender/phase2b3a/README.md) covers the packed scene, source textures and reproduction steps.

The local browser still displays Phase 2B.2. Running the preview below will show the playable café with the authored fireplace.

## Run locally

Requires a current Node.js LTS installation (22.12+ or 24+) and a desktop browser with WebGL 2.

```sh
npm install
npm run dev
```

Development URL: **http://localhost:5173**

For the optimized build used during verification:

```sh
npm run build
npm run preview
```

Open the [normal preview](http://127.0.0.1:4173/) or [local developer preview](http://127.0.0.1:4173/?dev=1). Both servers bind only to this machine. Nothing is deployed.

### Phase 2A developer controls

On the developer preview or the loopback Vite development server, press **F3** to toggle live diagnostics. **F4** saves a clean PNG. **F6** exports all five cameras. **F7** cycles seated rendering through 60, 30, 24, 15 FPS and automatic. **F8** suspends or resumes 3D. **F9** runs or cancels a benchmark with the application cap lifted. Browser refresh limits still apply.

See [Phase 2A](PHASE2A.md) for the before-and-after measurements, batching experiment, camera conventions, asset workflow and console controls.

### Phase 2B.1 Blender interoperability

Run `npm.cmd run blender:pipeline` to export the existing world, construct the Blender master, render Camera D at three resolutions and verify alignment. Blender is discovered locally; `BLENDER_PATH` can select a specific executable. The [pipeline guide](blender/README.md) documents individual commands, coordinate conventions and transfer limitations. The [technical report](artifacts/phase2b1/REPORT.md) links the Three.js frames, Blender frames and overlays.

Phase 2B.1 commands retain the original procedural environment as the interoperability baseline. Development scripts, master files and high-resolution source assets stay outside the browser bundle.

### Phase 2B.2 authored fireplace

The live café loads a fireplace-only GLB through `AssetLibrary`, with the original procedural fireplace retained as a failure fallback. Camera D, the room layout and all collision shapes are preserved. The [milestone record](PHASE2B2.md), [authoring pipeline](blender/phase2b2/README.md) and [evidence report](artifacts/phase2b2/REPORT.md) cover the Blender scene, PBR bakes, Cycles references, alignment and matched performance runs. The original ignored Blender masters were absent from this checkout. The [Phase 2B.3A guide](blender/phase2b3a/README.md) documents their scripted recovery. The optimized GLB and attribution notice remain in `public/assets/fireplace/`.

If this PowerShell session has not picked up Node’s installation directory, first run:

```powershell
$env:Path = 'C:\Program Files\nodejs;' + $env:Path
```

`npm.cmd` can be used instead of `npm` if PowerShell blocks the npm script wrapper.

## Controls

- Click **Come inside**. WASD walks; mouse looks. Shift walks faster. There is no flight or jump.
- While walking, Escape releases the mouse and pauses movement. **Continue wandering** resumes.
- Arrow keys also look; dragging works if pointer lock is unavailable.
- Approach a seat and press **E**, or click when its prompt appears. While seated, **Stand up** or Escape returns you to the approach point and resumes walking immediately.
- The book icon opens the field guide. The sliders icon opens quality, sensitivity, and reduced-motion settings.
- Losing focus or hiding the tab clears keys and velocity. Hidden tabs stop rendering. Seated views remain actual 3D scenes with a fixed camera.

### Places to sit

| ID | Place | Approach | View |
| --- | --- | --- | --- |
| A | Standing entrance | `(0, 0, 5)` | North, down the central aisle |
| B | Southwest window table | `(-3.57, 0, 3.65)` | Southeast toward the snowy street |
| C | First gallery chair on the left at the top of the stairs | `(3.71, 3.3, -7.05)` | Along the railing toward the espresso bar and windows |
| D | Left hearth armchair, accessible from the central aisle | `(-2.68, 0, -2.68)` | Fire, coffee mug and opposite armchair |
| E | By the green lamp, opposite B with the front window behind you | `(-3.57, 0, 5.05)` | Northwest across the open book toward the espresso bar and snowy street |
| F | Candlelit corner at the first right-hand table | `(2.7175, 0, 4.385)` | Diagonally across the hall toward the espresso bar |

At the window table the prompt follows the nearer chair. Choose **Sit by the window** for B or **Sit facing the espresso bar** for E.

Coordinates are metres, Y up. North is negative Z. All seat camera/target/prompt/approach/media/mix records are in `src/world/config.ts`. Media fields are null placeholders; no media implementation or genre/shuffle selection has been introduced.

## Architectural source

The original [brief](WinterCafe/AGENTS.md) and [floor plan](WinterCafe/Cafe-Plan.svg) remain untouched in `WinterCafe/`. The plan's 45 SVG units per metre map to `x = planX / 45 - 7`, `z = planY / 45 - 6`.

- The ground floor remains **14 × 12 m**, with a **7 m** ceiling over the hall.
- The **14 × 4 m** gallery runs from Z **−9.15 to −5.15** at **3.3 m** above the ground floor. The railing projects about **39 cm** beyond the bookcases.
- The east stair at X **5.27 to 6.89** rises from Z **0.45 to −5.15** over **18 visible treads** with a continuous collision ramp.
- Four west arches frame the espresso bar. The two middle windows start above its solid back wall and cabinetry.
- Four rectangular tables in the main hall seat four each. The window table seats two. The café also has two hearth armchairs, three round gallery tables with two facing chairs each and four bar stools.
- The central aisle is 1.61 m wide between tabletops. A 1.2 m cross-aisle between chair backs connects the bar side to the stair side. The approach to the stairs is open along the front windows.

## Code map

| File | Responsibility |
| --- | --- |
| `src/main.ts`, `src/hud.ts`, `src/settings.ts` | App modes, seat transitions, HUD and preferences |
| `src/engine/renderer.ts`, `camera.ts`, `scheduler.ts` | Renderer lifecycle and sizing, seat transforms, exports and frame tasks |
| `src/dev/` | Local diagnostics, benchmark and test bridge |
| `src/assets/` | Lazy GLB, KTX2, PBR maps, physical texture scales and disposal |
| `src/engine/controller.ts` | First-person input, pointer lock, mouse/keyboard look, focus release |
| `src/engine/physics.ts` | Gravity and capsule-style collision with a supplied floor query |
| `src/world/config.ts` | Revision, dimensions, spawn, floor and stair queries, seat records |
| `src/world/builder.ts` | Instanced primitive batching and box and cylinder collision bounds |
| `src/world/architecture.ts` | Shell, windows, gallery, stair, hearth and plan-based arrangement |
| `src/world/furniture.ts` | Reusable chairs, tables, shelves, lamps, cups, bar and plants |
| `src/world/materials.ts` | Seeded procedural wood, plaster, parquet, rug and sign textures |
| `src/world/exterior.ts` | Street, façades, lamps, trees and snow particles |
| `src/world/lighting.ts` | Warm/cool lighting, cached shadow, contact shadows and procedural fire |

## Performance choices

Static furniture, books, balusters and mouldings are instanced by shared geometry/material. Textures are small, generated once and reused. The scene uses one cached directional shadow map; the moving fire and snow cast no shadows. There are no post-processing passes, real-time reflections, external models, or large image downloads.

Balanced limits display density to 1.25× and about 1920 horizontal render pixels, with a 1024² shadow map. Battery saver uses 0.8×, no shadow map, 700 snow particles, and a 30 fps cap. High detail uses up to 1.75× and a 2048² shadow map. Reduced motion removes fades, head bob, and fire/snow animation. The standard mode caps rendering at 60 fps.

The updated entrance measured about 60 fps after warm-up at 1440 × 900 on an NVIDIA RTX 3060 Ti using Balanced and Chromium/Direct3D 11. Performance varies by device. Use Battery saver on slower devices. This milestone supports desktop keyboard and mouse.

## Verification

```sh
npm run typecheck
npm test
npm run build
npm run preview
# In another terminal, once only:
npx playwright install chromium
npm run test:browser
npm run benchmark
```

Physics tests check normalized movement, camera-relative direction, collision/tunnelling, stair ascent/descent, side-entry prevention, separate gallery/ground levels, gravity, and rail blocking. Browser tests use an isolated Playwright Chromium profile and the production preview, never the user’s personal browser session.

The circuit test advances the **production physics** at a fixed timestep through explicit waypoints. Separate tests exercise live WASD input, mouse movement, Escape, blur, reduced motion, and scene furniture collision. Test instrumentation is available only with `?test=1` on localhost and does not add traversal shortcuts to the normal UI.

The browser and inspection scripts write Phase 1 [images](artifacts/phase1/images/) and [reports](artifacts/phase1/reports/). Benchmarks and clean camera captures live in [Phase 2A](artifacts/phase2a/). See [VERIFICATION.md](VERIFICATION.md) for results and limitations.

## Deliberately deferred

Audio/music, videos, authentication, storage services, monetization, and deployment are outside this milestone. If seat videos are added later, the media player should suspend the renderer once an opaque video fully covers it, and keep music and ambience as separate tracks. The current implementation intentionally continues rendering the seated 3D environment.
