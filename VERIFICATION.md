# World 01 — verification record

Verified locally on 28 December 2026 against the optimized production build.

**Running preview:** http://localhost:4173/  
**Restart:** `npm run preview` from the project root. After source changes, run `npm run build` first. See [README.md](README.md) for installation and Windows PATH instructions.

## Observed results

| Check | Result |
| --- | --- |
| TypeScript strict type check | Passed |
| Vite production build | Passed with JavaScript approximately 597 kB / 159 kB gzip |
| Physics tests | 8 passed, including circular collision bounds at the gallery tables |
| Chromium browser tests | 10 passed in 34.1 seconds on the revised build |
| West wall | Walked up to the solid bar and west window sill. Both stopped movement at their expected edges. Inspected the snowy intersection through the west and south glazing. |
| Window chairs | Both prompts follow the nearer chair and disappear farther into the aisle. Reached the new seat directly from the entrance, sat using both E and click, and stood using both Escape and Stand. Verified the welcome count and field guide. |
| Production preview | Rendered the café at `http://127.0.0.1:4173/` |
| Circulation | Walked both sides of the central aisle, both ways between chair backs in both columns and through the former stair table location. All 14 standalone route waypoints passed with the refreshed collision data. |
| Gallery | Verified three round tables, six facing chairs, a clear rear walkway, the first chair from the stairs and a railing that blocks movement less than half a metre beyond the bookcase faces. |
| Hearth | Held W from the entrance until the armchair prompt appeared and pressed E to sit. Confirmed the prompt on both sides of the chair and its absence farther down the aisle. |
| Furniture | Four chairs at each main table and two at the window table. The left tables span X = −2.83 to −0.58. The nearest window chair clears the sill by 0.265 m. |
| Application console errors / uncaught exceptions | None in the complete route test |
| Standing entrance and four seated camera views | Captured and visually inspected |
| Safe stand positions | B, C, D and E returned to walking with canvas focus and no collision or resume prompt |
| Stair traversal | Ascended from ground to Y=3.3; returned to Y=0 through the same stair |
| HUD / cursor / fixed seated camera | Verified on all four seats |
| Escape / focus release | Escape stood from the gallery after transient activation expired. Holding Escape at B allowed movement. A separate press paused. Blur cleared keys and velocity. |
| Mouse capture refusal | Simulated rejection on standing. Drag look and keyboard movement remained available. |
| Reduced motion | Fades disabled; preference applied; sit/stand remained functional |
| Battery saver | Setting applied, 0.8 render scale verified |

The complete circuit followed **A → B → E → east stair → C → east stair → D**. The deterministic route uses the production collision and gravity solver at 120 Hz through actual open floor and stair waypoints. Separate live browser input checks exercised W/D movement, mouse look, E, click-to-sit, Escape, and the Stand button. Focus-release assertions dispatch the browser’s blur event to the production event handler.

The browser circuit and standalone route share waypoints in `tests/routes.ts`. The window-to-stair leg now crosses the room directly at Z = 4.65. The cross-aisle test follows two lines 0.20 m either side of the aisle centre to check walking clearance.

## Captured views

- [Welcome screen](artifacts/00-welcome.png)
- [A — standing entrance](artifacts/01-entrance-A.png)
- [B — southwest window table](artifacts/02-window-B.png)
- [C — espresso bar from the gallery](artifacts/03-gallery-C.png)
- [D — hearth armchair](artifacts/04-hearth-D.png)
- [E — by the green lamp](artifacts/11-green-lamp-E.png)
- [Espresso bar view at the reference size of 1084 × 879](artifacts/12-espresso-view.png)
- [Cross-aisle facing the stairs](artifacts/05-cross-aisle.png)
- [Cross-aisle between the widened tables facing the bar](artifacts/13-left-tables.png)
- [Gallery at the reference size of 960 × 729](artifacts/06-gallery-overlook.png)
- [Fire, coffee and opposite armchair at 960 × 729](artifacts/07-hearth-coffee.png)
- [West windows and espresso bar](artifacts/08-west-windows.png)
- [Snowy street corner](artifacts/09-street-corner.png)
- [Round tables from the mezzanine landing](artifacts/10-mezzanine.png)
- [Visually inspected source floor plan](artifacts/floor-plan.png)

These screenshots capture the live 3D room. No obvious near-plane clipping was seen in the five designated camera views.

## Performance observations

The revised build ran on an **NVIDIA GeForce RTX 3060 Ti via ANGLE/Direct3D 11** at **1440 × 900**, Balanced quality, 1× device pixel ratio. After a 10-second warm-up the entrance measured about **59.5 fps**, **107 draw calls** and **229,322 triangles**. The final circuit snapshot at the hearth approach recorded about **59.5 fps**, **88 draw calls** and **225,752 triangles**. These samples apply to this browser and GPU.

The Direct3D shader compiler emitted a floating-point precision warning while compiling Three.js’s environment-map shader. The scene rendered successfully, and the application error collection was empty. The earlier deprecated shadow-filter setting was replaced with the supported PCF setting.

Machine-readable reports: [browser suite](artifacts/browser-results.json), [final circuit](artifacts/runtime-report.json), [entrance performance sample](artifacts/performance.json).

## Known limits

- Visual and interaction testing used isolated Chromium. Firefox, Safari, touch input, and older integrated GPUs have not been tested. The milestone targets desktop keyboard and mouse.
- Furniture, street façades, fire and snow are intentionally procedural first-version assets. The exterior is a view through closed glazing; exploration is inside the café.
- No video, music, other audio, account system, database, monetization or deployment was introduced.
