# L’Hiver · The fireside vertical slice

**Phase 2B.3E · 31 December 2026 · Conditionally approve**

The left armchair now looks across a walnut reading table towards an ember bed and two fitted bays. The cup marks the reader’s place. A ribbon in a green volume and a folded pair of spectacles suggest that they have just looked up. The visual target was the amber pool around the fire and the cold window light in the concept. The approved [3C interior](PHASE2B3C.md) set the scale, sight lines and materials.

[View Camera D at native size](artifacts/phase2b3e/release/C-D.png) · [Compare versions](artifacts/phase2b3e/compare.html) · [Illustrated audit](Winter-Cafe-Technical-Audit-Phase-2B.3E.pdf) · [Data](Winter-Cafe-Technical-Audit-Phase-2B.3E.json) · [Reproduction guide](blender/phase2b3e/README.md)

![Camera D captured in the live browser at 1440 × 900](artifacts/phase2b3e/release/C-D.png)

## Walk in

From the independent checkout, run `npm run build` and `npm run preview`. In another terminal run `node blender/phase2b3e/viewer.mjs` for the [local divider](http://127.0.0.1:4188/phase2b3e/compare.html#D-B-C). Only loopback enables the experiment. The letters below belong to this study. Camera letters still identify positions.

| Mode | Local preview | Use |
| --- | --- | --- |
| A | [Original](http://127.0.0.1:4173/) | Unchanged 2B.2 default |
| B | [Expanded](http://127.0.0.1:4173/?hearth=expanded) | Optimized chairs and two bays from 3D.1 |
| C | [Fireside](http://127.0.0.1:4173/?hearth=fireside) | New surfaces, table, props, illumination and movement |
| D | [Still](http://127.0.0.1:4173/?hearth=still) | Same materials and geometry, frozen local fire, no steam |

Choose **Come inside**, walk down the centre aisle with **W** and stop at the near edge of the rug. Press **E** at **Sink into the armchair**. The seat is the left armchair, **By the fire**. Stand to return to the aisle. The inspection at the other chair is a diagnostic viewpoint. There is no new seat.

## An art review in four passes

1. [Structure](artifacts/phase2b3e/structure/C-D.png). The previous bright cream surround flattened the opening, light parquet competed with the fire and the heavy plain tabletop gave the eye little reason to linger. Turned profiles, a rolled rug edge, proper ceramic sections and a gilt binding restore a foreground. The first book disappeared behind the cup at the approved eye height. The cup stayed at its measured location and the book moved.
2. [Light](artifacts/phase2b3e/lighting/C-D.png). The first pass made the stair return too dark. A local pool gives its panels depth. The lamp shade lights a few bindings while a mask protects its stem. The upper firebrick recedes into soot. Existing exposure, camera, colour management and scene environment stay fixed.
3. [Detail](artifacts/phase2b3e/detail/C-D.png). Early flames obscured the split oak. Narrower bright cores, depth between the three sheets and the glow on the embers let the grain show through. The armchairs use the same weave with different shading. A single tree and panel mouldings fill negative space below the stair without moving the shelf.
4. [Contact and finish](artifacts/phase2b3e/review/C-D.png). The measurements found a buried spectacle arm and serious intersections within the old five-piece fuel stack. [The next build](artifacts/phase2b3e/final/C-D.png) corrected them. A close review then caught a zigzag at the rounded walnut rim and different parquet repeats between slabs. [The release](artifacts/phase2b3e/release/C-Table.png) joins the planar grain to the rim and uses world depth for the floor. Both full timing series remain available.

The viewer compares twelve poses at 1440 × 900. A and B are browser controls captured with reduced motion. The four work passes show the artistic development. C is live, D uses its own static setting. X is approved 3C in Cycles. Y is the corrected offline edition. Browser frames use the original rendering buffer. Fire phases, the offline view transform and the two material systems differ. Use **Actual pixels** to inspect the [lamp](artifacts/phase2b3e/release/C-Detail.png), [brass shoes](artifacts/phase2b3e/release/C-Low.png), [cloth](artifacts/phase2b3e/release/C-Cloth.png) and [firebox](artifacts/phase2b3e/release/C-Stone.png). The [first](artifacts/phase2b3e/wide/C-D.png) and [second](artifacts/phase2b3e/wide/C-D2.png) 1920 × 1080 views keep the vertical field. The [motion series](artifacts/phase2b3e/motion/) samples 16 live frames. Its timestamps include screenshot readback, so it cannot measure frame pacing.

## How the slice is built

- [World installation](src/world/createWorld.ts) and [the opt-in group](src/world/fireside.ts) wait for the expanded set and authored fireplace. Ten older visual pieces leave their instance batches only on installation. Public mode A and the earlier experimental settings never request the new module or its plates. The original fireplace remains the procedural recovery path. A missing finishing plate can leave B intact. Failure of the underlying lighting package keeps the earlier room. Controllers, collision proxies and seat coordinates are unchanged.
- [The reading group](src/world/salon.ts) builds consolidated meshes with named spans. Curved porcelain includes an inner wall, a lip, a handle, a separate foot and saucer. The coffee stays at 686 mm. The turned top is 940 mm across. A 384 × 512 canvas draws an original cover for *Les neiges de la ville*. Gathered leaves, a bookmark and folded metal frames complete it. The lenses are omitted. The new tree is tucked into the stair return.
- [Material treatment](src/world/alcove.ts) works on linear light before tone mapping. It keeps ACES Filmic, exposure 1.12, the existing environment and sRGB output. It retains placement-specific indirect light and contact receivers. Shadows under the table, saucer and book, darkening in the shelf backs, directional nap on the upholstery, ember bounce and the warm lamp pool are analytic approximations on surfaces. The alcove fixture drops from 18 to 6. The view ray reflected against the hearth plane gives the wood a soft moving highlight. There is no extra environment pass, shadow light or placement atlas. Larger replacement lightmaps would add storage and would still need a separate dynamic contribution.
- [The local clock](src/world/combustion.ts) drives a depth-tested batch of three bowed flame layers, with different heights and independent noise fields. The source varies slowly around its mean. The existing fire light, nearby receivers and coals use this signal. A second draw puts faint, rising vapour above the cup. The step is capped at 100 ms. Suspension stops advancement. Still mode and reduced motion hold the clock and hide steam. Existing exterior behaviour follows its own settings.
- [Texture derivation](blender/phase2b3e/surfaces.py) uses the 3B woven field and 3A Poly Haven *dark_wood* photograph under CC0. Each 120 × 600 mm plank has its own crop, direction, seams and finish. Ground and gallery share the parquet material, the one intentional surface change outside the hearth. Upper furniture and service areas keep their old assets. UASTC albedos transcode to BC7 here. Only a missing or unsupported block image triggers its WebP alternative. The wood veneer is sRGB. The cut map is lossless linear data with slopes in RG and roughness in B. The [release inventory](artifacts/phase2b3e/release.json) records bytes, licences, authorship, SHA-256 values and geometry. No external model, font or new art licence was required.
- The asset library owns the original fireplace buffers, loaded maps and shared materials. Local log clones are restored and disposed before world disposal. Three.js disposes the group’s generated textures, meshes and materials through the existing ownership traversal. Inactive modes do not request the set. C and D fetch the full group on entry. No separate decorative transfer is deferred yet.

## Physical and offline references

The [r2 reference master](blender/authored/phase2b3e/Winter-Cafe-2B3E-r2.blend) is an independent copy derived from the approved packed 3C master. It brings the inset lamp and bulb into agreement with 3D. The new interactive table, log correction and light model are runtime work. They were deliberately kept out of the offline reference. The first draft lost an unused packed image on save and was retained outside the active asset catalog. The r2 file reopened with all 56 packed images and exact corrected transforms. The [edition record](artifacts/phase2b3e/reference/edition.json) and [12 Cycles references](artifacts/phase2b3e/reference/renders.json) identify the accepted bytes. Six earlier 3C views are reused in place and [six supplementary frames](artifacts/phase2b3e/approved/) complete X.

The shade is 162.84 mm wide, with approximately 30 mm clearance to each book run. The base rests at 1.2545 m with a 32.9 mm setback. The 3D.1 hash and placement replay covers 180 prior checks including 160 books and eight shoes. [Runtime inspection](blender/phase2b3e/supports.py) tests indexed world geometry. All eleven added relationships pass. Resting tolerance is 0.5 mm. The intentional 0.14 mm cover offset has a 0.1 mm tolerance. Two spectacle arms now clear by 0.0004 mm. Six injected lift and burial cases fail as intended. Brass collars, handles, foliage attachments and thin mouldings are joined parts.

[The fuel solver](blender/phase2b3e/fuel.py) uses projected triangle vertices and edge crossings on the original stack. [The patch](src/world/logs.json) binds vertex runs to that specific GLB. It moves matching grain, bark and checks as complete pieces. Two logs rest on the grate and three on timber. Absolute rest gaps stay below 0.011 mm against a 0.15 mm allowance. [Results](artifacts/phase2b3e/release/supports.json) cover geometric support, with friction, centre of gravity and moving collisions outside the test.

Camera D remains at (−1.73, 1.14, −3.45) with its original target, vertical 67° field and clipping. The four landmarks remain within 0.56 px of their reference at 1440 × 900. The in-game action fades and changes pose at its midpoint. The [intermediate inspection](artifacts/phase2b3e/release/C-Mid.png) and the 25% and 75% poses interpolate a possible path for visual review only. They do not replace the transition.


## Hardware results

The principal series ran in a hardware-accelerated Chromium 161.0.8219.4 window on a private Windows desktop, Intel Core Ultra 9 185H, Intel Arc integrated graphics, ANGLE D3D11, 2560 × 1600 panel at 240 Hz. All 18 [timed windows](artifacts/phase2b3e/qualified/power.json) passed the AC check on Balanced power. The app used Balanced, 1440 × 900, DPR 1, the usual 60 FPS limit and 180 warm-up draws. Three one-minute runs per cell rotated BCD, CDB and DBC. The middle round started with the walking route. Every walk used the keyboard shuttle, every seat used the real controller. The [trials](artifacts/phase2b3e/qualified/primary/trials.csv) retain interruptions. The [first matrix](artifacts/phase2b3e/primary/trials.csv) predates the final UV changes and is excluded from this release table.

| Mode and route | FPS | Mid ms | p95 ms | p99 ms | Max ms | >20 | >33.3 | CPU ms | GPU ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B seat | 59.92 | 16.7 | 16.8 | 17.1 | 60.1 | 29 | 7 | 1.7 | 10.76 |
| B walk | 59.71 | 16.7 | 16.8 | 16.9 | 529.3 | 10 | 4 | 1.9 | 8.96 |
| C seat | 59.96 | 16.7 | 16.8 | 17.0 | 72.5 | 8 | 2 | 2.1 | 12.53 |
| C walk | 59.97 | 16.7 | 16.8 | 16.9 | 45.8 | 10 | 4 | 2.4 | 10.34 |
| D seat | 59.99 | 16.7 | 16.8 | 17.1 | 41.7 | 741 | 2 | 2.1 | 12.37 |
| D walk | 59.97 | 16.7 | 16.8 | 16.9 | 66.7 | 5 | 3 | 2.5 | 10.08 |

FPS uses total frames over total seconds. Time columns use the median of trial statistics except for the maximum. Counts are summed. CPU covers submission and any waits. GPU comes from asynchronous elapsed queries around the renderer. The benchmark records rendering without adding readback or forced synchronization. The live setting adds 1.78 ms seated and 1.38 ms walking to median GPU time versus B, leaving 0.47 ms under the 13 ms seated goal. Averages near the cap cannot establish headroom.

| Seat | Calls | Triangles | Geometry allocations | Texture allocations | Estimated texture MiB | HTTP MiB | Fresh process s | Later s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B | 96 | 273,620 | 61 | 59 | 82.48 | 10.72 | 15.10 | 1.95 |
| C | 95 | 311,872 | 76 | 64 | 90.02 | 14.01 | 28.46 | 2.44 |
| D | 94 | 311,870 | 75 | 64 | 90.02 | 14.01 | 27.93 | 2.44 |

The [material ledger](artifacts/phase2b3e/textures.csv) includes mip levels and conservatively counts some hidden resources. The separate point sprite adds about 0.005 MiB. Shadow targets, driver overhead and transient buffers are outside the estimate. The live seat adds 38,252 visible triangles, five texture allocations, 7.54 MiB estimated texture storage and 3.30 MiB total transfer relative to B. The opt-in resource group is essential for C. Successful BC7 loading skips the fallback albedos. B and C both include roughly 530 KiB of decoder payload.

Cold means one fresh Chromium process per mode, local HTTP and existing OS and driver caches. Ready means the first observed draw after asset readiness. In the rotated process, the first B, C and D observations took 14.38, 16.76 and 2.41 seconds. Later is the median of the following five new contexts per mode. In C the later decoder median was 698 ms and the added surface load measured 641 ms. Startup tasks can overlap. The additional surface acquisition took about 6.95 seconds in the fresh C run, and the underlying tier installed after roughly 11.58 seconds of work. Work after loading, including first-use shader and driver activity, warrants its own trace before assigning the remaining delay. These are local measurements, with no WAN delivery test.

### Animation, pacing and stability

The [calibrated diagnostic](artifacts/phase2b3e/trace/C-Walk-2.json) recorded a 550.8 ms interval. Chromium spent 551.97 ms in *gpu_info_collector::CollectDawnInfo* on CrGpuMain. The task began about 3.2 ms before the frame gap. The prior GPU query was 13.43 ms and CPU submission was 2.4 ms. Trace drift was 0.037 ms with no reported event loss. No garbage collection, downloads, shader compilation, buffer creation or texture upload calls were observed over the gap. This directly accounts for a delay in the separate trace. The main B walk recorded 529.3 ms about 120 s after browser metadata capture. The pre-finish B walk recorded 637.5 ms. Similar timing alone cannot establish that they had the same cause. The other traced gaps, including a 116.9 ms interval, remain unresolved.

The third static seated minute returned 60.00 FPS with p95 and p99 at 20.9 ms. It accounts for 736 of the 741 static seat intervals over 20 ms. The peak was 22.4 ms with no long JS tasks and a 15.25 ms maximum GPU query. Five panel periods at 240 Hz are 20.83 ms. This is consistent with irregular callback cadence. The original trial only records individual events above 33.3 ms. The [separate callback observer](artifacts/phase2b3e/cadence/D-D-1.json) matched 3,601 intervals in 14,381 callbacks. It caught one 20.9 ms draw interval followed by 12.5 ms, consistent with five and then three refreshes. It did not reproduce the large cluster. No scheduling change is justified by that isolated pair.

The [15-minute continuous seat](artifacts/phase2b3e/endurance/soak.json) held 64 textures, 76 geometries, 25 requests, 315 DOM nodes, one document and 63 listeners. The live JS heap fluctuated between 11.14 and 23.82 MiB. This window shows no sustained increase in those counters. It cannot rule out driver leaks. The minute medians for GPU time were between 12.52 and 12.77 ms. There were 42 gaps above 33.3 ms. Minute two reached a p99 of 20.6 ms and included a 533.8 ms gap without tracing. Frame delivery remains a limitation for a long-running experience.


### Smaller and larger buffers

At 1280 × 720 the live seat and walk both returned 60.00 FPS with 9.58 and 7.82 ms GPU medians. At 1920 × 1080 those results fell to 50.01 and 56.40 FPS at 17.91 and 14.11 ms, with p99 values of 30.2 and 27.9 ms. The static 1080p seat reached 50.53 FPS. The B seat also missed 60 at 54.28 FPS and logged one 548.6 ms gap. These are single 12-second diagnostics per mode and route. They merit a longer run on a second device. No resolution, quality or framing changes were made to the 1440 × 900 primary comparison.

[Feature checks](artifacts/phase2b3e/isolate/cost.json) removed one feature at a time and compared eight seconds against the average of its two adjacent controls. Disabling all flame sheets recovered 0.26 ms GPU. Removing only the reflection streak recovered 0.15 ms, and removing the local receiver treatment as a whole recovered 0.31 ms. Disabling all shadow reception including existing room shadows recovered 1.39 ms GPU but had poorer frame delivery during that short sample. The interventions overlap and control medians vary. Avoid adding these values or interpreting small differences as precise independent costs. In the principal trial C minus D was +0.16 ms GPU seated and +0.26 ms walking. The largest return for the visual cost came from giving the masonry, cloth and wood different local light responses and preserving the baked contacts. Retain those and the layered fire.

## Artistic decision and next checks

The seat and its approach read as one place. The new silhouette of the reading table and the red textile make a convincing foreground from opposite sides. The centre of the fire stays bright as the eye moves into darker brick. On a fixed patch of the limestone pier the median output luma moved from 214 in B to 160 in C, close to 163 in approved 3C. The rug went from 113 to 60 versus 92. The stair return reads 13 versus 47. These 0–255 image values describe the captured composition, including the offline colour transform. They are not physical luminance measurements. Across 16 frames covering 4.75 seconds, mean RGB channel range above the cup was 17.84 against 0.65 immediately beside it. The still wood trim varied by 0.42 and the region around the flames by 44.58. The browser remains darker below the stairs and flatter at polished edges. The lower upholstery seam, angular bark, thin leaves and flame ribbons are still apparent at close range. The gallery light and adjacent furnishings are from earlier work. The limited reflection model cannot show the rest of the room.

Real time merits an extended ambience trial because the visitor can change seats and walk naturally into the scene. A fixed Cycles production could still provide softer contact, deeper bounce light, more convincing reflections and volumetric fire. No audio, video, new navigation, public default change or further conversion was added.

[Verification](VERIFICATION.md) records the production build, 26 unit and 32 browser tests, the physical regressions, 23 isolated handoff tests and seven preservation tests. All passed. A first launch can report an ANGLE X4122 arithmetic precision warning. The programs linked and the surfaces rendered on this machine. WebGL recovery uses a reload after the restored event.

The protected r2 file is in [the approved catalog](scripts/handoff/approved.json). The release and deep verification checks found 126 local artistic inputs and no missing or changed pins. The Git tree is based on 6484efa with the changes still local. Handoff status reported 1,356,655,865 bytes for first preparation, no accepted or incoming baseline and no receiver receipt. The dry run correctly stopped at uncommitted source. The independent checkout, approved originals and recovery packages remain separate. No handoff, OneDrive baseline, commit or push took place.

Keep this visual direction and reuse the compact shared materials, placement receivers and support tests one zone at a time. Profile first-draw program cost, reduce segments on small brass details, revisit 1080p pixel cost and qualify the second physical computer before expanding. Run the [independent Windows qualification](blender/phase2b3e/README.md) with AC attached and matching code and runtime asset digests. No second-machine measurements were available.

**CONDITIONALLY APPROVE** · Retain the setting as an opt-in art reference until the load delay, rare stalls and second-machine results have been reviewed.
