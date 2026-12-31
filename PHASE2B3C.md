# Phase 2B.3C · Espresso bar and hospitality

31 December 2026 · L’hiver · Blender 5.3.1 · Cycles · [Illustrated technical audit](Winter-Cafe-Technical-Audit-Phase-2B.3C.pdf)

Open the [packed espresso edition](blender/authored/phase2b3c/Winter-Cafe-2B3C.blend) or use the [rebuild guide](blender/phase2b3c/README.md). The guest counter now holds a two-level pastry case and a printed menu. Across the service aisle, the machine faces east under a stocked walnut dresser. The [approved furnished café](blender/authored/phase2b3b/Winter-Cafe-2B3B.blend) and the earlier lighting and fireplace masters remain separate. The playable application remains at Phase 2B.2.

## Review the room

| Framing | Cycles still | What to inspect |
| --- | --- | --- |
| A · Entrance | [Original 3B](artifacts/phase2b3b/cycles-A-1920x1080.png) · [3C](artifacts/phase2b3c/cycles-A-1920x1080.png) · [Comparison with detail](artifacts/phase2b3c/comparison-A.png) | The case stays below the first shelf. The flower vase and four stools remain at their original anchors. |
| C · Mezzanine | [1600 × 1000](artifacts/phase2b3c/cycles-C-1600x1000.png) | Read the shelf lights against the cold street, beyond the gallery rail. |
| F · Diagonal | [1600 × 1000](artifacts/phase2b3c/cycles-F-1600x1000.png) | The clearest room-wide view includes the hand brew station, display and hearth. |
| Machine | [1620 × 1080](artifacts/phase2b3c/cycles-Machine-1620x1080.png) | The two pressure dials sit outside the dose selectors. Look beneath the groups for diverters, spouts and individual drain openings. |
| Pastry | [1620 × 1080](artifacts/phase2b3c/cycles-Pastry-1620x1080.png) | Two lined trays, individual plates, six-millimetre glazing and a seven-millimetre shelf. |
| Station | [1920 × 1080](artifacts/phase2b3c/cycles-Station-1920x1080.png) | Follow the counter from hand brew and scales through grinding, tamping and extraction to milk service. |
| Stool | [1600 × 1000](artifacts/phase2b3c/cycles-Stool-1600x1000.png) | An experimental eye at (−4.08, −0.89, 1.555) m in Blender coordinates. No new player interaction. |

## What changed during review

1. [Equipment](artifacts/phase2b3c/review/first/Machine.png) and [bare station](artifacts/phase2b3c/review/first/Station.png). Moved the dials clear of the outer buttons, differentiated the pressure needles and moved the wall sign away from the hoppers.
2. [Full case](artifacts/phase2b3c/review/second/Pastry.png) and [blocked machine](artifacts/phase2b3c/review/second/Machine.png). The top rail obscured the controls below the fascia. Moving only the study camera into the service aisle cleared it. The case lighting washed out the laminated rolls.
3. [Pastry revision](artifacts/phase2b3c/review/third/Pastry.png), [equipment](artifacts/phase2b3c/review/third/Machine.png), [work surface](artifacts/phase2b3c/review/third/Station.png) and [seated study](artifacts/phase2b3c/review/third/Stool.png). Reduced each strip from 2.14 to 1.18 W, added darker ridges, flaking, crumbs and gaps, flattened the dessert plates and widened the station view. The final machine framing adds breathing room around the tray.

These studies used the furnished master and prior project records as their guide. A new image attachment was unavailable. The case uses real refractive interfaces with simplified shadow rays. Repeated motifs remain visible in the cakes, tea tins and stacked cups. Reflections can retain fine sample noise. The equipment is a static visual representation. The sightline and sampled support checks do not constitute a complete interference or fabrication assessment.

## Technical record

[Source and license manifest](artifacts/phase2b3c/asset-manifest.v1.json) · [Build and hidden objects](artifacts/phase2b3c/build.json) · [Mesh, material, triangle and contact inventory](artifacts/phase2b3c/master-check.json) · [Rebuild](artifacts/phase2b3c/rebuild-check.json) · [Render settings and hashes](artifacts/phase2b3c/final.json) · [Comparison](artifacts/phase2b3c/comparison.json) · [Audit proof](artifacts/phase2b3c/audit-check.json)

The 110,516,242-byte packed edition opens at A. Reopening matched geometry and placements for 14,269 inherited mesh objects, including the 154 archived replacements. Blender evaluates hidden transforms on demand, so the check temporarily reveals the archived pieces in memory and restores their flags. It compares poses for 13 existing cameras, projection parameters for the original café cameras, all 122 inherited light records and the AgX settings. The maximum A–F matrix error against archived Three.js exports was 1.94 × 10⁻⁷. All 56 file images decoded from packed bytes. The four new cameras and 17 task lights are isolated under the 3C collection. A second build on the same machine matched 29 fields. The serialized size and hash differed.

| Active mesh inventory | Placements | Distinct meshes | Materials | Unique triangles | Placed triangles |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3B room | 8,746 | 1,409 | 153 | 1,456,185 | 3,186,311 |
| 3C bar | 319 | 48 | 47 | 560,206 | 1,797,598 |
| 3C room | 8,911 | 1,421 | 185 | 1,993,719 | 4,954,241 |

The active room excludes hidden meshes. The bar shares some materials and the croissant mesh with 3B. Six canisters account for 435,384 placed triangles. Replace the interior beans with a baked surface at room distance, bake perforations and trim, instance the ceramic sets, simplify cake details and combine cabinet panels by material. An initial browser prototype could aim for 80,000–120,000 placed bar triangles, 12–20 material batches and two 2048² texture sets. Two sets of three RGBA8 maps with mipmaps would occupy about 128 MiB uncompressed or 32 MiB at 8 bits per pixel. These are estimates. Test KTX2, lighting bakes, case transparency and frame timing before integration.

## Handoff readiness

[Measured local plan](artifacts/phase2b3c/handoff-readiness.json) · [Daily workflow](HANDOFF.md) · [Full preservation](ASSET_MANAGEMENT.md)

All 94 earlier protected paths matched. The new master and ten raster plates add 11 distinct required objects and 110,708,483 bytes. The handoff scanner recognized 123 artistic paths, 98 distinct objects and no uncovered, missing or unreadable assets. Deep verification passed. The configured machine saw no accepted or visible handoff, so a first transfer currently needs 1,242,590,605 bytes before manifest overhead. The smaller increment compares the Git catalog at `099f7f4` with the 3C catalog. It does not describe an existing shared parent.

The guarded dry run correctly stopped at uncommitted source work. Review the new scripts, records, renders and documentation before publishing the matching Git revision in a separate operation. Check both machines for prior exchange history before considering a first baseline. No Git push or OneDrive publication took place. Keep the local milestone ZIP, index, verifier, guide and independent SHA-256 receipt together. The archive digest is issued after sealing and kept outside the files it covers.

All 23 isolated handoff tests, 7 preservation tests and 20 application unit tests passed. TypeScript and Vite production build passed. Browser walk-throughs and performance runs are outside this offline art revision.
