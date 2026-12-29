# L’hiver — World 01 development handoff

Updated 28 December 2026, Pacific time. Read [AGENTS.md](AGENTS.md) in full, then [DESIGN.md](DESIGN.md) and this file. Preserve the original brief and [floor plan](Cafe-Plan.svg). Use [src/world/config.ts](../src/world/config.ts) for the latest layout, seating and cameras. When changing the design, record the decision in DESIGN.md before updating this handoff.

## Start here

**The café is playable locally with five seats, B through F.** A is the standing entrance. The [production preview](http://127.0.0.1:4173/) was running at handoff. The latest visual change tilted the hearth camera up 2.9°. The outstanding test failure is in the field guide check for E. All five seats were reachable in Chromium.

Work from the repository root, `C:\Users\garok\OneDrive\Desktop\AmbienceGenerator`. At handoff, `main` and `origin/main` pointed to `c337176`. **The current scene, controls, tests and documentation include uncommitted changes.** Run `git status --short --branch` and inspect the diff before editing. A fresh checkout of that commit alone will miss this work.

- [tests/routes.ts](../tests/routes.ts) is untracked and required by both the browser suite and the standalone route. Preserve it with the implementation.
- The newer screenshots and [technical audit](../Winter-Cafe-Technical-Audit.pdf) are also untracked. The manifest and lockfile already contain a change to the `@types/node` range. Preserve existing work.
- This milestone is a local, desktop-first Three.js experience. There is no deployment, backend, authentication, audio or video playback. Media fields are placeholders. Genre and shuffle remain undecided.

## Unresolved test and next steps

1. **Fix the field guide assertion in [tests/world.browser.ts](../tests/world.browser.ts), currently line 153.** The green-lamp test selects `#seat-guide li` with `.last()`. F now comes after E, so the test reads the candlelit corner’s directions. The heading list passed, and a separate check matched all five descriptions to their seat records. The intended check passed when scoped to E by heading.

   ```ts
   const lamp = page.locator('#seat-guide li').filter({
     has: page.getByRole('heading', { name: 'By the green lamp', exact: true }),
   })
   await expect(lamp).toContainText('front window behind you')
   ```

2. Run the focused test with `npm.cmd run test:browser -- --grep "green lamp" --reporter=list`, then run the full suite. Expect 11 passes once the assertion is fixed. Keep the guide order and the separate F test. The standard full run refreshes screenshots and [browser-results.json](../artifacts/browser-results.json).
3. Reconcile the five-seat list with [DESIGN.md](DESIGN.md) and [README.md](../README.md), which still list B through E. Refresh [VERIFICATION.md](../VERIFICATION.md) and this handoff from the new results. Keep the dated record of older measurements distinct from current evidence.

## Latest checks

The handoff checks ran against the local production preview on 28 December. An isolated build and browser run wrote outputs to a temporary directory to preserve the repository’s saved reports and images.

| Check | Observed result |
| --- | --- |
| Strict TypeScript and Vite build | Passed. The new JavaScript and CSS matched the files served from `dist/` byte for byte. The current [tsconfig](../tsconfig.json) covers `src` and `vite.config.ts` only. |
| Physics | All 8 tests passed, including circular table rims, stair traversal, floor selection, gravity and rail blocking. |
| Standalone walk | All 14 waypoints reached. All 79 entries in [colliders.json](../artifacts/colliders.json) matched the live scene. |
| Playwright Chromium | **10 passed, 1 failed in 41.5 s.** The E guide selector above was the only failure. The separate F sit and Escape test passed. |
| Walking and seating | A → B → E → east stairs → C → down the same stairs → D passed. The circuit ended walking at D’s return point with no collision or application errors. |
| Controls and layout | Passed checks for prompt selection, stand and Escape, mouse capture refusal, blur, reduced motion, Battery saver, west wall and bar collisions, both aisles, stair clearance and the gallery rail. |

**Report history.** The saved [browser report](../artifacts/browser-results.json) shows 10/10 in 34.1 s starting at `2026-12-29T07:21:43.040Z`. It predates the F test and final D tilt. The later [runtime report](../artifacts/runtime-report.json) covers the B → E → C → D circuit. The separate hearth checks passed at 1440 × 900 and 960 × 729 after the tilt. F has its own test and capture outside the shared route.

The browser’s `walkRoute` advances the production physics at 120 Hz and checks arrival height. [scripts/verify-route.ts](../scripts/verify-route.ts) checks horizontal arrival using the saved collision data. Separate tests exercise real keyboard and pointer events. Blur is dispatched programmatically. Native app switching and a fully manual end-to-end walk are separate coverage gaps.

## Seat map and interaction rules

Positions below are safe standing returns in metres, ordered X, Y, Z. Each link opens a saved view. [config.ts](../src/world/config.ts) holds the seat names, prompts, directions, approaches, cameras, targets, interaction ranges and future media settings. The welcome count and field guide are generated from `SEATS`.

| View | Approach | Where to find it and what to preserve |
| --- | --- | --- |
| [A · Entrance](../artifacts/01-entrance-A.png) | `(0, 0, 5)` | Standing spawn looking north down the central aisle. |
| [B · The window table](../artifacts/02-window-B.png) | `(-3.57, 0, 3.65)` | North chair at the southwest table. Looks southeast through the front windows. |
| [C · Above the pages](../artifacts/03-gallery-C.png) | `(3.71, 3.3, -7.05)` | First gallery chair on the left from the landing. Looks along the rail toward the espresso bar. Keep the mug clear of the Stand button. |
| [D · By the fire](../artifacts/04-hearth-D.png) | `(-2.68, 0, -2.68)` | Left armchair, reachable straight from A. Keep the fire, mug and opposite armchair in frame. |
| [E · By the green lamp](../artifacts/11-green-lamp-E.png) | `(-3.57, 0, 5.05)` | South chair opposite B, front window behind the player. Higher view over the lamp and book toward the west street and bar. |
| [F · The candlelit corner](../artifacts/13-candlelit-F.png) | `(2.7175, 0, 4.385)` | Turn right at the entrance. The outer chair on the near side of the first long table looks across the café toward the bar, gallery and fire. |

- **D’s latest camera** stays at `(-1.73, 1.14, -3.45)`. The target is `(0.55, 1.04, -5.34)`. Raising its Y from 0.89 to 1.04 preserved the previous rightward framing. The coffee table stays at Z = −4.12. Compare the [smaller hearth capture](../artifacts/07-hearth-coffee.png).
- **F follows the furniture.** Its chair is derived from `HALL_TABLES[3]`. Recheck that reference if table order changes. Its camera is `(3.2375, 1.6, 4.295)` looking at `(-2.7, 0.81, -0.93)`.
- **Prompt selection** uses `nearestSeat` while walking, with less than 0.35 m vertical separation. B, E and F use 0.95 m from the chair footprint. The closer chair wins where B and E overlap. D uses 1.35 m from its armchair bounds, including the armrests. C uses 1.3 m from the standing approach.
- **Controls** live in [main.ts](../src/main.ts) and [controller.ts](../src/engine/controller.ts). WASD walks, Shift speeds up, and mouse, drag or arrows control the view. E or click sits. Escape or **Stand up** resumes walking at the safe approach with cleared velocity and canvas focus. Escape while walking pauses. Keep the repeat guard and protection against delayed pointer unlock. If focus is lost during the fade, remain paused. Reduced motion skips fades and bob and freezes fire and snow.

## Layout decisions to preserve

- **Shell and gallery.** Ground floor 14 × 12 m, ceiling 7 m. Y is up and north is −Z. The entrance is south, fireplace north, bar west and stairs east. The ground floor kept its length. Only the upper floor extends behind the fire. The gallery and stair moved 3.15 m north from the original plan. The gallery spans Z = −9.15…−5.15 at Y = 3.3. Its rail projects about 39 cm past the bookcase faces.
- **Upstairs.** The 18 east stair treads rise north from Z = 0.45 to −5.15. Keep the ramp, railing opening and landing aligned. The [three round tables](../artifacts/10-mezzanine.png) are 1.30 m across, with facing chairs, offset green lamps and circular collision bounds. Keep Z = −7.05 walkable behind them.
- **Main hall.** All four rectangular 2.25 × 0.85 m tables seat four each. The [left pair](../artifacts/13-left-tables.png) grew 0.90 m toward the centre, keeping the bar-side edge at X = −2.83. Maintain the 1.61 m central aisle and the [1.20 m gap between chair backs](../artifacts/05-cross-aisle.png) at Z = 1.15. The separate window table seats two, with 0.265 m to the sill. The former stair-side table stays removed. Z = 4.65 leads across the room to the stairs.
- **Corner windows.** Four [west arches](../artifacts/08-west-windows.png) overlook a [snowy crossroads](../artifacts/09-street-corner.png) shared with the south frontage. The middle two start above the opaque back bar. Keep the counter, wall and cabinetry solid. Outdoor geometry is scenery behind closed windows.

[architecture.ts](../src/world/architecture.ts) places the shell and furniture. [furniture.ts](../src/world/furniture.ts) builds the visible pieces and registers collision bounds through [builder.ts](../src/world/builder.ts). Update both together. [physics.ts](../src/engine/physics.ts) uses a 0.24 m radius, 1.72 m standing height and a continuous stair ramp. Pendants and shadows in [lighting.ts](../src/world/lighting.ts) follow the table layout.

## Local workflow

Use PowerShell at the repository root. This machine has Node 26.15.1, npm 11.21.3, Three.js 0.183.2, TypeScript 5.9.3, Vite 7.3.8 and Playwright 1.66.1. Dependencies and Chromium are installed. On a fresh checkout use `npm.cmd ci` and, if needed, `npx.cmd playwright install chromium`.

```powershell
git status --short --branch
npm.cmd test
npm.cmd run build
netstat.exe -ano | Select-String '127.0.0.1:4173 .*LISTENING'
# Start only if the preview is down
npm.cmd run preview
```

The build includes type checking. Preview serves `dist/`, so rebuild after source edits. For hot reload use `npm.cmd run dev` on port 5173. Browser tests expect the production preview on port 4173. In a second terminal run the following checks.

```powershell
npm.cmd run test:browser
# Refresh the collision snapshot after geometry changes before checking the standalone route
node scripts/inspect.mjs
npx.cmd tsx scripts/verify-route.ts
```

The browser suite writes to [artifacts/](../artifacts/). The inspection helper overwrites `inspection.png`, `performance.json` and `colliders.json`. The localhost-only [test page](http://127.0.0.1:4173/?test=1) exposes `window.__world` for snapshots, seat records, colliders, facing and routes. [playwright.config.ts](../playwright.config.ts) uses isolated Chromium with Direct3D 11 on Windows. The inspection helper assumes Windows. Earlier sandbox restrictions on Vite and Chromium required running those checks with approval.

## Open questions and later work

- **Performance.** The [saved entrance sample](../artifacts/performance.json) measured 59.5 fps, 107 draw calls and 229,322 triangles after 10 seconds at 1440 × 900, Balanced, 1× on an RTX 3060 Ti. The 60 fps cap limits what this tells us about spare capacity. The earlier Intel Arc run used an older layout. Preserve instancing and the cached PCF shadow map. The Direct3D shader precision warning `X4122` recurred without application errors.
- **Coverage.** Prioritize rapid sit/stand, real focus changes, resizing and a long seated session on a lower-powered GPU when changing those systems. Firefox and Safari remain unverified. Desktop keyboard and mouse are the supported controls.
- **Future worlds.** The technical audit describes an earlier three-seat snapshot. Its camera list, collider count and verification results have since changed. Its profiling, asset loading and world separation proposals remain suggestions. `Walker` still imports café-specific floor data, and `main.ts` owns scene-specific controls and quality settings.
- **Future media.** Visible seated views continue rendering the live scene. Hidden tabs skip world updates and rendering. If media is requested later, keep the 3D view available until a muted video fully covers it, suspend rendering during coverage and restore the live view on failure or stand. Keep music and ambience independent.
