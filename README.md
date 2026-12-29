# L’hiver · World 01

A fully procedural, traversable winter bookshop café built with Three.js, TypeScript, and Vite. The reading gallery sits above and behind the fireplace. Arched windows along the entrance and espresso bar look onto two snowy streets that meet outside the southwest corner. No external assets, network services, audio, or video are required at runtime.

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
| `src/main.ts` | App state, seat transitions, renderer lifecycle, settings, HUD |
| `src/engine/controller.ts` | First-person input, pointer lock, mouse/keyboard look, focus release |
| `src/engine/physics.ts` | Gravity, capsule-style collision, smooth stair ramp, floor selection |
| `src/world/config.ts` | Dimensions, spawn, portable seat records |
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
```

Physics tests check normalized movement, camera-relative direction, collision/tunnelling, stair ascent/descent, side-entry prevention, separate gallery/ground levels, gravity, and rail blocking. Browser tests use an isolated Playwright Chromium profile and the production preview, never the user’s personal browser session.

The circuit test advances the **production physics** at a fixed timestep through explicit waypoints, rather than teleporting between seats. Separate tests exercise live WASD input, mouse movement, Escape, blur, reduced motion, and scene furniture collision. Test instrumentation is available only with `?test=1` on localhost and does not add traversal shortcuts to the normal UI.

See [VERIFICATION.md](VERIFICATION.md) for results, limitations and screenshots of the five viewpoints, the west windows, the street corner and the mezzanine.

## Deliberately deferred

Audio/music, videos, authentication, storage services, monetization, and deployment are outside this milestone. If seat videos are added later, the media player should suspend the renderer once an opaque video fully covers it, and keep music and ambience as separate tracks. The current implementation intentionally continues rendering the seated 3D environment.
