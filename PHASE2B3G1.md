# Phase 2B.3G.1 · The west counter and pastry display

**1 January 2027 · GIGACOMPUTER · CONDITIONALLY APPROVE.** The service front is an opt-in extension of Progressive. Keep the original entrance as the default. Repeat the measurements on the other computer before deciding whether to extend the bar.

[Illustrated audit](Winter-Cafe-Technical-Audit-Phase-2B.3G.1.pdf) · [Measured results and build SHA-256](Winter-Cafe-Technical-Audit-Phase-2B.3G.1.json) · [Blender workshop](blender/phase2b3g1/README.md) · [Input and output hashes](public/assets/west/v1/edition.json) · [Credits](blender/phase2b3g1/provenance.json) · [Baseline](PHASE2B3F.md)

## Open the room

```powershell
Set-Location C:\Development\ambienceGenerator
npm.cmd run build
npm.cmd run preview
```

| Local comparison | How to inspect |
|---|---|
| [Original](http://127.0.0.1:4173/) | Default 2B.2 |
| [Live fireside](http://127.0.0.1:4173/?hearth=fireside) | 3E full surfaces |
| [Progressive](http://127.0.0.1:4173/?hearth=progressive&quality=balanced&rate=60) | 3F reference, B in the results |
| [West](http://127.0.0.1:4173/?hearth=progressive&quality=balanced&rate=60&counter=west) | G.1, W in the results. Walk toward the fire and look left past the stools. |
| Controls | Substitute a value below for `west` and reload. The counter switch only works on the local Progressive path. |

| Value | Key | Changes to the West build |
|---|---|---|
| `joinery` | K | Cabinetry, slab and hardware, with their contacts. Omits the display. |
| `no-food` | P | Omits food and serving batch, their cards and contact shadows. |
| `no-glass` | G | Omits all five transparent panels. Retains the plates and framing for cost isolation. |
| `unlit` | S | Removes local baked accents, strip contribution and contact meshes. Retains base shading and glass. |
| `compact` | T | Keeps both entry maps. Other areas still promote. |
| `webp` | V | Loads full WebP for the west plates only. |
| `west` with `quality=high` or `quality=auto` | J, Y | Existing native High and Automatic controls. |

Controls are diagnostic omissions, so their contents can appear unsupported. Some still request the same small common inputs. Only W is the complete artistic edition. Without an active counter the browser does not request its code chunk, scan or maps.

## What changed

The [approved 3C bar](PHASE2B3C.md) gives the dimensions and evening reference. The r2 working copy retains the full scene, switches 18 guest fronts and end panels to oiled walnut and links the reduced scan at seven source placements. The interactive version uses the original service run centred at (−5.05, 0.34) in X,Z. The 4.78 × 0.99 m slab finishes at 1.145 m. Each door gets a field, stiles, rails and brass bead. The longer direction of each member controls the grain. Small changes of UV origin and shade break up repetitions.

The case is 1.229 m long. The front, ends and lid are 6 mm, the shelf 7 mm. Five scanned croissants and five individually shaped pains au chocolat occupy two paper-lined trays. Six turned plates carry tarts and opéra on the shelf. The original French cards, shades of crust, edge profiles, baked spiral ends, berry clusters and dark garnish distinguish the four groups. The glass catches a suggested window and amber strip as the viewer moves. No scene transmission, new light, shadow pass, reflection target or global exposure change was added. Single-batch transparency can still sort imperfectly when layers overlap. The back shelving, espresso equipment, stools and surrounding room retain their earlier representations.

### From Blender to a draw

1. Reopen the protected 3C master by SHA-256. [Build a separate copy](blender/phase2b3g1/README.md), record selection counts and export a UV-preserving 994-triangle croissant GLB. Never save over the packed scene. `verify_edition.py` checks both files, matching matrices, packed images, linked scans and source and derivative hashes.
2. [Build the texture plates](blender/phase2b3g1/plates.py) from the existing CC0 Dark Wood and Croissant maps, 3C cards and seeded surface artwork. The interactive case is reconstructed by [west.ts](src/world/west.ts), [westMesh.ts](src/world/westMesh.ts) and [westPastry.ts](src/world/westPastry.ts). Profiles and dessert placements go into indexed buffers with named spans. A shared geometry template is stamped at assembly time, avoiding per-item draws.
3. Use the existing AssetLibrary and Delivery queue, zone `espresso`. The entry requests are one lazy module, `beurre.glb`, `entry-fond.webp` and `entry-grain.webp`. Wait for the room and the compact group. Verify the 20 labelled original instances and assemble all replacement meshes before hiding those instances. On an essential error the old counter stays. Undo this compaction before releasing the other room batches.
4. Register the two full maps in the existing [finish queue](src/assets/finishes.ts). Use the shared Basis worker for UASTC or fall back to WebP per map. On double failure retain the compact plate. The primary sampler is sRGB. The second uses the Basic material’s linear `alphaMap` slot, replaces its shader chunk and reads red and green slopes and blue roughness. It supplies no opacity to the solid material. Every solid batch binds the same material. UVs, geometry and shader variants remain stable. The queue uploads once and retires the old sampler on swap. Disposal collects shared resources once.
5. Draw the opaque foreground early. Local colour, recess shading, warm strips and the directional sheen replace the more expensive fragment lighting from the second study. Depth-tested contact gradients precede the glass. Neither transparent batch writes depth. No frame-by-frame sorting of individual panes or pastries is needed at the inspected angles.

| Indexed batch | Triangles |
|---|---:|
| Cabinet, slab, hardware | 6,656 |
| Case structure | 1,028 |
| Food, trays, plates, cards | 11,714 |
| Glass | 60 |
| Contact shading | 1,600 |
| Total | 21,058 |

The original 3C selection was 374,786 placed triangles within a 1,797,598-triangle bar. This is a 94.38% reduction for the customer selection including a smaller assortment. The browser changes the arrangement, so this figure describes the scope of the replacement. It does not compare meshes one for one. Net visible differences depend on frustum culling and surviving instance batches.

## Inspection and support

The first study caught backwards lettering and crowded trays. The second changed browning, contact, end details, shelf readability and reflections. Its short pilot at the case rose from roughly 5.72 to 10.31 ms GPU. The third moved work to vertex colours and a limited view-dependent response, then the release refined crust brightness and brass. An earlier candidate had 1.5 mm of daylight where the end panes crossed the bevel. Widening the bed to 1.228 m and reducing the edge bevel to 1.5 mm put both ends on the flat without enlarging the case.

[validate.py](blender/phase2b3g1/validate.py) uses the indexed runtime vertices in world space with the earlier placement and triangle-separation tools. It checks bearing faces, glazing channels, contact depths, neighbouring pastry footprints and stool clearance. The floor tolerance is 0.30 mm. Typical supports allow 0.45 mm and the front channel 0.50 mm. Handle bosses have a separate socket allowance. The stool seats clear the top by 235 mm and the rail by 137 mm in plan. All 345 checks passed across 334 spans. The validator caught a floating croissant, buried roll, floating plate, shifted glass, raised carcass and buried boss. The validator only checks declared relationships. All 79 colliders, seat records and ten inspection matrices match. No new collision proxy was needed.

The archived viewer pairs previous, west, approved Cycles and three study variants. Each primary set has ten 1440 × 900 views. Three additional triplets at native High 1920 × 1080 cover Counter, Pastry and F. The Balanced pixel cap produced smaller 1517 × 853 buffers in a separate 16:9 check. Those files are excluded from the HD deliverables. Blender reopens the original 3C for each series with the browser projection and one world-basis conversion. These are denoised Cycles references, 16 or 24 samples. Offline glass, indirect illumination, fruit, equipment and background dressing still read more naturally. The approach and counter frames judge the actual customer view. Low joinery and close contact frames are diagnostic only. The baseline’s ten PNGs were byte-identical before and after integration on this machine. The West fireside D capture was also identical. See the audit for embedded comparisons.

## Local qualification

Intel(R) Core(TM) Ultra 9 185H · 161.0.8219.4 Chromium · Intel Arc integrated, ANGLE D3D11 · AC · Balanced, 1440 × 900, DPR 1, 60 FPS limit. The original 2B.3F.1F report was unavailable locally. The supplied earlier figures give context. The table uses new comparisons on the same build. The second physical computer is pending.

Three alternating one-minute windows per cell with warmup and timer queries. Each cell reports the median of the per-trial statistics, except Worst and event totals. Walking uses the existing forward and reverse route. Draws and triangles sample every 15 draws. Pastry, Wide and F use the seated scheduler with a fixed matrix and the original projection. Camera D retains its actual seat. The measurement record checks matrices directly. The seated label alone does not determine the inspection pose.

| View | FPS | Interval median / p95 / p99 | Worst | >20 / >33.3 | CPU median | GPU median / p95 | Calls | Triangles | Geometries / textures |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D B | 59.98 | 16.7 / 16.8 / 16.9 | 55.0 | 18 / 7 | 2.00 | 12.87 / 14.29 | 95 | 308,032 | 71 / 63 |
| D W | 59.97 | 16.7 / 16.8 / 17.0 | 558.1 | 28 / 7 | 2.20 | 12.72 / 14.04 | 94 | 307,724 | 76 / 65 |
| Walk B | 59.85 | 16.7 / 16.8 / 16.9 | 154.2 | 17 / 7 | 2.40 | 10.39 / 13.56 | 105.6 | 310,312 | 71 / 63 |
| Walk W | 59.92 | 16.7 / 16.8 / 16.9 | 58.4 | 30 / 7 | 2.40 | 10.68 / 13.96 | 106.9 | 315,466 | 76 / 65 |
| Pastry B | 59.84 | 16.7 / 16.8 / 17.6 | 95.7 | 32 / 11 | 1.30 | 5.03 / 6.89 | 74 | 209,956 | 76 / 66 |
| Pastry W | 59.92 | 16.7 / 16.8 / 18.7 | 58.3 | 145 / 7 | 1.40 | 4.27 / 5.80 | 78 | 230,706 | 81 / 68 |
| Wide B | 59.94 | 16.7 / 16.8 / 16.8 | 83.3 | 12 / 8 | 2.20 | 9.32 / 10.70 | 117 | 296,508 | 75 / 65 |
| Wide W | 59.95 | 16.7 / 16.8 / 16.9 | 155.9 | 32 / 14 | 2.30 | 8.59 / 10.31 | 122 | 317,306 | 80 / 67 |
| F B | 59.79 | 16.7 / 16.8 / 17.0 | 104.8 | 53 / 13 | 2.60 | 9.77 / 11.47 | 132 | 306,376 | 77 / 66 |
| F W | 60.00 | 16.7 / 16.8 / 16.9 | 150.3 | 6 / 2 | 2.90 | 9.13 / 10.39 | 137 | 327,174 | 82 / 68 |

All timings are milliseconds. CPU measures submission. The renderer counters cover allocated geometry and textures at sample time. GPU deltas by view are D −0.15, Walk +0.28, Pastry −0.76, Wide −0.73, F −0.64. Negative differences can reflect occlusion and noise. See the audit budget on page 17 and individual per-view series in the summary.

At the glass West reached 20.9, 17.4 and 18.7 ms p99. The primary 558.1 ms pause at D has no trace. Separate 533–562 ms stalls in both versions overlapped Chromium’s CollectDawnInfo near 120 seconds. The shorter misses remain unresolved. The walking trace recorded 545.9 ms, the West close-up 532.6 ms and Progressive close-up 561.9 ms. Their GPU collection calls lasted 543.6, 541.7 and 561.2 ms. Starts were 119.586, 119.666 and 119.648 s after the recorded harness start. Absolute clock drift stayed below 0.13 ms with no reported loss, visibility change, new network resources, shader links, uploads or readbacks during those probes. The close West probe observed 13 draws over 20 ms. Four included one browser callback interval over 20 ms. The instrumented p99 was only 17.7 ms. A joinery-only diagnostic also reached 20.9 ms p99 without any display. Removing the glass alone cannot establish a fix. Preserve the earlier 3F evidence and qualify the short misses independently.

### Delivery and memory

Across the same release, enabled versus disabled, West adds 1,145,321 encoded bytes. Entry increases from 7.571 to 7.629 MiB and deferred bytes from 6.964 to 7.998 MiB including the shared Basis decoder. This counts encoded response bodies on localhost. The disabled comparison includes 693 more shared bytes than the unedited build. Six additional requests each occurred once.

The 384² and 192² compact WebP plates promote to 1024² BC7 sRGB (11 mips) and 512² BC7 linear (10 mips). Total estimated texture residency moves from 90.027 to 91.694 MiB. The peak west group during promotion was 2.417 MiB. Observed texStorage2D and deleteTexture events establish overlap by object ID. The estimates include mip tails, exclude driver overhead, and cover GPU textures only.

| Local startup | B interactive / full draw | W interactive / full draw |
|---|---:|---:|
| fresh | 6434 / 7024 ms | 6522 / 7154 ms |
| context | 1817 / 2448 ms | 1884 / 2619 ms |
| warm | 1758 / 2302 ms | 1805 / 2408 ms |

Each startup figure is a median of three. Fresh process, new context and warm cache start at navigation. Full draw follows the completed delivery promise. These are local timings with allocation observation enabled. They exclude browser launch.

### Diagnostics

| Control at glass | GPU median / p95 | FPS | p99 | Calls | Triangles | Map estimate | Buffer |
|---|---:|---:|---:|---:|---:|---:|---:|
| W | 3.87 / 5.49 | 60.00 | 17.5 | 78 | 230,706 | 91.694 MiB | 1440 × 900 |
| K | 4.15 / 5.94 | 60.00 | 20.9 | 75 | 216,432 | 91.694 MiB | 1440 × 900 |
| P | 3.89 / 5.27 | 60.00 | 17.0 | 77 | 217,584 | 91.694 MiB | 1440 × 900 |
| G | 3.76 / 4.91 | 60.00 | 17.0 | 77 | 230,646 | 91.694 MiB | 1440 × 900 |
| S | 4.41 / 5.66 | 60.00 | 17.3 | 77 | 229,106 | 91.694 MiB | 1440 × 900 |
| T | 3.69 / 4.83 | 60.00 | 17.3 | 78 | 230,706 | 90.965 MiB | 1440 × 900 |
| V | 3.89 / 4.79 | 60.00 | 17.5 | 78 | 230,706 | 96.694 MiB | 1440 × 900 |
| J | 3.88 / 5.25 | 60.00 | 17.5 | 78 | 230,706 | 91.694 MiB | 1440 × 900 |
| Y | 3.81 / 5.11 | 60.00 | 16.9 | 78 | 230,706 | 91.694 MiB | 1440 × 900 |

Single 12-second windows above. Complete minus no-glass was +0.10 ms. This pair includes changed coverage. Do not sum these controls. At D, separate 15-second GPU medians were J 12.51 ms, Y 12.66 ms, V 12.73 ms. Automatic can vary its drawing buffer. High, WebP and Automatic do not substitute for the Balanced comparison.

### Wider viewport

| 1920 × 1080 viewport | Drawing buffer | FPS | GPU median / p95 | Interval p99 |
|---|---:|---:|---:|---:|
| Progressive High · D | 1920 × 1080 | 51.93 | 17.25 / 18.25 | 25.1 |
| Progressive High · Pastry | 1920 × 1080 | 57.42 | 7.35 / 8.53 | 17.0 |
| High · D | 1920 × 1080 | 51.76 | 17.34 / 18.57 | 25.1 |
| High · Pastry | 1920 × 1080 | 60.00 | 6.36 / 7.27 | 20.8 |
| Automatic · D | 1517 × 853 | 60.00 | 12.00 / 12.99 | 16.9 |
| Automatic · Pastry | 1517 × 853 | 60.00 | 3.82 / 5.23 | 17.5 |

Separate 12 s diagnostics only. H uses Progressive High, J uses West High and Y uses West Automatic. Only the High cases shade the full viewport. Use the actual buffer above when interpreting results.

## Verification and decision

- **Build and unit tests** — TypeScript passed. 34 tests passed. All 57 build hashes match.
- **Browser regression** — 41 passed including navigation, fallback and disposal.
- **Support and timing** — 19 utility tests, 345 checks and 6 injected faults passed.
- **Handoff and recovery** — 23 handoff and 7 preservation tests passed.
- **Artwork** — 130 verified locally. R2 matches 56 images and 80 matrices.
- **Parent baseline** — 126 files and 101 stored objects verified. Four local additions.

Retain this local visual edition. Hold further expansion for close-view pacing work and a second-device check.

### Local and accepted artwork

The original accepted parent still matches every one of its 126 paths and 101 distinct objects. All 106 original pins remain. The first working copy lost the unused packed Image_16 during Blender save. It is retained as a protected record. Use [West-Counter-G1-r2.blend](blender/authored/phase2b3g1/r2/West-Counter-G1-r2.blend) for development. R2 gives all packed images an explicit Blender fake user. The readback matched all 56 embedded files by name and SHA-256, 80 transforms and ten input hashes. The regenerated scan matched the tested runtime hash.

The two studies and selection records add 220,980,505 bytes in four new objects. The local inventory contains 130 files, 105 objects and 110 catalog pins. No previously approved paths changed. There was no incoming handoff. The configured `handoff:status` and `handoff:verify` guard flags the older shared manifest because it lacks the new pins. This is an outstanding synchronization difference. Local deep verification used the existing command in an empty, separate profile. For a local-only repeat, run the following in a **new** PowerShell window and close it afterward. This checks the workspace alone. It does not certify the shared manifest.

```powershell
Set-Location C:\Development\ambienceGenerator
$env:WINTERCAFE_HOME = Join-Path $HOME ("WinterCafe-Work\West-verify-" + [guid]::NewGuid())
npm.cmd run handoff:verify -- --deep
```

The ordinary configured commands should remain in use for synchronization. A later source review and authorized incremental publication against the existing accepted parent must precede the receiving check. Never initialize a second baseline. No new handoff, receipt or remote commit accompanied this review.

## Qualify a second computer

Obtain the same reviewed G.1 **source and runtime files** before timing. The original ae7b4bfa0fcafb5080fd854ed310ee9aac5245d3 alone predates the local changes. Follow [HANDOFF.md](HANDOFF.md) separately for Blender reproduction. A browser run requires only the matching Git files. Keep this workspace and output outside every synced directory. Connect AC power, use the same display and power conditions throughout, leave port 4392 free, close expensive background tasks and run one worker at a time. Use Windows, Node with npm, Python 3.11+ or Blender’s Python, and the locked Playwright Chromium. The launcher checks the build against every entry in the audit JSON.

```powershell
Set-Location C:\Development\ambienceGenerator
git status --short --branch
git rev-parse HEAD
Get-FileHash public\assets\west\v1\edition.json -Algorithm SHA256
npm.cmd ci
npx.cmd playwright install chromium
$run = Join-Path $HOME ("WinterCafe-Work\West-" + (Get-Date -Format yyyyMMdd-HHmmss))
npm.cmd run west:qualify -- $run --suite all
if ($LASTEXITCODE) { throw "Keep this run for inspection and use a fresh folder on retry." }
Get-Content "$run\power.json"
Get-Content "$run\qualification.json" -Raw | ConvertFrom-Json | Select-Object cpu,gpu,browser,productionHash,assetVersion
```

Use `--suite quick` with a different empty destination for the short close-view pair, `primary` for the 30 one-minute measurements and captures or `diagnostics` for the controls, startup and traces. Each run creates a new folder. Keep `display.json`, `build.json`, `power.json`, `qualification.json` and the raw records together. Check the power event window and look for per-run misses before comparing groups. Software renderers are rejected. The private desktop keeps Chromium invisible. The interactive benchmarks are hardware-accelerated, separate from headless regression checks. Cross-device screenshots can differ. Keep the existing same-device thresholds.

**Local evidence.** The independent folder is named `West-3G1-1798860044040` under the primary machine’s local work vault. Open `INDEX.md`, `Compare.html` and `SHA256SUMS` there. The shipped report and JSON stand alone. Raw screenshots, traces and build trees are outside Git and the exchange. A fresh Windows checkout can run the procedure above without that folder. Nothing was committed, deployed or published for this review.
