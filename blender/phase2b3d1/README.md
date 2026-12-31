# Hearth resource study · 2B.3D.1

Use the [study report](../../PHASE2B3D1.md), [image divider](../../artifacts/phase2b3d1/compare.html) and [texture ledger](../../artifacts/phase2b3d1/textures.csv) together. The design evidence is specific to these placements. The exporter reads the approved 3C scene in background mode. It never saves that scene. The corrected 3D v2 GLB supplies the first two low meshes.

## Reproduce on either computer

Open the independent checkout outside all synchronized folders. Use the same Git revision and the same release hashes on both machines. The current checkout includes local changes. A clone of its recorded HEAD alone does not contain this study. Use the [handoff procedure](../../HANDOFF.md) separately for source coordination and protected artistic inputs. Only Git files, Node, the installed npm dependencies, Python 3.11+ and Playwright Chromium are needed for browser measurements.

```powershell
Set-Location C:\Development\ambienceGenerator
npm.cmd ci
npx.cmd playwright install chromium
$run = Join-Path $env:USERPROFILE ("WinterCafe-Work\Scale-" + (Get-Date -Format yyyyMMdd-HHmmss))
py -3 -B blender/phase2b3d1/benchmark.py $run --suite all
```

Use `--suite primary` for the matched 36 runs alone, `--suite quick` for a smoke test or `--suite diagnostics` for the separate diagnostics. Each invocation needs a new destination. The launcher builds locally and uses a separate, non-interactive Windows desktop without switching the user's display. Each trial runs in a new context. The graphics card, browser, ANGLE string and compression extensions come from the actual session. The harness rejects software adapters and wrong presets. Keep the computer awake, plugged in, on Balanced power and the same display refresh when practical. The first machine reported 240 Hz with a 60 FPS application limit. Keep any different panel rate in the result. Close other renderers, avoid thermally constrained conditions and record the driver and display configuration. Do not benchmark beside another run. Do not read headless regression timings as GPU results.

The main result is `benchmark.json`, accompanied by CSV, the individual trial JSON files and a hash ledger for the build. Compare medians and worst runs per camera with the first machine. Check the selected transcode format separately. Local HTTP transfer is a byte count, not a prediction of WAN latency. Keep a mismatched device as a separate data series. The optional diagnostic sequence includes one new Chromium process per variant, trace runs, resolution checks, a 30-second reverse-order 1080p check, an uncapped probe and an uninterrupted 15-minute seated session. A fresh browser process can still use OS file and driver caches. The separate two-minute A seating control traces only its second minute. The snapshot in `display.json` records the reported video controllers, refresh and driver.

## Build the derivatives

Use an idle machine with Blender 5.3.1 and the pinned source files. The isolated development tool is the Windows SSE build shipped by `@gpu-tex-enc/basis@1.16.4`. Its version string reads 1.16.3. Only the existing Three.js transcoder JS and WASM ship to clients. The encoder is outside Git. Use a locally available verified encoder and matching Pillow install for an offline run.

```powershell
Set-Location C:\Development\ambienceGenerator
$blender = (Get-ChildItem "$env:ProgramFiles\Blender Foundation\Blender 5.3*\blender.exe" | Select-Object -First 1).FullName
$python = Join-Path (Split-Path $blender) '5.3\python\bin\python.exe'
$lab = Join-Path $env:USERPROFILE ("WinterCafe-Work\Derive-" + (Get-Date -Format yyyyMMdd-HHmmss))
New-Item -ItemType Directory $lab
$tools = Join-Path $lab 'tools'
& $python -m pip install --target $tools Pillow==13.0.0
npm.cmd install --prefix "$lab\encoder" --no-audit --no-fund --ignore-scripts @gpu-tex-enc/basis@1.16.4
$basis = Join-Path $lab 'encoder\node_modules\@gpu-tex-enc\basis\bin\win32-x64\basisu-sse.exe'
$env:PYTHONPATH = $tools
$flags = @('-b','-t','4','--factory-startup','--disable-autoexec','--python-exit-code','1','-P')
npm.cmd run handoff:verify -- --deep
& $python -B blender/phase2b3d/verify.py --full
& $python -B blender/phase2b3d1/inventory.py
& $python -B blender/phase2b3d1/encode.py "$lab\candidate" $basis --probes "$lab\probes"
& $blender @flags blender/phase2b3d1/expand.py -- --out "$lab\candidate\extension" --pillow $tools --rays 48
& $blender @flags blender/phase2b3d1/relight.py -- --out "$lab\candidate\lighting" --pillow $tools --rays 48
```

Stop on any nonzero exit. Compare against [the release manifest](../../artifacts/phase2b3d1/release.json). Keep candidates separate until reviewed. KTX2 byte identity can depend on the encoder build. The additional print and jade swatches use unused title cells 18–19. The chair and first bay have identical positions, indices, normals and UVs to v2. The model retains no embedded surface images. The secondary GLB contains only the new bay. The shared surfaces are independent from placement lighting. The first 3D source and body of 3D evidence remain archived.

The lighting pass maps the large cushion charts to the actual high-resolution grids. This avoids casting inward from short polygon chords. Original shelf texels and lamp contacts remain untouched. The raw extension bake is an input to the dense patch pass. The runtime loads only the final lighting. For a **new** candidate use the same candidate extension as input to the patch pass.

## Geometry and placement checks

```powershell
& $python -B blender/phase2b3d1/test_placement.py
& $blender @flags blender/phase2b3d1/physical.py -- --out "$lab\physical" --pillow $tools
```

The opening record comes from the actual E capture. The cold probe exports triangles from the instanced table, cup, saucer, book and rug. For new editions capture fresh records and change the evidence root before reviewing. The validator regenerates the chart order and compares GLB bytes. Blender metres are Z-up and the runtime is Y-up. Compare each support against real triangles in the same basis. A broad box only removes distant pairs. The narrow checks use projected hulls, gravity rays and BVH triangle overlap. Use contact points for individual legs. A flat stack may support the next book. A rim, wall bracket or suspended plant needs explicit authored contacts and an anchor. Do not assume every decorative object belongs on a floor.

The lamp foot and stem tolerate 0.5 mm, chair feet 1 mm, books and ornaments 2 mm. Ordinary joints tolerate 1.5 mm. These thresholds cover export rounding, bevels and the raised base of the globe. The pedestal, saucer and rug accept only the declared socket depths. Cabinet rails are intentional joinery. Potential free-object overlaps go to review. A triangle crossing test cannot prove the absence of enclosed volumes or unseen contacts. Extend the relationship list for each new asset family. Never run these checks every frame.

## Image and timing evidence

The original corrected C was captured before changing the application. A, B and C remain selectable. H is a test-only chair increment. A zero-round command collects the ten poses. A fresh folder is mandatory for every capture. Never rerun an evidence writer over a prior edition.

```powershell
npm.cmd run build
& $python -B blender/phase2b3d1/background.py dist "$lab\pictures" ABCDHE 0 60000
& $python -B blender/phase2b3d1/background.py dist "$lab\grazing" CDE 0 60000 --grazing
& $python -B blender/phase2b3d1/background.py dist "$lab\options" TRLUW 0 60000 "--probes=$lab\probes"
& $blender @flags blender/phase2b3d1/references.py -- "$lab\reference" "$lab\pictures\C-capture.json"
node blender/phase2b3d1/check-viewer.mjs
```

T swaps in ETC1S, R tests half-dimension surfaces, L tests smaller indirect and emission maps, U restores full-size emission and W denies compressed assets to exercise fallback. These substitutions are confined to the Playwright context. The recorded options use the pilot lightmap. The first three Cycles references are reused only after matrix comparison. The other seven are rendered from 3C in memory. The 3C lamp is an earlier artistic state.

The measurement harness refuses wrong resolutions, unreachable routes and renderer failures. The main matrix has no DevTools trace or upload hooks. A separate trace records Chrome timeline events and aligns them to the page clock through start and end marks. It stores compact, sanitized gzip rows with microsecond timestamps, durations, process and thread IDs, event names and phases. `timeline.py` aligns any recorded Chromium GPU capability collection with animation and draw intervals, including warm-up. The local traces show this task on the GPU main thread roughly two minutes after launch. Preserve that initial window. Treat traces with missing marks or buffer loss as incomplete. Elapsed GPU queries can span scheduling delays. CPU submission is not a total main-thread time. The uncapped switch removes only the application cap. Browser refresh and presentation limits remain.

## Sources and storage

Use [3D provenance](../phase2b3d/SOURCES.md) for the walnut, wool and spine tooling. The new image tile is the previously licensed Art Institute of Chicago public-domain print, `print0.jpg`, credited in the [3B manifest](../../artifacts/phase2b3b/asset-manifest.v1.json). Cabinetry, ornaments, contact masks and poses are project derivatives. No new external artwork was obtained. The Basis Universal tools use the existing Three.js codec architecture. The package used to encode the files is a development dependency installed only in scratch space.

All new inputs are already present in the pinned asset inventory. Generated browser files, construction scripts and technical evidence belong with the Git source. The archived 3D working files and approved masters remain protected, independent of this experiment.

## Audit and controlled repeats

The original run retained 30 AC trials and needed six replacements. The raw timing lines for both processes are kept in the evidence directory. Re-evaluating the selection uses recorded, per-window power files. Live Windows event logs are machine-specific and can expire. `match.py` reads the two sets of power labels. `qualify.py` uses the selected measurements, evidence hashes and independent test summaries. Neither needs to edit a prior result.

```powershell
# Use a fresh local output path. This assumes the evidence for this edition is present.
& $python -B blender/phase2b3d1/qualify.py "$lab\summary.json"
& $python -B blender/phase2b3d1/test_power.py
& $python -B blender/phase2b3d1/background.py dist "$lab\short-reverse" EDC 1 12000 --trials --size=1920x1080
```

The 30-second reverse series had concurrent activity on the Intel GPU. The extra short reverse check above repeats the 12-second duration. Windows performance counters are supplemental machine observations. The JSON includes anonymized samples, without names or identifiers of other applications. The audit generator reads the adjacent published local JSON. Use Pillow, ReportLab and pypdfium2 in the development Python environment, then run `& $python -B blender/phase2b3d1/audit.py "$lab\proof"`. Review the generated proof images and audit-check file in that fresh directory.
