# Phase 2B.3A · Architectural lighting and visual art direction

Completed 29 December 2026. The offline Cycles study establishes the visual direction for the café. The playable Three.js scene remains at Phase 2B.2, revision `winter-cafe/hearth-2b2-v1`.

| View | Phase 2B.2 | Phase 2B.3A | Compare |
| --- | --- | --- | --- |
| A · Entrance | [Original](artifacts/phase2b2/cycles-A-1440x900.png) | [1920 × 1080](artifacts/phase2b3a/cycles-A-1920x1080.png) | [Matched framing](artifacts/phase2b3a/comparison-A.png) |
| D · Hearth | [Original](artifacts/phase2b2/cycles-D-1440x900.png) | [1440 × 900](artifacts/phase2b3a/cycles-D-1440x900.png) | [Side by side](artifacts/phase2b3a/comparison-D.png) |

## Artistic decisions

The entrance now draws attention from the candlelit tables toward the fireplace. Four amber glass pendants, recessed shelf lighting, reading lamps and illuminated artwork break up the original ceiling wash. Cool light through the west windows separates the snowy street from the walnut interior.

Six paired studies led to the final images. Pages 2–6 of the [eight-page audit](Winter-Cafe-Technical-Audit-Phase-2B.3A.pdf) document the visual comparisons, material choices and revisions. At D, the close view prompted changes to the flame shapes, embers, book binding and porcelain. The upholstered chairs and repeated book rows still show their procedural origins.

## Continue from the right scene

1. Start from a named copy of the [packed working master](blender/authored/phase2b3a/Winter-Cafe-2B3A.blend). The [recovered baseline](blender/authored/phase2b3a/recovered-2B2.blend) was reconstructed from commit `315dad7` and verified source maps. The original ignored Blender files were unavailable.
2. Keep the [handoff ZIP](blender/authored/phase2b3a/Winter-Cafe-2B3A-handoff.zip) separately backed up. Git ignores the archive, Blender files and source textures. For a fresh checkout, follow the [rebuild guide](blender/phase2b3a/README.md).
3. Consult the [texture records](artifacts/phase2b3a/sources.json), [artwork records](artifacts/phase2b3a/prints.json) and [verification results](VERIFICATION.md) before replacing assets or comparing renders.

## Browser considerations

Page 8 of the audit outlines a possible transfer. Start with baked shelf lighting and indirect light on the static architecture. Keep reflections, snow and variable firelight live. Measure the cost of each change against the [Phase 2B.2 performance runs](artifacts/phase2b2/performance/results.json). The Intel Arc p99 frame times of 25.2–37.4 ms remain above the 20 ms investigation target.
