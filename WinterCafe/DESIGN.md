# L’hiver — World 01 design

Last updated: 28 December 2026. This describes the implemented first playable version and the decisions that should survive between Codex sessions.

## How to use the project documents

- Read [AGENTS.md](WinterCafe/WinterCafe/AGENTS.md) in full before implementation. It exists inside the supplied reference directory, not at the repository root. Leave it unchanged; do not move or duplicate it.
- Maintain this file for mechanics, visual direction, architecture, constraints, and design decisions. Update it before updating [PROGRESS.md](PROGRESS.md).
- Maintain PROGRESS.md for completed work, current state, verified results, unresolved issues, and the next steps.
- [README.md](README.md) contains operating instructions; [VERIFICATION.md](VERIFICATION.md) preserves the dated verification record. Keep those supporting documents consistent when relevant behavior changes.

The application source is at the repository root. `WinterCafe.zip` and `WinterCafe/WinterCafe/` contain the supplied references and must be preserved.

## Experience and scope

World 01 is a two-story European bookstore café on a snowy winter evening. The user enters, walks through a real 3D room, chooses one of three quiet places to sit, and leaves that view running while reading or studying. The implemented identity is **L’hiver**, with the subtitle **The winter bookshop**.

Visual quality, consistent proportions, comfortable traversal, reusable construction, and integrated-GPU performance are the priorities. The environment must remain genuine traversable geometry. Screenshots and other static images must never replace the room.

The current milestone is local, desktop-first, and entirely client-side: Three.js, TypeScript, and Vite. It includes no AI video generation, video playback, music or other audio, authentication, backend, database, monetization, paid service, or deployment. Browser `localStorage` stores presentation preferences only.

## Spatial rules

Use metres, Y up, and the ground-floor center as the origin. North is negative Z, east is positive X. Preserve those directions when changing a camera; never mirror the room for a reverse view.

| Element | Dimensions and placement |
| --- | --- |
| Interior | X = −7…7, Z = −6…6; 14 × 12 m; ceiling at Y = 7 |
| Rear gallery | Full 14 m width, Z = −6…−2; walking surface at Y = 3.3; 56 m² |
| Main hall | Z > −2 remains open to the ceiling; do not extend the gallery over it |
| Stair | East wall; X = 5.27…6.89; rises north from Z = 3.6 to −2; rise 3.3 m; 18 visible treads |
| Espresso bar | West wall, with back cabinetry and four stools |
| Fireplace | Center of north wall, beneath the gallery; flanked by bookcases |
| Street frontage | Arched glazing and central entrance on the south wall |
| Entry A | Standing spawn feet at `(0, 0, 5)`, facing north down the central aisle |

The authoritative plan is [Cafe-Plan.svg](WinterCafe/WinterCafe/Cafe-Plan.svg). Within each plan panel, 45 SVG units represent one metre: `x = planX / 45 - 7`, `z = planY / 45 - 6`. Use panel-local coordinates, excluding the SVG page/group translation. The furniture symbols are schematic; AGENTS.md explicitly calls for rectangular tables instead of reproducing the circular icons.

The implemented arrangement includes six ground-floor café tables, three gallery desks, two upholstered hearth armchairs, paired ground-floor bookcases and a continuous upper wall of books. Keep the central aisle clear. The front-right table, its chairs, and the stair newel constrain circulation: approach the stair from its south end, not through the railing or a chair.

## Visual direction

Use walnut tables and shelving, slim curved wooden chairs, green upholstery, charcoal bar cabinetry, amber glass pendants, oak herringbone flooring, brass rails, green reading lamps, and a limestone fireplace. The exterior contrasts with the interior through cool blue-hour light, snowbanks, drifting flakes, bare trees, street lamps, and European façades.

The approved entrance artwork was not included in the local reference folder, and its linked ChatGPT Library image was inaccessible during development. The SVG was read and visually inspected. The implementation follows AGENTS.md’s permitted descriptive fallback; exact artwork matching has not been established. If the image later becomes accessible, compare it without overriding the floor-plan dimensions and orientation.

Geometry and materials are procedural. Seeded variation makes books and textures reproducible. Wood grain, parquet, plaster, rugs, and signs use generated canvas textures; there are no downloaded models, external font requests, or photographic scene backgrounds. The UI uses warm cream text, restrained brass accents, Georgia/serif headings, and minimal controls over the scene.

Warm interior lights and a cool exterior directional light establish the contrast. A generated `RoomEnvironment`/PMREM supplies restrained material reflections. The renderer uses sRGB output, ACES filmic tone mapping, and exposure 1.12. These are implementation defaults to tune together, not a photorealism claim.

The final hearth uses a dark soot-colored interior, three crossed logs, small embers, procedural flame planes, and a gently varying point light. Fire light was reduced to a base intensity of 16 and alcove fill to 18 after visual review to preserve the stone and log detail. Avoid restoring the earlier washed-out hearth appearance.

## Movement and collision mechanics

Click **Come inside** to explore. WASD moves relative to camera yaw; the mouse looks through pointer lock. Shift increases walking speed. Arrow keys provide keyboard look, and dragging provides a fallback when mouse capture fails. Escape pauses and frees the cursor; **Continue wandering** resumes. There is no jump or flight.

`Walker` in `src/engine/physics.ts` is a lightweight kinematic solver, not a rigid-body engine. Player position is the feet position. The collision shape is a circle in XZ plus a standing vertical interval: radius 0.24 m, height 1.72 m, eye height 1.66 m. Walking speed is 2.2 m/s, brisk walking is 3.05 m/s, and gravity is 16 m/s². Diagonal input is normalized and horizontal velocity is smoothed.

Movement uses substeps no larger than 1/120 second, with separate X/Z collision resolution for sliding. The app caps a simulation frame at 0.05 seconds; the solver also caps its accepted duration at 0.1 seconds. Static axis-aligned collision boxes are registered alongside visible components for walls/glazing, furniture, columns, the fireplace, gallery rails, stair rails, and planters. Collision is intentionally separate from detailed render meshes. Update both representations when moving or resizing an object.

Visible stair treads are traversed using a continuous floor ramp: `(3.6 - z) / 5.6 * 3.3` within the stair footprint. A height increase above 0.24 m is rejected, preventing entry through a high stair side. Gallery floor selection depends on the player already reaching the upper elevation, so walking beneath the gallery does not snap the player upstairs. Keep the landing, rail opening, and floor-height logic aligned.

Input release clears held keys and velocity. Escape explicitly pauses rather than relying solely on browser pointer-lock behavior. Pointer-lock loss, window blur, and a hidden document release movement. A late pointer-lock request is released if exploration was already paused. These behaviors must remain intact during controller refactors.

## Seating mechanics and data

`src/world/config.ts` holds the room constants, spawn, and `SEATS`. Each seat is one record containing `id`, `name`, `prompt`, `approach`, `camera`, `target`, `range`, `media`, and `mix`. Keep the safe standing approach separate from the seated eye position. The source file is authoritative if these snapshot values change.

| Seat | Place / view | Approach feet | Seated camera | Look-at target |
| --- | --- | --- | --- | --- |
| B | Southwest window table; southeast toward the snowy street | `(-3.57, 0, 4.02)` | `(-4.73, 1.22, 4.03)` | `(-1.6, 1.6, 9.5)` |
| C | Northwest gallery desk; over the room toward the front windows | `(-3.85, 3.3, -4.08)` | `(-4.89, 4.52, -3.36)` | `(-0.5, 2.1, 5.8)` |
| D | Left hearth armchair; toward the fire | `(-2.68, 0, -2.68)` | `(-1.73, 1.14, -3.45)` | `(0, 0.88, -5.55)` |

Interaction range is measured horizontally from the approach point: 1.3 m for B/C, 1.35 m for D, with less than 0.35 m vertical separation. The prompt appears only while walking in range. It does not require an aiming raycast. E, the prompt button, or a canvas click while nearby sits down; a drag-to-look action must not accidentally sit.

App modes are `welcome`, `walking`, `paused`, `transition`, and `seated`. Sitting releases input, applies a short fade, sets the fixed camera, and hides the exploration HUD. A minimal seat label and Stand button remain. Standing restores the configured approach, clears velocity, returns to `paused`, and reveals the resume control. The user deliberately resumes exploration; standing does not silently recapture the mouse. Focus is moved only after controls become visible.

Seated views remain rendered 3D scenes. The first-person controller does not overwrite the seated camera, and mouse motion does not move it.

## Accessibility, preferences, and lifecycle

Respect `prefers-reduced-motion` by default, with an explicit setting. Reduced motion disables fades, head bob, snow drift, and fire animation; objects remain visible. Field-guide and settings dialogs are keyboard-operable, and controls have accessible labels and visible focus treatment.

Quality, sensitivity, and reduced-motion preferences use the `lhiver-settings` localStorage key. Storage failures are tolerated. There are no saved accounts or progress data. Hidden tabs skip world updates and rendering; visible seated scenes continue rendering. Context loss shows a reload message. Resource disposal covers the world’s materials, geometry and textures and the controller’s event subscriptions.

Desktop keyboard and mouse are the supported navigation devices. Responsive overlay styling does not constitute touch-navigation support.

## Rendering and performance decisions

`Builder` batches static primitives into `InstancedMesh` objects keyed by shared geometry/material. Books, trim, balusters, chair parts, and table legs share batches; individual books must not become individual draw calls. Curved parts use reused tube, lathe, sphere, or rounded-box geometries. Collision boxes remain independent of instancing.

There is one cached directional shadow map using `PCFShadowMap`; `autoUpdate` is disabled. Request a shadow refresh after changes that affect it. Animated fire and snow do not cast dynamic shadows. Soft contact-shadow textures anchor furniture. There are no post-processing passes or real-time reflection captures.

| Setting | Render scale | Shadows | Snow | Frame cap |
| --- | --- | --- | --- | --- |
| Balanced, default | `min(devicePixelRatio, 1.25, 1920 / viewportWidth)` | 1024² cached map | 1,800 particles | 60 fps |
| Battery saver | 0.8× | Off | 700 drawn particles | 30 fps |
| High detail | `min(devicePixelRatio, 1.75)` | 2048² cached map | 1,800 particles | 60 fps |

Use measurements from a warmed-up browser and record GPU, viewport, quality, and camera. About 60 fps was observed on one Intel Arc integrated GPU at 1440 × 900, Balanced, 1×. That is evidence for this device, not a universal laptop guarantee. Draw-call and triangle counts vary with camera culling; preserve the batching strategy and compare like-for-like views.

## Code architecture

| File | Responsibility |
| --- | --- |
| `index.html`, `src/style.css` | Canvas, welcome/HUD, seat controls, dialogs, overlays and styling |
| `src/main.ts` | Renderer, app modes, seat transitions, proximity, preferences, frame loop and test hook |
| `src/engine/controller.ts` | Input, pointer lock, fallback look, focus release and walking camera |
| `src/engine/physics.ts` | Player state, gravity, collision, ramp and floor selection |
| `src/world/config.ts` | Metres-based dimensions, spawn and seat records |
| `src/world/createWorld.ts` | Scene/environment construction, updates and disposal |
| `src/world/builder.ts` | Primitive/geometry reuse, instancing and collision registration |
| `src/world/architecture.ts` | Shell, gallery, stairs, arched frontage, fireplace and furniture placement |
| `src/world/furniture.ts` | Reusable chairs, armchairs, tables/desks, shelves, lamps, bar, cups, books and plants |
| `src/world/materials.ts` | Material palette and deterministic generated textures |
| `src/world/exterior.ts` | Snowy street geometry and particle system |
| `src/world/lighting.ts` | Interior/exterior lighting, fire shader and contact shadows |
| `tests/physics.test.ts` | Solver regression tests without a browser |
| `tests/world.browser.ts`, `playwright.config.ts` | Production-preview traversal, input and seating checks, with screenshots |

The app uses plain TypeScript and DOM controls; no UI framework or external physics engine was introduced. Current floor selection and parts of geometry placement are still specific to World 01. The data and components support future reuse, but a general multi-world controller/player has not been completed. Before another world, separate world-specific floor/geometry data deliberately rather than claiming the present engine is fully generic.

## Verification contract for future changes

After meaningful implementation changes, run the checks appropriate to that change: type checking/build, physics regressions for movement changes, and the browser circuit for geometry, input or seating changes. Build before testing the production preview; preview does not serve unbuilt source edits.

The required circuit is A → B → east stair → C → down the same stair → D, with sit and stand at every seat. Check safe return positions, rail/furniture collisions, camera clipping, Escape, focus loss, reduced motion, and console errors. Capture the standing entrance and three seat views when framing or visuals change.

The opt-in `?test=1` hook on localhost exposes `window.__world` for snapshots, camera orientation and deterministic routes. `walkRoute` steps the production solver; it is not a teleport. The complete automated route is complemented by live keyboard/mouse tests. This instrumentation is not an exploration feature in the normal UI. Consult PROGRESS.md for coverage limits and artifact freshness.

## Reserved future media behavior

The seat records reserve null fields for a muted looping video, separate music, and separate ambience. Mix records emphasize street sound at B, distant chatter at C, and fireplace sound at D. Genre and shuffle remain undecided/null. These records are planning data only; no media is fetched, generated, sourced, mixed or played.

If a later user request authorizes media work, extend the types and add a reusable player. Suspend the 3D renderer only once an opaque video fully covers it, restore rendering when it no longer does, and keep music/ambience independent. Do not implement this deferred scope as part of the current visual or traversal refinements.
