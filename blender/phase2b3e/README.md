# Fireside development and qualification · 2B.3E

The [study](../../PHASE2B3E.md) describes the artistic result. This folder contains development scripts only. The application uses the [runtime group](../../public/assets/hearth/phase2b3e/v1/), the shared [3D.1 release](../../public/assets/hearth/phase2b3d1/v1/), the v2 contact receiver and the single 2B.2 fireplace GLB. Keep Blender outside the web root.

## Qualify a second Windows machine

Start from an independent Git working tree outside OneDrive. Match source and runtime checksums with the sender. The recorded base commit alone predates this phase. Browser measurements need the Git-delivered assets, Windows Python 3.11 or later, the project's Node toolchain and the Playwright Chromium channel. The protected offline files are only needed for the artistic rebuild and complete catalog verification.

Connect AC power before launch. Use a stable Windows display and power profile. Stop other GPU workloads, avoid sleep and record external display changes. No command changes the Windows graphics selection, resolution, power plan, OneDrive or desktop settings.

~~~powershell
Set-Location C:\Development\ambienceGenerator
npm.cmd ci
npx.cmd playwright install chromium
$run = Join-Path $env:USERPROFILE ("WinterCafe-Work\Fire-" + (Get-Date -Format yyyyMMdd-HHmmss))
py -3 -B blender/phase2b3e/benchmark.py $run --suite all
~~~

Use **primary** for just the 18 one-minute trials, **diagnostics** for cold launches, the late walking trace, two short resolution series, a callback cadence check, receiver controls and a continuous 15-minute seat, or **quick** for a ten-second smoke run per mode and route. Always use a new destination. The primary run creates benchmark.json, power.json, display.json, primary.log, build.json and primary/trials.csv beside raw samples. Keep the directory for comparison with [local results](../../Winter-Cafe-Technical-Audit-Phase-2B.3E.json). A second-machine result has to be measured on that machine.

The private desktop launcher uses hardware Chromium in an isolated Win32 desktop, never a window on the working desktop. The renderer rejects known software devices, background visibility changes at setup, incorrect DPR, dimensions, quality and missing assets. It measures the real seat reached through the player controller and a keyboard shuttle from the same entrance along the aisle. A trial includes a 180-draw warm-up outside the measured minute. The order rotates B C D, C D B, D B C. The middle round reverses the routes. B is expanded, C is the complete fireside, D holds local motion still. Camera D is a seat, independent of those labels.

The first navigation for a mode can pay shader and driver startup cost. Later contexts still fetch the files. A cold observation is a fresh browser process on this host, with the OS and driver caches left alone. CPU submission, asynchronous GPU queries and delivered frame times measure different things. Long intervals remain in the data. The dedicated trace retains event names, durations and timestamps, excluding arguments. Check calibration and buffer loss before attributing any interval to GPU capability discovery. Do not use headless Playwright performance for qualification.

The optional **--trials --seat --cadence** run on static D adds a second requestAnimationFrame observer. It records callback timestamps, draw counters and callback clock readings in a preallocated buffer. Compare the draw changes with the normal benchmark’s sample count and threshold totals before interpreting it. The 240 Hz triplets are specific to the original panel. On another display interpret the raw histogram against its actual refresh rate. The main matrix keeps its normal threshold counters and individual events above 33.3 ms, with no extra observer.

## Make new pictures without overwriting evidence

Build once and give every capture a fresh folder. Execute the commands from the repository root. Port 4391 belongs to the measurement harness during each command. The optional preview uses 4173 and the image viewer uses 4188.

~~~powershell
npm.cmd run build
$lab = Join-Path $env:USERPROFILE ("WinterCafe-Work\Fireside-" + (Get-Date -Format yyyyMMdd-HHmmss))
New-Item -ItemType Directory -Path $lab
$driver = 'blender/phase2b3e/background.py'
py -3 -B $driver dist "$lab\baseline" AB 0 60000
py -3 -B $driver dist "$lab\release" C 0 60000 --live --physical
py -3 -B $driver dist "$lab\static" D 0 60000 --live
py -3 -B $driver dist "$lab\wide" C 0 60000 --live --short --size=1920x1080
py -3 -B $driver dist "$lab\motion" C 0 60000 --motion
py -3 -B $driver dist "$lab\cadence" D 1 60000 --trials --seat --cadence
node blender/phase2b3e/check-viewer.mjs
node blender/phase2b3e/viewer.mjs
~~~

Open the [local divider](http://127.0.0.1:4188/phase2b3e/compare.html). Both the divider and its independent check read the preserved evidence in artifacts. Fresh captures stay in the lab. A static sample taken with reduced motion is useful for material inspection. Use **--live** for C or D to exercise the actual setting under ordinary motion preferences.

## Derive the corrected edition

Use the original 3C master verified by the pinned SHA-256. Use Blender 5.3.1 with Python 3.13, NumPy and Pillow. The first load replays the existing 3D lamp placement in memory. It removes the obsolete ledge and its brass edge, repositions five books and 37 lamp components and moves and sizes the corresponding point source. The 3E copy retains packed datablocks on save, including unused images. Its transforms and packed texture digests are compared after reopening. Each subsequent use of an existing r2 file checks it without saving over it. If the file is absent the script can create a new r2 file. A locally resaved file is a reconstruction, never an exact replacement for the catalog pin. Receive the protected original before verification.

~~~powershell
$blender = (Get-Command blender.exe -ErrorAction SilentlyContinue).Source
if (-not $blender) { $blender = Join-Path $env:ProgramFiles 'Blender Foundation\Blender 5.3\blender.exe' }
$python = Join-Path (Split-Path $blender) '5.3\python\bin\python.exe'
$tools = Join-Path $lab 'python'
& $python -m pip install --target $tools Pillow numpy reportlab pypdfium2
$env:PYTHONPATH = $tools
$flags = @('-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-P')
& $blender @flags blender/phase2b3e/edition.py -- --out "$lab\approved" --pillow $tools
& $blender @flags blender/phase2b3e/edition.py -- --out "$lab\reference" --pillow $tools
~~~

The adjacent baseline/B-capture.json supplies the physical camera matrices. The approved folder contains the six views missing from the archived set. D, A and Walk come from the earlier [3D reference](../../artifacts/phase2b3d/reference/). F, Cloth and Detail use [3D.1](../../artifacts/phase2b3d1/reference/). A reference run records all twelve new frames. An existing per-frame record can be resumed only if its digest still matches the image.

## Rebuild surfaces and placement

Use a local copy of the 3D.1 encoder or install the same version in the lab. The encoder is a development tool. The project already supplies its own compatible Three.js transcoders. Output paths below are outside the application.

~~~powershell
npm.cmd install --prefix "$lab\encoder" --no-audit --no-fund --ignore-scripts @gpu-tex-enc/basis@1.16.4
$basis = Join-Path $lab 'encoder\node_modules\@gpu-tex-enc\basis\bin\win32-x64\basisu-sse.exe'
& $python -B blender/phase2b3e/surfaces.py $basis "$lab\surfaces"
& $python -B blender/phase2b3e/fuel.py artifacts/phase2b3e/review "$lab\logs.json"
& $python -B blender/phase2b3e/supports.py "$lab\release"
& $python -B blender/phase2b3e/catalog.py
npm.cmd run handoff:verify -- --deep
npm.cmd run handoff:send -- --dry-run --milestone 2B.3E
~~~

**surfaces.py** checks the original 3A and 3B inputs. The source photograph is sampled per plank. The generated slope and roughness plate stays lossless. KTX2 carries mips in UASTC for the large colour surfaces with WebP alternatives. The other two images are always required. Compare the [manifest](../../artifacts/phase2b3e/release.json) and [texture ledger](../../artifacts/phase2b3e/textures.csv) before promoting any new version. Exact encodings may depend on the image library and codec version.

**fuel.py** consumes the historical pre-correction review mesh, not an already adjusted stack. Each contiguous vertex run follows its piece of oak. The projected triangle intersection calculation tests vertices and edge crossings at material seams. End checks follow their parent. Check the source digest and regenerate the patch after changing any GLB vertex order. The data-only patch is bound to the original GLB. It preserves the shared source bytes.

**supports.py** reads the actual captured world coordinates and indexed triangle spans. It uses the previous support raycaster on the recovered components, verifies the retained derivative hashes and placement matrices, checks the physical log contacts and runs injected floating and buried examples. The previous [180 tests of the chairs and fitted shelves](../../artifacts/phase2b3d1/physical/validated/placement.json) remain tied to their exact source. This is a static geometric check. It does not determine centre of mass, friction or rigid-body stability.

## Report and verification

Power records and measured files are immutable inputs. The study uses a separate directory named qualified for the final matrix. The earlier primary series is kept at its original path before the UV finish. The standalone benchmark.py writes its equivalent evidence to a user-specified fresh location. The retained main series and independent diagnostics are tied to the production index checksum.

~~~powershell
npm.cmd test
$env:CAFE_TEST_OUTPUT = Join-Path $lab 'test-output'
npm.cmd run test:browser -- --output "$lab\browser-results"
npm.cmd run handoff:test
& $python -B scripts/preservation/test_preservation.py
& $python -B blender/phase2b3d1/test_placement.py
& $python -B blender/phase2b3d1/test_power.py
& $python -B blender/phase2b3e/report.py "$lab\summary.json"
& $python -B blender/phase2b3e/audit.py "$lab\proof"
~~~

Start the built preview in a separate terminal before browser tests. The report verifier uses the preserved evidence and its matching build with NumPy and Pillow available. It checks image digests, compares fixed Camera D patches in output space, measures movement in the sixteen captures and records a per-file inventory of the diagnostic evidence. The PDF generator reads the JSON beside the published PDF. It writes a new proof directory and rasterizes every page. Review those pages before issuing another edition.
