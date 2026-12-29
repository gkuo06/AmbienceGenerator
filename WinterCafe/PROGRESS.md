# L’hiver — development progress

Last updated: 28 December 2026, America/Los_Angeles. This is the continuation record for the next Codex session. Read [AGENTS.md](WinterCafe/WinterCafe/AGENTS.md) in full, then [DESIGN.md](DESIGN.md), then this file. AGENTS.md is unchanged and must not be edited.

## Current state

**World 01’s first playable implementation is complete and locally verified.** The two-story café is traversable, all three seats work, and the production build passes the recorded tests. No new implementation milestone has been requested or started. The current update creates the design and progress documents; it does not change application code or rerun the application test suite.

The production preview at **http://localhost:4173/** returned **HTTP 200** and the bookshop page during this documentation update. Recheck it in a new session rather than assuming the process survives. The development server uses **http://localhost:5173/**. Both bind to `127.0.0.1`; nothing has been deployed.

At the start of this documentation update, Git was on `main`, with a clean working tree at `a0cb33d` (`initial commit`). The application, references and existing verification records were already present. DESIGN.md and PROGRESS.md are the only intended changes in this update; no commit is being made. Check live Git status before subsequent work.

## Completed features

| Area | Implemented |
| --- | --- |
| Project | Vite + strict TypeScript + Three.js; dependencies and lockfile; local development and production preview scripts |
| Architecture | 14 × 12 × 7 m shell; full-width rear gallery at Y=3.3, Z=−6…−2; remaining hall double height; east stair with 18 visible treads; south arched glazing/entrance |
| Floor-plan arrangement | West espresso bar, north fireplace, bookcases, six café tables, three gallery desks, four stools, two hearth armchairs; clear central aisle |
| Procedural construction | Instanced primitive builder; reusable tables, curved chairs, armchairs, bookcases, books, lamps, cups, cabinetry and plants; generated wood/parquet/plaster/rug/sign textures |
| Movement | Camera-relative WASD, mouse pointer lock, Shift brisk walk, arrow-key look, drag fallback, gravity, circle/height collision, stair ramp and floor selection |
| Input safety | Escape pause/release, pointer-lock loss, blur and hidden-tab release; keys and velocity cleared; late lock-request handling |
| Seating | B window, C gallery, D hearth; in-range E/click prompt; short fade; fixed seated 3D camera; hidden exploration HUD; cursor release; safe stand approaches |
| Scene mood | Warm interior lights, amber pendants and green reading lamps, limestone hearth with procedural flames, cool snowy street with façades, trees and lamps |
| UI/accessibility | Welcome screen, quiet HUD, field guide, settings, visible focus, reduced-motion preference, graphics quality and look sensitivity |
| Runtime/performance | Instancing, shared geometry/textures, cached shadow map, frame caps, resolution limits, Battery saver, hidden-tab rendering pause and disposal routines |
| Evidence | Physics/browser suites, four designated camera captures plus welcome, runtime/performance reports, README and dated VERIFICATION record |

## Important decisions and fixes to preserve

- **The floor plan governs dimensions and direction.** North is −Z, stairs are east, bar west, fireplace north, entrance south. Furniture icons are schematic; use rectangular walnut tables and the specified chair style. See DESIGN.md for coordinates and source paths.
- **Seat records separate safe approaches from camera positions.** `src/world/config.ts` holds both plus prompts and reserved media/mix fields. Standing returns to the approach in paused mode, with no automatic mouse recapture.
- **Detailed geometry uses simple collision bounds.** The solver and procedural builder are separate from render mesh detail. The stair uses a hidden continuous ramp beneath the visible treads. Do not remove colliders to make a test route pass through furniture.
- **Escape is handled explicitly.** The first browser checks exposed reliance on browser-managed pointer-lock release. The controller now pauses directly on Escape and releases a late lock request if exploration has already stopped.
- **Focus follows visibility.** Seat/resume buttons are focused after the UI reveals them; focusing a hidden button had been ignored by the browser.
- **Armchair bounds include rotated armrests.** The live geometry uses collision width 1.36 m and depth 1.34 m, rather than the original 1.08 × 1.08 m bounds.
- **Route clearance matters.** The verified route goes around the front-right table/chairs and the stair newel. Useful ground-floor waypoints are `(0,0,4.02) → (3.4,0,4.02) → (3.4,0,3.35) → (4.9,0,3.35) → (4.9,0,4.1) → (6.05,0,4.1)`, then north up the stair. Traverse the gallery behind the chairs near Z=−4.2. Approach the hearth across Z≈−2.35 before moving into D’s approach. The full route is in `tests/world.browser.ts`.
- **The final hearth is less overexposed.** Dark soot backing, three crossed logs, smaller embers, fire light base 16, and alcove fill 18 replaced the earlier washed-out arrangement.
- **Use the supported PCF shadow setting.** The deprecated `PCFSoftShadowMap` setting was replaced with `PCFShadowMap`. Static shadow caching is intentional.
- **Settings are local presentation preferences.** `lhiver-settings` in localStorage is the only persistence; there is no account or backend.
- **Seated scenes still render.** The future video-cover rendering pause is only a design requirement for a later media player, not a feature already implemented.

## Last implementation verification

The final application checks were run on 28 December 2026 local time. The browser report stores its start as `2026-12-29T02:48:30.352Z`, which is the same evening in Los Angeles.

| Check | Last observed result |
| --- | --- |
| TypeScript / production build | Passed; approximately 578 kB JS / 153 kB gzip |
| Physics suite | 7 passed |
| Browser suite | 3 passed, 0 failed, 0 skipped, 0 flaky; 34.5 s |
| Complete route | A → B → east stair → C → same stair down → D passed |
| Seat lifecycle | Sit/stand at B, C, D; safe approach returns; no reported overlap at return positions |
| Input | Live W/D and mouse input, E, click-to-sit, Escape and Stand exercised |
| Blur handling | Dispatched blur cleared held keys, active movement and velocity; position remained fixed afterward |
| Reduced motion / graphics setting | Reduced-motion seating and absence of fades passed; Battery saver applied at 0.8 scale |
| Console errors | Final circuit recorded no application console errors or uncaught exceptions |
| Visual review | Welcome, A, B, C, D inspected; no obvious near-plane clipping in the designated views |
| Local preview | HTTP 200 after implementation and again during this documentation update |

The route test advances the **production collision/gravity solver** through waypoints at 120 Hz; it does not teleport between seats. It is not a fully manual end-to-end WASD walkthrough. The separate input test exercises actual browser keyboard/mouse input; its mouse-look assertion is conditional on acquiring pointer lock. The blur assertion dispatches an event to the production handler, rather than testing an operating-system app switch. Keep these evidence limits explicit.

Performance samples used Chromium with **Intel Arc integrated graphics through ANGLE/Direct3D 11**, **1440 × 900**, **Balanced**, **1× pixel ratio**. The warmed-up entrance sample was approximately **60 fps**, **83 draw calls**, **137,298 triangles**, before the final minor hearth revision. The final circuit’s returned hearth approach sample was approximately **60 fps**, **60 draw calls**, **131,904 triangles**. Camera culling changes counts. These are observations on one device, not a guaranteed minimum for all laptops or camera positions.

## Known issues and remaining uncertainty

No blocking gameplay defect remains in the verified routes and interactions. That does not establish that every position, browser or input path is bug-free.

| Item | Status and continuation guidance |
| --- | --- |
| Approved reference image unavailable | Local reference folder was empty; ChatGPT Library link was inaccessible. AGENTS.md explicitly allowed its visual-description fallback. Exact artwork fidelity remains unverified; compare if the image becomes available. |
| Direct3D shader warning | Recorded Three.js environment-map compilation warning `X4122` about floating-point precision. Rendering completed and the app error collection was empty. It remains an observed non-blocking warning; do not describe the console as warning-free or hide diagnostics to claim a fix. |
| Stale auxiliary collider snapshot | **Confirmed during this documentation review:** `artifacts/colliders.json` still contains 1.08 × 1.08 m armchair bounds, while current source uses 1.36 × 1.34 m. `scripts/verify-route.ts` consumes that file. Regenerate it with the inspection script against a freshly built preview before trusting the standalone route script. The passing browser circuit uses live scene colliders and is unaffected. |
| Broader browser/input coverage | Firefox, Safari, touch navigation and older integrated GPUs are untested. Drag-look fallback, native OS focus switching, repeated rapid seat transitions and resize/context-loss behavior need targeted checks if those areas are changed or issues are reported. |
| Inspection helper portability | `scripts/inspect.mjs` hard-codes Direct3D 11 and is currently a Windows-oriented helper. `playwright.config.ts` already applies that argument only on Windows. Adjust the helper when testing another OS. |
| Multi-world reuse incomplete | Components and seat records are reusable, but floor logic and some room placement remain World 01-specific. A general world loader/player is future work, not a completed feature. |
| Exterior exploration | Street geometry is visible through closed glazing; walking outside and opening the entrance are not implemented. This is the current interior-first scope. |

The default headless browser path was initially very slow and caused timeouts/weak movement samples. Switching the isolated test browser to full Chromium’s Direct3D path enabled the integrated GPU and produced the passing results. Do not treat those initial software/test-rendering failures as outstanding gameplay bugs, or assume the normal app needs special launch flags when browser hardware acceleration works.

## Next steps

These are continuation priorities, not a newly approved expansion of scope. No code work is currently underway.

1. **Establish the live baseline.** Read the three project documents, inspect Git status, and check whether the preview is running. Use the current source and final browser report as the baseline. Regenerate the stale collider snapshot if using the standalone route helper.
2. **Review the playable experience with the user’s feedback.** Prioritize room proportions, lighting/material quality, seating composition, and comfort of circulation. Compare the approved artwork if accessible. Preserve the plan orientation and usable aisle/stair approaches.
3. **Validate targeted edge cases.** On any movement/UI change, check native focus switching, pointer-lock refusal and drag fallback, rapid sit/stand/E/Escape actions, resize, rail/newel corners and furniture returns. Add regression tests for actual discovered failures rather than repeating implementation details.
4. **Expand compatibility/performance evidence as needed.** Check another browser or lower-powered GPU, longer seated sessions, and battery/high-detail modes. Record viewport, quality, renderer and camera with results. Keep existing instancing and shadow constraints during visual upgrades.
5. **Prepare reuse only when another world is requested.** Separate world-specific floor/collision configuration and app lifecycle responsibilities before adding World 02. Keep each seat’s interaction and future media configuration together.

Do not start AI video generation, music/audio integration, authentication, databases, monetization, paid services or deployment under this milestone. Video playback, independent audio tracks, and suspend/resume when video covers the scene are reserved future design only. Genre and shuffle remain undecided.

## Start, build and test

Workspace: `C:\Users\garok\OneDrive\Desktop\ambienceGenerator`.

The installed lockfile versions at this update are Three.js **0.183.2**, Vite **7.3.8**, TypeScript **5.9.3**, and Playwright **1.66.1**. The earlier session used Node **26.15.1** from `C:\Program Files\nodejs`. Preserve the lockfile; do not upgrade dependencies just to resume the project. Dependencies and the isolated Chromium test browser are already installed on this machine.

In PowerShell, if Node/npm are missing from PATH:

```powershell
$env:Path = 'C:\Program Files\nodejs;' + $env:Path
```

Use `npm.cmd` if PowerShell rejects the npm script wrapper. On a fresh checkout without dependencies, use `npm ci`. For development:

```sh
npm run dev
```

For the production preview and validation:

```sh
npm run typecheck
npm test
npm run build
npm run preview
```

Leave the preview running, then in another terminal:

```sh
# Only if the test browser is missing:
npx playwright install chromium
npm run test:browser
```

Browser tests expect an already-running preview at `http://127.0.0.1:4173`; they do not start it. The preview serves `dist/`, so source edits require another build. Ports 4173/5173 are strict: check an existing listener rather than starting duplicate servers or assuming an old process ID is still valid.

Earlier Vite/esbuild commands were blocked by Windows sandbox parent-directory access during config resolution, and dependency/browser installation needed authorized access outside the sandbox. Build and preview succeeded with the required tool escalation. If that exact restriction recurs, handle the tool permission boundary; it was not an application compile defect. Existing personal Chrome windows were not used for verification; Playwright uses an isolated profile.

## Evidence and helper files

| Path | Purpose / freshness |
| --- | --- |
| `VERIFICATION.md` | Detailed final implementation verification and its limits |
| `artifacts/browser-results.json` | Final 3-test passing suite and timing |
| `artifacts/runtime-report.json` | Final circuit snapshot, GPU, error/warning collection and returned position |
| `artifacts/performance.json` | Earlier warmed-up entrance sample; predates final small hearth revision |
| `artifacts/00-welcome.png` | Final welcome capture |
| `artifacts/01-entrance-A.png` | Final standing entrance capture |
| `artifacts/02-window-B.png` | Final window-seat capture |
| `artifacts/03-gallery-C.png` | Final gallery-seat capture |
| `artifacts/04-hearth-D.png` | Final hearth-seat capture after lighting correction |
| `artifacts/floor-plan.png` | Rasterized source SVG used for visual inspection |
| `artifacts/preview.log`, `artifacts/preview-error.log` | Logs from the background preview started in the implementation session; inspect dates before relying on them |
| `scripts/inspect.mjs` | Opens the local test page, waits 10 s, captures `inspection.png`, performance and collider snapshots; overwrites those auxiliary artifacts |
| `scripts/verify-route.ts` | Checks a deterministic route using the exported collider snapshot; refresh the snapshot first |
| `scripts/format-style.mjs` | Formatting-only helper for `src/style.css`; not an app runtime dependency |

For the optional helpers, after building and starting preview: `node scripts/inspect.mjs`, then `npx tsx scripts/verify-route.ts`. The inspection helper is Windows-oriented as noted above. `artifacts/inspection.png` is an auxiliary capture, not one of the final four seat/entrance verification views.

## Documentation maintenance

Keep durable mechanics, decisions and architecture in DESIGN.md; update it first when those change. Then update this file with actual completed work, verified results, current bugs/unknowns, and the next concrete step. Distinguish historical test evidence from newly executed checks. Keep AGENTS.md intact and preserve the supplied references. Do not claim deferred media features, untested compatibility, or a stale generated artifact as completed or verified.
