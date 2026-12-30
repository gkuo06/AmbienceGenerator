# Phase 2B.3B · Furniture and environmental realism

29 December 2026 · Blender 5.3.1 · Cycles · [Illustrated audit](output/pdf/Winter-Cafe-Technical-Audit-Phase-2B.3B.pdf)

Open the [furnished master](blender/authored/phase2b3b/Winter-Cafe-2B3B.blend) for the new offline edition. The [approved lighting master](blender/authored/phase2b3a/Winter-Cafe-2B3A.blend) remains byte-identical. Keep the [transfer archive](blender/authored/phase2b3b/Winter-Cafe-2B3B-handoff.zip) independently of Git. See the [synchronization and rebuild guide](blender/phase2b3b/README.md) and [versioned asset manifest](artifacts/phase2b3b/asset-manifest.v1.json).

## Walk through the changes

| Camera | Revised Cycles image | Matched comparison |
| --- | --- | --- |
| A · Entrance | [1920 × 1080](artifacts/phase2b3b/cycles-A-1920x1080.png) | [2B.3A and 2B.3B](artifacts/phase2b3b/comparison-A.png) |
| D · By the fire | [1440 × 900](artifacts/phase2b3b/cycles-D-1440x900.png) | [2B.3A and 2B.3B](artifacts/phase2b3b/comparison-D.png) |
| C · Above the pages | [1600 × 1000](artifacts/phase2b3b/cycles-C-1600x1000.png) | Same camera, new gallery setting |

1. At the entrance, the lower walnut backs keep the aisle clear. The [bentwood study](artifacts/phase2b3b/cycles-Bentwood-1440x1080.png) shows how the shaped seat meets the rails. The [breakfast table](artifacts/phase2b3b/cycles-Cafe-1440x1080.png) shows the rolled edges, porcelain, flowers and pastry.
2. At the fire, look along the piping of the [barley armchair](artifacts/phase2b3b/cycles-Lounge-1440x1080.png). The [reading table](artifacts/phase2b3b/cycles-Reading-1440x1080.png) holds the same fictional book that lies open at C. The cream rim and the folded glasses catch two different reflections.
3. The [cabinet study](artifacts/phase2b3b/cycles-Library-1440x1080.png) and [globe detail](artifacts/phase2b3b/cycles-Folio-1440x1080.png) show curved bindings, gold lettering, stacks, framed prints and trailing plants. The chart is imaginary.

## Review record

| Round | Evidence | Finding |
| --- | --- | --- |
| 1 | [A](artifacts/phase2b3b/v1-A.png) · [D](artifacts/phase2b3b/v1-D.png) · [C](artifacts/phase2b3b/v1-C.png) | Geometry study with the former table props temporarily incomplete. The check overwhelmed the chair and the rim stretched the grain. |
| 2 | [A](artifacts/phase2b3b/v2-A.png) · [D](artifacts/phase2b3b/v2-D.png) · [C](artifacts/phase2b3b/v2-C.png) · [seat](artifacts/phase2b3b/v2-Lounge.png) | The close-up revealed an open cushion pole. Restored rug contact, closed the surfaces and corrected shelf support and chair joints. |
| 3 | [A](artifacts/phase2b3b/v3-A.png) · [D](artifacts/phase2b3b/v3-D.png) · [C](artifacts/phase2b3b/v3-C.png) | The book cleared the lamp. The glasses still met the frame edge, and the old rug pattern looked coarse. |
| 4 | [A](artifacts/phase2b3b/v4-A.png) · [D](artifacts/phase2b3b/v4-D.png) · [C](artifacts/phase2b3b/v4-C.png) | Refined the wool field, brass pins and gallery tabletop. Confirmed the final compositions before the full-size runs. |

The illustration supplied in the project conversation guided the low backs, honey-colored timber, lit shelves and breakfast settings. Its taller chimney, denser tables and greater street frontage differ from the fixed architecture. The preserved 2B.3A images are the before frames.

## Evidence and limits

[Input checks](artifacts/phase2b3b/preflight.json) · [Reopened scene](artifacts/phase2b3b/master-check.json) · [Isolated rebuild](artifacts/phase2b3b/rebuild-check.json) · [Final render records](artifacts/phase2b3b/final.json) · [Comparison hashes](artifacts/phase2b3b/comparison.json) · [Audit checks](artifacts/phase2b3b/audit-check.json)

The isolated build reproduced the authored meshes, assignments and placements on the same machine. A different computer and GPU remain untested. Some titles and botanical shapes repeat, and the foam, globe and static fire remain stylized at close range. Keep the six approved cameras intact for future comparisons. The playable Three.js scene remains at Phase 2B.2. No runtime changes, new media, exterior construction or new browser timings are part of this release.
