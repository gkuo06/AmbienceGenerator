# Phase 2B.3F · Runtime qualification

The benchmark uses the production browser application. No Blender render, GPU preference override or external service is required. The Windows launcher uses the local Python from `WINTERCAFE_PYTHON`, Blender or a system installation. It requires Python 3.11+, a current Node and the locked Playwright Chromium. Python scripts run without bytecode caches.

## Second computer

Work from the independent checkout. Match the complete source and public directory first. The original local revision has uncommitted changes, so checkout of the recorded upstream SHA alone is insufficient. Connect AC, record the display and power plan, avoid other GPU workloads and keep the desktop awake. Use a new local unsynchronized folder per result. Do not run the two machines’ benchmark outputs into the shared exchange.

```powershell
Set-Location C:\Development\ambienceGenerator
npm.cmd ci
npx.cmd playwright install chromium
npm.cmd run runtime:qualify -- --suite quick
npm.cmd run runtime:qualify -- --suite primary
```

By default each invocation creates `WinterCafe-Work\Runtime-3F-<timestamp>` in the current user profile. To run the complete set and choose a specific empty destination, pass a path that does not yet exist.

```powershell
$dest = Join-Path $HOME ("WinterCafe-Work\Runtime-" + (Get-Date -Format yyyyMMdd-HHmmss))
npm.cmd run runtime:qualify -- "$dest" --suite all
Get-Content -Raw "$dest\qualification.json" | ConvertFrom-Json | Select-Object -ExpandProperty trials | Format-Table group,name,preset,fps,mainDutyPct,gpuMsPerSecond
```

**quick** runs one ten-second sample per principal case. **primary** rotates 24 one-minute trials at 1440 × 900. **diagnostics** covers startup, shorter viewport checks, a separate trace, the repeated seat, a native tab switch and the 30-minute endurance pass. **all** combines the last two full suites. Allow well over an hour. Keep port 4392 free. A process with a fresh profile uses a non-interactive Windows desktop. All Chromium windows remain on that desktop. The executable rejects software rendering. Tests never switch the user's desktop. Avoid invoking measure.mjs directly.

Compare the display record, AC transitions, commit and dirty state, SHA-256 of dist/index.html, public files, actual graphics adapter, backend, driver, compression support and drawing buffer. Then compare identical trial groups in [this machine's qualification](../../artifacts/phase2b3f/qualification.json). Check the fixed baseline and fixed Balanced before Automatic. Do not treat driver cache state or a second adapter as a match for a second machine. Preserve interrupted runs and repeat on AC in a new directory. Record settings and exceptions.

## Reading the results

In `qualification.json`, each trial records the CPU model in `hardware.cpu`, the actual rendering adapter in `hardware.gpu`, its WebGL version in `hardware.api.api`, and the browser thread workload estimate in `mainDutyPct`. New raw runs keep the processor name in `cpu` and CDP samples in `mainThread`. In the initial timed files the samples occupied `cpu`. The local report reads their processor model from the matching startup record after comparing the build digest, revision, browser, memory, core count and OS. All 36 startup records agree. All 68 timed input hashes and every derived measurement were checked before correcting the summaries. Raw inputs stay unchanged. The [verified eight-case launcher output](../../artifacts/phase2b3f/launcher/verified/qualification.json) exercises the new format. See the [evidence index](../../artifacts/phase2b3f/README.md) before comparing groups.

## Measurements

- A is 3E live. B is Progressive Balanced. C is Automatic. D and E are Balanced with 30 and 24 FPS at a seat. L, H and U exercise Low, High and Ultra. D in a filename’s second field means the actual seat. The three rotations shift the first configuration and alternate the seat and walking order. Initial setup and three seconds at target cadence precede timing. An aisle traversal turns at z = −2.45 and +4.25 m. Counts are checked for collision and minimum turns.
- The [prior startup probe](../../artifacts/phase2b3f/preflight/) uses the original build. The follow-up prior probes were exploratory. Their readiness observer could sample a frame before final submission. In the reported matrix, application marks and a post-ready draw counter must agree. Compare the first live draw, first interactive draw and first fully detailed room separately. Earlier 3E input was possible during replacement. The chart’s matched ready-room measure uses its first completed 3E draw.
- Each startup round launches fresh processes for A and B, reversing their order in round two. Capture five further navigations within each process, using a fresh context, a warm cache in that context, explicit HTTP cache clearing, then new contexts at 50 Mbps with 40 ms latency and 10 Mbps with 85 ms latency. Upload speeds are 10 and 2 Mbps. These are isolated CDP profiles on loopback. Nothing flushes an OS or GPU cache. Response bodies are encoded bytes. Resource Timing transfer counts include protocol overhead. Script evaluation, asynchronous shader readiness, GL calls and decoder jobs may overlap. Poster readiness means an image load followed by a frame callback. First contentful paint is the separate browser paint entry.
- Duration queries are asynchronous. The main-thread duty estimate divides CDP TaskDuration by elapsed time through the timed measurement including warm-up and instrumentation. GPU ms/s multiplies the mean of returned GPU queries by delivered FPS. It can include driver waits. No system power counter is used. DOM measurements in the isolated repeat test include counts after collection. The endurance test performs no forced collection.
- The lifecycle comparison inspects full scene IDs and renderer counters independently. Walk, stand, resize and look through all four directions before comparing returns. Raw Chromium over a child-process pipe checks the hidden state because automation may force a tab to appear active. It runs in an ephemeral profile on the same private desktop. No TCP debugging endpoint is opened.
- The application defaults, collision geometry and cameras stay intact. Captures with reduced motion hold the animation phase for pixel comparisons. Live captures are separate. CDP traces and screenshot readbacks never enter primary timing.

## Recreate the evidence

The following optional diagnostics write only into the selected new destination. Use the interpreter from this machine, or set `WINTERCAFE_PYTHON`. For supports.py, use an interpreter with NumPy such as Blender’s. The retained 3D.1 placement and 3E baseline records must be available.

```powershell
$python = $env:WINTERCAFE_PYTHON
if (!$python) {
  $python = (Get-ChildItem "$env:ProgramFiles\Blender Foundation\Blender *\*\python\bin\python.exe" | Sort-Object FullName -Descending | Select-Object -First 1).FullName
}
$evidence = Join-Path $HOME ("WinterCafe-Work\Views-" + (Get-Date -Format yyyyMMdd-HHmmss))
$runner = "blender/phase2b3f/background.py"
npm.cmd run build
& $python -B blender/phase2b3f/test_benchmark.py
& $python -B $runner dist "$evidence\trace-auto" C 2 60000 --walk --late-trace
& $python -B $runner dist "$evidence\visual" ABCELHUD 0 0 --capture --physical
& $python -B blender/phase2b3e/supports.py "$evidence\visual"
& $python -B $runner dist "$evidence\live" DE 0 0 --capture --short --live
& $python -B $runner dist "$evidence\sequence" B 1 0 --sequence
& $python -B $runner dist "$evidence\cost-A" A 1 5000 --isolate
& $python -B $runner dist "$evidence\cost-B" B 1 5000 --isolate
node blender/phase2b3f/plates.mjs artifacts/phase2b3f/preflight/wide.png "$evidence/plates/"
```

The entry WebP is encoded from a real 3E Camera A frame. Capture a new one with `--startup --survey --poster` and variant A, one rotation, in a new folder if a new edition is needed. The other files use the current 3D.1 and 3E WebP sources, with no new third-party artwork. The report.py utility validates pinned sources, screen evidence and raw observations before aggregation. The PDF uses the earlier US Letter layout. The audit tools use Pillow, ReportLab and pypdfium2 separately from the app. Reproduce the published report from this local record into fresh paths, keeping evaluation prose tied to this machine.

```powershell
& $python -B blender/phase2b3f/report.py "$evidence\review.json"
& $python -B blender/phase2b3f/audit.py "$evidence\proofs" "$evidence\review.json"
```
