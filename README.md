# L’hiver · World 01

A fully procedural, traversable winter bookshop café built with Three.js, TypeScript, and Vite. The scene is real geometry: two floors, a rear reading gallery, an east stair, a west espresso bar, a north fireplace, and south-facing arched windows onto a snowy street. No external assets, network services, audio, or video are required at runtime.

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

Preview URL: **http://localhost:4173**. Both servers bind only to this machine. Nothing is deployed.

If this PowerShell session has not picked up Node’s installation directory, first run:

```powershell
$env:Path = 'C:\Program Files\nodejs;' + $env:Path
```

`npm.cmd` can be used instead of `npm` if PowerShell blocks the npm script wrapper.

## Controls

- Click **Come inside**. WASD walks; mouse looks. Shift walks faster. There is no flight or jump.
- Escape releases the mouse and pauses movement. **Continue wandering** resumes.
- Arrow keys also look; dragging works if pointer lock is unavailable.
- Approach a seat and press **E**, or click when its prompt appears. **Stand up** or Escape returns to its safe approach point.
- The book icon opens the field guide. The sliders icon opens quality, sensitivity, and reduced-motion settings.
- Losing focus or hiding the tab clears keys and velocity. Hidden tabs stop rendering. Seated views remain actual 3D scenes with a fixed camera.

### Places to sit

| ID | Place | Approach | View |
| --- | --- | --- | --- |
| A | Standing entrance | `(0, 0, 5)` | North, down the central aisle |
| B | Southwest window table | `(-3.57, 0, 4.02)` | Southeast toward the snowy street |
| C | Northwest gallery desk | `(-3.85, 3.3, -4.08)` | Over the hall toward the front windows |
| D | Left hearth armchair | `(-2.68, 0, -2.68)` | Toward the fireplace |

Coordinates are metres, Y up. North is negative Z. All seat camera/target/prompt/approach/media/mix records are in `src/world/config.ts`. Media fields are null placeholders; no media implementation or genre/shuffle selection has been introduced.

## Architectural source

The original archive and extracted references remain untouched in `WinterCafe/`. `WinterCafe/WinterCafe/AGENTS.md` was read in full; `Cafe-Plan.svg` was read and visually inspected before implementation. Its 45 SVG units per metre map to `x = planX / 45 - 7`, `z = planY / 45 - 6`.

- Interior: **14 × 12 m**, **7 m** high.
- Gallery: **14 × 4 m**, Z **−6 to −2**, walking surface **3.3 m** above the ground floor.
- Stair: X **5.27 to 6.89**, Z **3.6 to −2**, **18 visible treads**, continuous collision ramp.
- Clear central aisle, paired tables, two hearth armchairs, six main-room tables, three gallery desks, and four bar stools.
- Decorative plan icons were translated to rectangular walnut tables and curved wooden chairs, as instructed.

The reference image was not included in the local reference folder, and the linked ChatGPT Library image was inaccessible. The provided fallback description informed the materials, furniture, lighting, and colour palette. Exact artwork matching therefore remains unverified.

## Code map

| File | Responsibility |
| --- | --- |
| `src/main.ts` | App state, seat transitions, renderer lifecycle, settings, HUD |
| `src/engine/controller.ts` | First-person input, pointer lock, mouse/keyboard look, focus release |
| `src/engine/physics.ts` | Gravity, capsule-style collision, smooth stair ramp, floor selection |
| `src/world/config.ts` | Dimensions, spawn, portable seat records |
| `src/world/builder.ts` | Instanced primitive batching and static collision boxes |
| `src/world/architecture.ts` | Shell, windows, gallery, stair, hearth and plan-based arrangement |
| `src/world/furniture.ts` | Reusable chairs, tables, shelves, lamps, cups, bar and plants |
| `src/world/materials.ts` | Seeded procedural wood, plaster, parquet, rug and sign textures |
| `src/world/exterior.ts` | Street, façades, lamps, trees and snow particles |
| `src/world/lighting.ts` | Warm/cool lighting, cached shadow, contact shadows and procedural fire |

## Performance choices

Static furniture, books, balusters and mouldings are instanced by shared geometry/material. Textures are small, generated once and reused. The scene uses one cached directional shadow map; the moving fire and snow cast no shadows. There are no post-processing passes, real-time reflections, external models, or large image downloads.

Balanced limits display density to 1.25× and about 1920 horizontal render pixels, with a 1024² shadow map. Battery saver uses 0.8×, no shadow map, 700 snow particles, and a 30 fps cap. High detail uses up to 1.75× and a 2048² shadow map. Reduced motion removes fades, head bob, and fire/snow animation. The standard mode caps rendering at 60 fps.

The entrance measured about 60 fps after warm-up at 1440 × 900 on this laptop’s Intel Arc integrated GPU, using Balanced and Chromium/Direct3D 11. This is one observed scene/device sample, not a guarantee for all integrated GPUs. Use Battery saver on slower devices. Desktop keyboard and mouse are the supported input devices for this milestone; touch navigation is not implemented.

## Verification

```sh
npm run typecheck
npm test
npm run build
npm run preview
# In another terminal, once only:
npx playwright install chromium
npm run test:browser
```

Physics tests check normalized movement, camera-relative direction, collision/tunnelling, stair ascent/descent, side-entry prevention, separate gallery/ground levels, gravity, and rail blocking. Browser tests use an isolated Playwright Chromium profile and the production preview, never the user’s personal browser session.

The circuit test advances the **production physics** at a fixed timestep through explicit waypoints, rather than teleporting between seats. Separate tests exercise live WASD input, mouse movement, Escape, blur, reduced motion, and scene furniture collision. Test instrumentation is available only with `?test=1` on localhost and does not add traversal shortcuts to the normal UI.

See `VERIFICATION.md` for observed results and limitations, and `artifacts/` for the four captured views and test report.

## Deliberately deferred

Audio/music, videos, authentication, storage services, monetization, and deployment are outside this milestone. If seat videos are added later, the media player should suspend the renderer once an opaque video fully covers it, and keep music and ambience as separate tracks. The current implementation intentionally continues rendering the seated 3D environment.
