# Phase 2B.3F · Progressive loading, adaptive graphics and runtime efficiency

**31 December 2026 · CONDITIONALLY APPROVE.** Keep the new path available for evaluation. Its first frame contains the complete arrangement. Smaller maps let people walk before the finest surface detail arrives. The original browser setting remains the default. Qualify the other machine, investigate the long gaps and agree on a GPU budget for the next area before expanding the scene.

[24-page illustrated audit](Winter-Cafe-Technical-Audit-Phase-2B.3F.pdf) · [Measurements and individual results](Winter-Cafe-Technical-Audit-Phase-2B.3F.json) · [Verification](artifacts/phase2b3f/verification.json) · [Windows harness](blender/phase2b3f/README.md) · [Evidence index](artifacts/phase2b3f/README.md) · [3E reference](PHASE2B3E.md)

```powershell
Set-Location C:\Development\ambienceGenerator
npm.cmd run build
npm.cmd run preview
```

## Select a build

Run the app from the independent checkout. The unqualified address opens the 2B.2 default. All the switches below are local experiments. Mode letters are specific to this audit.

| Mode | Production preview | Use |
| --- | --- | --- |
| A | [Live 3E](http://127.0.0.1:4173/?hearth=fireside) | Previous rendering and loading path |
| B | [Progressive Balanced](http://127.0.0.1:4173/?hearth=progressive&quality=balanced&rate=60) | Fixed comparison |
| C | [Automatic](http://127.0.0.1:4173/?hearth=progressive&quality=auto&limit=high&rate=60) | Adapts within the selected ceiling |
| D | [30 seated](http://127.0.0.1:4173/?hearth=progressive&quality=balanced&rate=30) | Half the target submissions at a seat |
| E | [24 seated](http://127.0.0.1:4173/?hearth=progressive&quality=balanced&rate=24) | Lowest offered seated rate |
| Other presets | [Low](http://127.0.0.1:4173/?hearth=progressive&quality=low) · [High](http://127.0.0.1:4173/?hearth=progressive&quality=high) · [Ultra](http://127.0.0.1:4173/?hearth=progressive&quality=ultra) | Fixed budgets |

Open **Settings** before walking or press **Esc** while walking and open **Settings**, then use **Visual quality**, **Automatic limit** and **While seated**. The settings are separate from earlier modes and use the local key `lhiver-runtime-v1`. Visit [the saved configuration](http://127.0.0.1:4173/?hearth=progressive) to keep preferences between visits. Valid query parameters override the stored fields for that page. Choose **Come inside**, follow the centre aisle to the near side of the rug and press **E**. Use **Esc** to stand. With `&dev=1`, **F3** displays the actual buffer and draw count and **F8** suspends or resumes rendering.

## How much earlier can a visitor enter?

These are medians in seconds since document navigation. Three paired A/B runs per condition produced [36 startup records](artifacts/phase2b3f/boot/). Process creation is recorded separately. The older application accepts input while it changes furnishings. Its first draw is an early movement opportunity. The new path requires the first complete arrangement before entry. Full detail includes the final finishes. The application marks and a succeeding frame counter check readiness. A submitted draw may reach the panel later.

| Profile | 3E first draw | 3E full | New FCP | New poster | Safe entry | Entry range | New full | Full range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| New process | 6.41 | 28.02 | 0.80 | 0.51 | 6.40 | 6.19–6.43 | 6.92 | 6.71–6.93 |
| New context | 1.09 | 2.58 | 0.20 | 0.13 | 1.81 | 1.76–1.88 | 2.37 | 2.28–2.46 |
| HTTP cold | 1.06 | 2.57 | 0.15 | 0.12 | 1.84 | 1.79–1.88 | 2.41 | 2.37–2.48 |
| HTTP warm | 1.09 | 2.60 | 0.16 | 0.14 | 1.83 | 1.71–1.86 | 2.37 | 2.24–2.41 |
| 50 Mbps, 40 ms | 1.22 | 4.66 | 0.24 | 0.90 | 3.08 | 3.03–3.18 | 4.61 | 4.59–4.69 |
| 10 Mbps, 85 ms | 1.34 | 13.73 | 0.31 | 1.12 | 8.15 | 8.12–8.16 | 14.49 | 14.48–14.50 |

- Fresh-process first contentful paint fell from 6.536 s to 0.796 s. The new poster callback fired at 0.506 s, before the browser recorded paint. FCP is the better visible-content indicator. A fresh context in an existing browser showed initial content at 0.136 s with A and 0.200 s with B. Its earlier 1.09 s opportunity to move becomes 1.81 s, with no intervening furniture replacements.
- Fresh-process time to full detail fell 75.3%. Calls to `getProgramInfoLog` occupied 25.99 s in the old startup and 1.70 s in the new one. The renderer linked 70 and 51 programs respectively. The old first submission alone took 4.37 s CPU versus 1.09 s now. These observations include waits on earlier work. They do not isolate driver compilation cost. The asynchronous preparation stage took 2.41 s, the reflection probe 1.37 s, the WebGL context 0.28 s and synchronous construction 0.29 s in the new fresh process.
- The previous room requested 14.01 MiB through completion. B needs **7.57 MiB** for entry, a 46.0% reduction, including the 4.62 MiB fireplace. The decoder and KTX2 files add 6.96 MiB. Total encoded response bodies increased by 0.52 MiB to **14.53 MiB**. Warm-cache Resource Timing transfer counters fell to 7,800 and 9,600 bytes respectively. They include browser timing overhead. The total size of cached responses remains in the body-byte column.
- Under DevTools shaping, upload capacity was one fifth of download. At 10 Mbps the complete layout becomes available 5.57 s sooner but final detail arrives 0.76 s later. Local Basis initialization took 56.8 ms, rising to 558.4 ms on that link. Neither process isolation nor HTTP cache clearing resets driver and OS caches.
- In the [separate capture](artifacts/phase2b3f/sequence/sequence.json) the [shell](artifacts/phase2b3f/sequence/arrival.png), [poster](artifacts/phase2b3f/sequence/poster.png), [light preparation](artifacts/phase2b3f/sequence/lighting.png), [entry](artifacts/phase2b3f/sequence/entry.png), [compact materials](artifacts/phase2b3f/sequence/compact.png) and [final materials](artifacts/phase2b3f/sequence/finished.png) followed real events. The poster and live frame align at the tables and stairs. The parquet gains fine grain. No change in furniture layout or blank frame appeared in the samples. Capturing pictures perturbs timing.

## Entry and delivery

1. **Shell.** The HTML starts one high-priority, 3072 × 864 WebP only for the progressive URL on loopback. The input was a real 3584 × 1008 Camera A draw from the preserved 3E build, High for the uncapped width. CSS keeps vertical FOV by centring the same-height image. The vignette and sharp UI stay in the DOM. Wider than 32:9, the sides can show the base background until the scene appears. The button is disabled during preparation. There is no fictitious percentage.
2. **Essential world.** The original controller, room builder, collision batches, safe entrance, lamps and seats are synchronous. Asset work begins before the generated reflection probe. The room is complete even if a network failure requires the procedural furnishings. The fade lasts up to 420 ms and never gates interaction. Reduced motion skips it.
3. **Fireside.** The 2B.2 GLB, paired chair and shelving mesh, east bay, original lightmaps, contact masks, emission, full veneer and packed floor relief are available at the first shaded draw. The small colour, normal and finish plates are real downsampled maps. The 3E dressing depends on the fitted group and authored fireplace. A failed part retains the last safe state. No live chair or table suddenly replaces another after entry.
4. **Finishes.** Once input is safe, the world initializes the existing two-worker Basis pool for supported devices and requests only the five high-density plates. WebP is the per-plate alternative when compression is unavailable or a transcode fails. A double failure leaves the compact plate and a retry notice. A promotion preserves transfer function, UVs, sampler and material inputs. At most one queued finish upload per animation frame precedes an atomic swap of matching slots, including the paired roughness and metalness slot. The library then retires the old sampler and releases its source reference. The world owns the rest through teardown. The CPU fetch/decode queue and network timing can overlap the browser’s own internal processing.
5. **Growth.** Use a new Delivery per world and one AssetLibrary per GPU ownership boundary. Register immutable URL keys with a zone, priority, optional dependencies and a bounded retry policy. Dependencies must be acyclic. Use unique versioned URLs for byte changes and let the library key samplers by transform and transfer function. Keep work that depends on another job outside its worker until the prerequisite resolves. Give collision and route safety higher precedence than appearance. Stage replacements off-scene, validate their world-space bounds and supports, then publish the group or keep the prior state. Never retire a sampler owned by another zone. Only the fireside consumes this queue today. Entrance, espresso, windows, mezzanine and library are reserved identifiers. For another world, extend the Zone type and pass zone metadata through the library request adapter. Supply its own art and dependencies while retaining the same ownership and cancellation rules.

The four-slot queue orders ready jobs by priority. GLBs outrank compact maps and KTX2 finishes. Network or decoding failures retry once on the image and model path. A 30 s deadline bounds individual attempts. The GLB path assumes self-contained binaries. Aborting a world cancels pending requests and discards late results, although an in-flight decoder can finish internally. Page teardown and HMR remove listeners, close the scheduler and cancel loaders. Back-forward cache suspension keeps its world. A slow shell reports retry after 90 s. After context loss, the live scene recreates reflection and shadow resources on restoration. Loss during preparation offers an explicit reload.

## Shader strategy

The [preflight capture](artifacts/phase2b3f/preflight/) also compared the 2B.2 default with the original 3E build before runtime edits. The measured response bodies grew from 4.84 to 14.01 MiB, a 9.17 MiB increase. One fresh observation of each saw 40 versus 70 link calls and 13.53 versus 28.62 s elapsed. Some [early probes](artifacts/phase2b3f/prior/) sampled before the last draw. These are observations of the extra work, with too much uncertainty for a causal 15-second estimate. Use the repeated, post-draw startup series for the engineering decision.

The experiment skips intermediate draws with incompatible light and material permutations. Three.js compiles only visible, nonempty candidates in the assembled room against its actual lights. Where available, `KHR_parallel_shader_compile` allows asynchronous polling. The conventional compile path remains available. Identical local fragment patches share a label. Other feature, colour-space, map and base-program keys still apply. Shadow programs, the reflection pass and some uploads still involve first-use work. There is no `finish`, readback, trace or screenshot in the production frame loop. Developer-only hooks measure GL calls on dedicated startup pages. Performance marks bound stages that can overlap. Their durations cannot be added as independent costs.

## Pixel and time budgets

| Setting | Maximum requested area | Directional shadow | Snow points |
| --- | ---: | ---: | ---: |
| Low | 921,600 | 512² | 700 |
| Balanced | 1,296,000 | 1024² | 1,800 |
| High | 2,073,600 | 2048² | 1,800 |
| Ultra | 3,686,400 | 2048² | 1,800 |
| Automatic | Starts at or below Balanced. High is the default ceiling. | 1024² | 1,800 |

The scalar is the minimum of device ratio bounded to 0.5–2, the square root of budget divided by CSS area, and an 8192-pixel long-edge limit. Three floors both dimensions. CSS stays full screen. Projection uses the exact viewport aspect. DPR 1 never supersamples simply because a high preset was selected. The point shadow retains a 512-pixel face and PCF. Only a quality change, viewport resize or accepted step resizes the buffer.

Automatic uses approximately three-second windows with at least 45 valid submissions. Ignore the first three seconds, nonpositive intervals, gaps above 90 ms, suspension, transitions, unfinished loads and the intentionally slower seated modes. Request an asynchronous GPU sample every 15 eligible frames. The benchmark supplies its own readings to avoid nesting timer queries. More than 10% of intervals above 21 ms or median GPU above 15.2 ms for two consecutive windows reduces the budget one step. The seated threshold is four windows. Recovery needs fewer than 2% misses and median GPU below 9.6 ms for seven windows, twelve while seated. With no valid GPU clock, recovery only targets the initial ceiling. Hold a changed scale for at least nine seconds, eighteen seated. Recovery waits at least a minute after a drop. The floor is 518,400 pixels and changes are recorded in a bounded history. A slow display or persistent CPU contention can still look like graphics pressure.

The existing scheduler retains fractional deadlines. Frame deltas drive fire, steam and snow, with 100 ms as the safety cap. The 24 FPS cadence can alternate two and three refresh ticks on a 60 Hz display. Walking and transitions retain the normal 60 FPS target. Seated navigation, proximity and repeated static matrix traversal are unnecessary. The room uses static transforms after assembly. Future moving objects must explicitly update world matrices or opt back into traversal. Only the independent camera, buffers and uniforms animate here. Cached shadows are invalidated on relevant changes. Hidden pages reset cadence, stop app submissions and resume without catch-up. A developer suspension keeps the independent interface clock.

## Hardware and frame delivery

The [primary series](artifacts/phase2b3f/primary/) ran on a Core Ultra 9 185H with integrated Intel Arc, Chromium 161.0.8219.4 and ANGLE D3D11. Hardware Chromium ran on a private, invisible Windows desktop. The panel reported 2560 × 1600 at 240 Hz. All 24 measured one-minute trials ran on [AC](artifacts/phase2b3f/power.json) at 1440 × 900, DPR 1. Each case had three trials, a three-second warm-up and live effects. The order rotated. A single Camera D pose and the same two-way aisle route are used throughout. Headless regression runs contribute no hardware timings.

| Mode | FPS | Mid | p95 | p99 | Worst | Over 20 / 33.3 | CPU | GPU | Main duty | GPU ms/s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A seat | 59.87 | 16.70 | 16.80 | 16.90 | 129.70 | 14 / 9 | 2.20 | 12.98 | 21.5% | 789.1 |
| A walk | 59.67 | 16.70 | 16.80 | 16.90 | 537.50 | 24 / 12 | 2.30 | 10.86 | 22.5% | 660.5 |
| B seat | 60.00 | 16.70 | 16.80 | 16.90 | 29.20 | 7 / 0 | 2.20 | 13.16 | 22.4% | 785.8 |
| B walk | 59.97 | 16.70 | 16.80 | 16.90 | 54.10 | 6 / 2 | 2.30 | 10.58 | 22.0% | 655.4 |
| C seat | 59.98 | 16.70 | 16.80 | 16.90 | 62.50 | 3 / 1 | 2.10 | 13.23 | 20.4% | 794.9 |
| C walk | 59.98 | 16.70 | 16.80 | 16.80 | 71.40 | 275 / 1 | 2.50 | 10.68 | 23.0% | 653.5 |
| D seat | 29.99 | 33.30 | 33.90 | 34.50 | 70.80 | 5393 / 3201 | 2.40 | 13.46 | 16.3% | 410.6 |
| E seat | 24.00 | 41.70 | 41.80 | 41.90 | 43.20 | 4321 / 4321 | 2.00 | 12.72 | 11.1% | 309.7 |

FPS pools observed intervals. Percentiles and CPU/GPU columns are medians of per-run statistics in milliseconds. Worst is the maximum and counts are totals. The 20 and 33.3 ms thresholds apply to the 60 FPS cases. They are crossed naturally at 30 and 24. CPU here means elapsed submission time. Main duty is the ratio of CDP main-thread task time to wall time, including measurement and warm-up. GPU ms/s estimates submitted work by multiplying mean asynchronous query time by delivered FPS for each run. The 30 and 24 FPS settings reduced this measure by **47.8%** and **60.6%**. There were no reliable electrical, battery, thermal or system-wide utilization readings.

### Viewport, resolution and visual review

The 720p and 1440p checks use two 10-second captures per case. The 1080p checks use two 12-second captures. These shorter results help distinguish pixel cost from route cost. They are unsuitable for a thermal claim.

| CSS viewport | Mode | Actual buffer | Seated FPS | Walk FPS | Seated GPU ms |
| --- | --- | --- | ---: | ---: | ---: |
| 1280 × 720 | A | 1280 × 720 | 60.00 | 60.00 | 9.37 |
| 1280 × 720 | B | 1280 × 720 | 60.00 | 59.47 | 9.23 |
| 1280 × 720 | C | 1280 × 720 | 60.00 | 58.36 | 9.11 |
| 1920 × 1080 | A | 1920 × 1080 | 49.02 | 56.56 | 18.07 |
| 1920 × 1080 | B | 1517 × 853 | 60.00 | 59.66 | 12.23 |
| 1920 × 1080 | C | 1517 × 853 | 60.00 | 59.67 | 12.17 |
| 2560 × 1440 | B | 1517 × 853 | 60.00 | — | 12.30 |
| 2560 × 1440 | C | 1517 × 853 | 59.94 | — | 12.84 |
| 2560 × 1440 | Ultra | 2560 × 1440 | 31.91 | — | 28.80 |

At 1080p the gain comes from shading fewer pixels. Automatic kept its starting budget in the timed runs. No oscillation was observed. Sustained step-down, recovery and cooldown are exercised with controlled test inputs. A slower physical machine still needs to demonstrate those changes under load. A 1440 × 900 DPR 2 viewport used 1214 × 758 on Low, 1440 × 900 on Balanced and Automatic, 1821 × 1138 on High and 2428 × 1517 on Ultra. [Additional screens](artifacts/phase2b3f/sequence/screens.json) cover 1366 × 768, 1536 × 864, ultrawide and portrait views.

The [matched frames](artifacts/phase2b3f/visual/) include seven specific views in each of eight configurations. The first letter identifies the mode. The second field identifies the view. Compare [live 3E](artifacts/phase2b3f/visual/A-D.png), [Balanced](artifacts/phase2b3f/visual/B-D.png), [Automatic](artifacts/phase2b3f/visual/C-D.png) and [Low](artifacts/phase2b3f/visual/L-D.png). Captures use reduced motion to hold animation still. [30 FPS](artifacts/phase2b3f/live/D-D.png) and [24 FPS](artifacts/phase2b3f/live/E-D.png) also have separate live samples.

- World and projection matrices, collision data and final texture inventory agree. The largest mean absolute channel difference between the reference and Balanced among the seven views was 0.0251 on a 0–255 scale at the tabletop. Camera D measured 0.0067. The shelf matched exactly. The [new table](artifacts/phase2b3f/visual/B-Table.png) retains the cup rim, book title and spectacles. The chair piping, weave, fire layers, shadow contacts and lamp survive close inspection. Low softens fine carpet patterns and lettering. The interface stays sharp.
- In the entrance sequence the first compact frame and final live frame differed by 0.28 per channel on average. This includes animation. The compact maps can look softer during an unusually fast approach on a slow connection. The samples cannot rule out isolated flicker on other browsers or GPUs.
- The 3E brass and spectacles batch fell from 13,328 to 9,488 triangles. The smaller circular bands use 32, 40 or 56 segments. Wide arcs retain 72. The fixed seat fell from 311,872 to 308,032 triangles and still made 95 draw calls. Estimated unique texture storage including mips stayed at 94,400,476 bytes, about 90.03 MiB. The estimate excludes temporary overlap, render targets and driver costs. All five final KTX2 plates used BC7 on the observed adapter. The renderer reports 63 uploaded textures and 71 geometries on the warmed B seat. More appear after looking around the room.
- [Feature probes](artifacts/phase2b3f/cost-B/cost.json) alternated five-second interventions with controls. Removing shadow lookup saved about 2.49 ms locally. The dynamic point and its shadow together cost about 1.46 ms. Local material response and reflection streaks measured about 0.74 and 0.46 ms. Removing the entire brass batch saved about 0.31 ms. None of these savings is additive. Shadow size alone, anisotropy, transforms and steam showed little or inconsistent benefit. No independent timing gain is claimed for reducing brass subdivisions or skipping static transforms. The visible effects remain enabled.

### Sustained operation and interruptions

[Half an hour at 30](artifacts/phase2b3f/endurance/soak.json) averaged 29.98 FPS. Across all 30 minutes the renderer held 63 textures, 71 geometries and 95 calls. Requests held at 31, nodes at 409 and listeners at 67. JS heap ranged from 9.73 to 17.75 MiB and ended at 13.15 MiB. No forced collection was used in this run. In the [12-return check](artifacts/phase2b3f/repeat/lifecycle.json), walking, standing, looking in four directions and resizing warmed other surfaces. The same object identities returned each time, with 74 textures, 86 geometries, 410 DOM nodes and 67 listeners after diagnostic collection. This provides a finite observation window.

[True tab hiding](artifacts/phase2b3f/native/hidden.json) held the draw counter at 129 for 12.1 seconds. A separate ten-second manual suspension also submitted zero frames. Both froze the simulation and resumed without advancing by the hidden interval. Main duty was about 0.17% hidden and 5.18% manually suspended, with the instrumented interface still running in the latter case. Automated focus emulation kept earlier tab trials visible. Use the independent native tab switch as evidence.

The [separate diagnostic walk](artifacts/phase2b3f/trace/B-Walk-2.json) aligned an observed 550 ms gap with a 557.8 ms Chromium GPU-thread `CollectDawnInfo` call. The prior draw took 12.57 ms GPU. A 162.6 ms gap overlapped a 149.5 ms Windows VSync query. There were no new resource requests or reported trace loss. A 67.4 ms gap remains unexplained. The 537.5 ms A walk, 541.8 ms endurance pause and 562.5 ms 720p Automatic walk lack traces. Keep them unresolved. One Automatic primary walk reached 20.8 ms p99, despite the 16.8 ms median across trials. Balanced and Automatic seats were both above the 13 ms GPU guide.

The repeated timing in the short launcher checks prompted an [independent Automatic walk](artifacts/phase2b3f/trace-auto/C-Walk-2.json). The 562.5 ms gap at frame 2539 overlaps a 559.792 ms Chromium GPU-thread `CollectDawnInfo` task. The previous draw took 13.40 ms GPU. The event alignment drift was 0.041 ms with no reported trace loss. The largest gap began 119.652 s after the recorded harness start on Balanced and 119.657 s on Automatic. To reproduce this calculation, subtract the recorded UTC start in milliseconds from `trace.probe.epoch + gap.timestamp - gap.ms`. Both traces show zero new requests, no observed shader links or monitored upload calls and no quality step. That identifies a recurring browser-side interruption in these two traces. A separate 133.3 ms interval remains unexplained. The trace does not establish a cause for the other untraced pauses. For follow-up, record across the two-minute mark in another browser version and on the other device.

## Reproduce on a second computer

**Pending physical qualification.** Use the matching project files in an independent checkout, the locked dependencies and AC power. The current working tree includes the 3E baseline and this phase on top of `6484efa`. That commit alone cannot reproduce it. Compare [build hashes](artifacts/phase2b3f/build.json) first. Use the [harness guide](blender/phase2b3f/README.md) for the complete protocol, a custom destination and the diagnostic suite.

```powershell
Set-Location C:\Development\ambienceGenerator
npm.cmd ci
npx.cmd playwright install chromium
npm.cmd run runtime:qualify -- --suite quick
npm.cmd run runtime:qualify -- --suite primary
```

The launcher uses Windows Python 3.11+ or Blender’s bundled interpreter and keeps Chromium on a private desktop. Each invocation writes a fresh folder under `$HOME\WinterCafe-Work`. Compare its `qualification.json` with [the local record](artifacts/phase2b3f/qualification.json) by group, case, actual adapter, browser, compression support, power plan, refresh, viewport, DPR and buffer. Keep quick checks separate from one-minute primary results. The two local launcher checks included untraced Automatic walking gaps of 541.6 and 562.4 ms. Both remain outside the primary averages. The [confirmed eight-case export](artifacts/phase2b3f/launcher/verified/qualification.json) separates the CPU model and main-thread activity. Use `--suite all` for all principal and diagnostic trials. Never compare results across a power or sleep transition.

## Implementation and preservation

- [Delivery](src/assets/delivery.ts), [library](src/assets/library.ts), [finishes](src/assets/finishes.ts) and [resource disposal](src/assets/resources.ts) implement ownership. [Entry](src/engine/entry.ts), [graphics](src/engine/graphics.ts), [renderer](src/engine/renderer.ts), [main](src/main.ts) and [settings](src/settings.ts) coordinate presentation, timing and controls. The world uses the same public models with targeted changes in createWorld, hearthStudy, fireside, alcove and salon. The existing index and stylesheet retain the DOM overlays. Benchmark and test bridge changes expose the timing and resource snapshots.
- [New unit tests](tests/runtime.test.ts) and [browser checks](tests/runtime.browser.ts) cover dependency failures, cancellation, sharing, retirement, hysteresis, invalid settings, graphics restoration, presentation gating, seated timing and visibility. See [the full verification record](VERIFICATION.md) for counts and prior coverage. Preparing a room during context loss can require an explicit reload. The live path regenerates reflections and shadow targets after restoration. ANGLE emitted an X4122 precision warning during 3E shader setup. The programs linked and the observed frames rendered. The current fallback can open with earlier furniture if an essential model fails. Full WebP fallback may use substantially more GPU memory on devices without block compression.
- [Six WebP derivatives](public/assets/hearth/phase2b3f/v1/edition.json) reuse the recorded 3E browser frame and approved surface inputs. No new third-party license or protected Blender edition was needed. Keep the compact assets, input frame, code and audit records together. The [asset plan](ASSET_MANAGEMENT.md) and [handoff guide](HANDOFF.md) keep artistic sources separate. The local deep check verified 126 files. The handoff dry run stopped at uncommitted work. No handoff, shared baseline, Git publication or deployment occurred.
- The preflight archive of 83 inputs and the separate 41-file prior build are stored locally outside the checkout. Existing public assets, the 3E r2 master, earlier reports and evidence remain intact. No new artwork, media or environment expansion was introduced.

**Next decision.** Keep the current default until the second computer confirms both first-entry and seated behaviour. Profile the occasional long gaps and estimate peak memory through sampler promotion, including uncompressed fallbacks. Require a measured per-zone rendering budget before authoring a larger real-time scope.
