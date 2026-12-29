# World 01 — verification record

Verified locally on 28 December 2026 against the optimized production build.

**Running preview:** http://localhost:4173/  
**Restart:** `npm run preview` from the project root. After source changes, run `npm run build` first. See [README.md](README.md) for installation and Windows PATH instructions.

## Observed results

| Check | Result |
| --- | --- |
| TypeScript strict type check | Passed |
| Vite production build | Passed; JavaScript approximately 578 kB / 153 kB gzip |
| Physics tests | 7 passed |
| Chromium browser tests | 3 passed in 34.5 seconds on the final build |
| Production preview request | HTTP 200 at `http://localhost:4173/` |
| Application console errors / uncaught exceptions | None in the complete route test |
| Standing entrance and three seated camera views | Captured and visually inspected |
| Safe stand positions | B, C, D returned to their configured approaches with no collision |
| Stair traversal | Ascended from ground to Y=3.3; returned to Y=0 through the same stair |
| HUD / cursor / fixed seated camera | Verified on all three seats |
| Escape / focus release | Escape paused exploration; blur handler cleared keys, velocity and active movement |
| Reduced motion | Fades disabled; preference applied; sit/stand remained functional |
| Battery saver | Setting applied, 0.8 render scale verified |

The complete circuit followed **A → B → east stair → C → east stair → D**. The deterministic route uses the production collision and gravity solver at 120 Hz through actual open floor and stair waypoints; it does not teleport between seats. Separate live browser input checks exercised W/D movement, mouse look, E, click-to-sit, Escape, and the Stand button. Focus-release assertions dispatch the browser’s blur event to the production event handler.

The tests caught and resolved an Escape/pointer-lock handling issue and keyboard focus being assigned before the seated controls became visible. The route was also adjusted to go around the stair newel and café chairs, rather than attempting to pass through their collision bounds. Armchair bounds were expanded to include rotated armrests. Final visual review reduced the hearth light and improved the fireplace’s dark interior and log arrangement.

## Captured views

- [Welcome screen](artifacts/00-welcome.png)
- [A — standing entrance](artifacts/01-entrance-A.png)
- [B — southwest window table](artifacts/02-window-B.png)
- [C — northwest gallery desk](artifacts/03-gallery-C.png)
- [D — hearth armchair](artifacts/04-hearth-D.png)
- [Visually inspected source floor plan](artifacts/floor-plan.png)

These are screenshots of rendered, traversable geometry. They are not scene backgrounds or assets loaded into the experience. No obvious near-plane clipping was seen in the four designated camera views.

## Performance observations

The isolated test browser used **Intel Arc integrated graphics via ANGLE/Direct3D 11**, at **1440 × 900**, Balanced quality and 1× device pixel ratio. A warmed-up entrance sample was approximately **60 fps**, with **83 draw calls** and **137,298 triangles** before the final small hearth-material revision. The final full-circuit report also measured approximately **60 fps**, with **60 draw calls** and **131,904 triangles** in the returned hearth approach view. Draw counts vary with camera culling.

These samples describe this device and browser, not minimum performance across all laptops. The initial default headless renderer was much slower; using Chromium’s Direct3D path enabled the actual integrated GPU. The normal app does not require a special browser flag when hardware acceleration is working.

The Direct3D shader compiler emitted a floating-point precision warning while compiling Three.js’s environment-map shader. The scene rendered successfully, and the application error collection was empty. The earlier deprecated shadow-filter setting was replaced with the supported PCF setting.

Machine-readable reports: [browser suite](artifacts/browser-results.json), [final circuit](artifacts/runtime-report.json), [entrance performance sample](artifacts/performance.json).

## Known limits

- The supplied reference folder was empty, and the approved artwork’s ChatGPT Library link was inaccessible. The design follows the visual description in the original AGENTS.md; matching the unavailable image could not be checked.
- Visual and interaction testing used isolated Chromium. Firefox, Safari, touch input, and older integrated GPUs have not been tested. The milestone targets desktop keyboard and mouse.
- Furniture, street façades, fire and snow are intentionally procedural first-version assets. The exterior is a view through closed glazing; exploration is inside the café.
- No video, music, other audio, account system, database, monetization or deployment was introduced.
