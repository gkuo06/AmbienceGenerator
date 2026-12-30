# Phase 2B.2 - authored limestone fireplace

The authored round trip is verified. Camera, collision, fallback and resource checks pass; frame-time tails remain above the investigation threshold.

The fireplace is reconstructed in a separate Blender scene and integrated through AssetLibrary. The room layout, original Camera D, 79 colliders and archived Phase 2B.1 master/evidence remain intact. The original procedural fireplace remains a verified load-failure fallback.

The optimized asset has **25,798 triangles**, 11 material primitives and a **4.845 MB** GLB. The maximum camera projection difference is approximately **0.000131 px** across three aspect ratios. Final checks: **20 unit tests, 19 browser tests, TypeScript and production build passed**.

## References and deliverables

- [Complete technical/evidence report](artifacts/phase2b2/REPORT.md)
- [Blender authoring and round-trip commands](blender/phase2b2/README.md)
- [Phase 2B.2 technical audit](Winter-Cafe-Technical-Audit-Phase-2B.2.pdf)
- [Cycles Camera D](artifacts/phase2b2/cycles-D-1440x900.png), [cinematic 1920 x 1080](artifacts/phase2b2/cycles-D-1920x1080.png), [detail](artifacts/phase2b2/cycles-Detail-1600x1200.png), [entrance A](artifacts/phase2b2/cycles-A-1440x900.png)
- [Browser before/after](artifacts/phase2b2/comparison-D-1440x900.png), [alignment overlay](artifacts/phase2b2/overlay-D-1440x900.png)
- [Authored master](blender/authored/phase2b2/fireplace-authored.blend), [preserved baseline](blender/baselines/phase2b1/winter-cafe-master.blend), [runtime GLB](public/assets/fireplace/fireplace-v1.glb)

## Measured performance

| Variant / run | Seconds | Frames | Median ms | p95 ms | p99 ms | Gaps >33.3 ms | GPU median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| original 1 | 60.054 | 3561 | 16.70 | 20.80 | 25.60 | 10 | 7.345 |
| authored 1 | 60.000 | 3499 | 16.70 | 20.90 | 29.00 | 19 | 9.800 |
| authored 2 | 60.008 | 3382 | 16.70 | 24.70 | 37.40 | 52 | 9.968 |
| original 2 | 60.004 | 3564 | 16.70 | 17.10 | 22.20 | 11 | 6.557 |
| original 3 | 60.012 | 3595 | 16.70 | 17.00 | 20.70 | 2 | 6.863 |
| authored 3 | 60.009 | 3553 | 16.70 | 20.80 | 25.20 | 11 | 9.862 |

The 20 ms p99 goal is not met on this Intel Arc run set. The authored fireplace increases GPU cost and tail latency; intermittent stalls need further profiling before claiming stable 60 FPS.

The 20 ms p99 goal is unmet on the tested Intel Arc WebGL device. Runtime lighting and fire remain approximate; surrounding room assets are unchanged. Mobile and other browsers are not performance-validated.
