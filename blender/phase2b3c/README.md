# L’hiver · Phase 2B.3C authoring

[Visual guide](../../PHASE2B3C.md) · [Master](../authored/phase2b3c/Winter-Cafe-2B3C.blend) · [Inputs and licenses](../../artifacts/phase2b3c/asset-manifest.v1.json) · [Audit](../../Winter-Cafe-Technical-Audit-Phase-2B.3C.pdf)

Open the packed edition with Blender 5.3.1. Save artistic revisions under new names. The untouched input is [Winter-Cafe-2B3B.blend](../authored/phase2b3b/Winter-Cafe-2B3B.blend). Recover both scenes and the ten raster plates under `blender/source-assets/phase2b3c` from a verified asset handoff or milestone backup. Git does not store those files. Use an independent checkout outside all sync providers.

## Check and rebuild

Use PowerShell from the project root. These commands allocate a separate study folder outside the checkout. They do not overwrite the delivered scene, artwork or final evidence.

```powershell
Set-Location C:\Development\ambienceGenerator
$blender = Join-Path $env:ProgramFiles 'Blender Foundation\Blender 5.3\blender.exe'
$python = Join-Path (Split-Path $blender) '5.3\python\bin\python.exe'
$study = Join-Path $env:LOCALAPPDATA ("WinterCafe\Studies\Espresso-" + [guid]::NewGuid().ToString('N'))
$flags = @('-b', '-t', '8', '--factory-startup', '--disable-autoexec', '--python-exit-code', '1', '-P')
npm.cmd run handoff:verify -- --deep
& $blender @flags blender/phase2b3c/verify.py
& $blender @flags blender/phase2b3c/comptoir.py -- study "$study\quick" Machine Pastry Station
& $blender @flags blender/phase2b3c/comptoir.py -- build "$study\copy"
& $blender @flags blender/phase2b3c/verify.py -- rebuild "$study\copy"
& $blender @flags blender/phase2b3c/comptoir.py -- render "$study\copy" Machine Pastry Station Stool F C A
```

Stop on a nonzero exit code. The study mode reconstructs in memory. The build mode saves a new compressed file and a build record. Render mode validates and opens a saved file. A copy build can differ in serialized size and SHA-256. Compare the geometry and placement digest, image hashes, controls and inventory instead. The separate `verify.py` reads the 3B and 3C masters, including archived meshes temporarily evaluated in memory. No verification step saves a scene.

To render the **exact delivered bytes** into a clean directory, copy only the new master and its matching build record. The output folder below must be unused.

```powershell
$exact = New-Item -ItemType Directory -Path "$study\exact" -ErrorAction Stop
Copy-Item -LiteralPath blender/authored/phase2b3c/Winter-Cafe-2B3C.blend -Destination $exact.FullName
Copy-Item -LiteralPath artifacts/phase2b3c/build.json -Destination $exact.FullName
& $blender @flags blender/phase2b3c/comptoir.py -- render $exact.FullName A C F Machine Pastry Station Stool
```

Keep Blender Z up and positions in metres. No second glTF conversion occurs. The original Camera A opens at 1920 × 1080. Views C and F use 1600 × 1000. The four studies are separate camera objects under `3C | 09  Review cameras`. Stool is an experimental view with no corresponding runtime seat. The selection routine tries OptiX, CUDA, HIP, Metal and oneAPI, then CPU. Set `$env:CAFE_DEVICE = 'CPU'` for CPU rendering. The delivered run used Intel Arc oneAPI, adaptive sampling at 0.026 and denoising. Rendering device, driver and sample count can affect fine highlights.

## Construction map

- `comptoir.py` verifies the 3B input hash, checks A–F against both archived exports, assembles the edition, checks the inherited rig, and renders. It refuses to replace an existing master. Use a fresh study directory for each iteration.
- `atelier.py` uses the 3B mesh tools for sections, sweeps, UVs and turns. It builds the surface graphs, links repeated meshes and packs ten original drawings. The broad counter slab uses narrow calcite veins with a finer relief layer. Metal roughness and directional variation separate the fascia, collars and brasswork.
- `joinery.py` archives only the old bar fittings and former display in the copy. It retains the 3B flowers, end cup, stools and reading furniture. The guest slab is 4.78 × 0.99 m at 1.145 m. The back slab is 4.70 × 0.72 m at 1.055 m. Both slabs are 43 mm thick. The original gap between the stone edges is 685 mm. Service hardware projects into that gap. No runtime collision proxy changes.
- `machine.py`, `servicebar.py` and `patisserie.py` define the original machine, mills, counter service, shelf stock and display. The scene groups linked instances by function. The 3B CC0 croissant scan retains its correct UVs and shader. No new external model was imported. The project accepts no new terms or commercial branding.
- `verify.py` compares mesh coordinates, topology, active placement, UVs and material slots, plus camera and light records, decodes the image blocks and samples contacts. `master-check.json` lists the per-mesh uses, vertex and triangle counts and materials. Shader graphs are protected by the exact master digest. A matching geometry digest alone does not guarantee pixel equality.

## Supporting artwork and records

The included images are the authoritative raster inputs. The following optional tools use Pillow 13.0.0, ReportLab 5.2.0 and pypdfium2 5.16.1 in a separate folder. Georgia and Segoe UI come from the local Windows installation. The packaged scene needs neither fonts nor add-ons.

```powershell
& $python -B -m pip install --target "$study\tools" pillow==13.0.0 reportlab==5.2.0 pypdfium2==5.16.1
$env:PYTHONPATH = "$study\tools"
& $python -B blender/phase2b3c/press.py "$study\proofs"
& $python -B blender/phase2b3c/compare.py "$study\proofs"
& $python -B blender/phase2b3c/audit.py "$study\audit"
& $python -B blender/phase2b3c/plan.py 099f7f4af0bf56813ac51078b6e942c368416e99
```

The comparison and audit read the archived frames. The audit rasterizes all ten pages. The plan requires the earlier Git revision and reads the current artwork and locally visible exchange. It estimates the catalog increment without creating a handoff. Check the release records before using the [handoff](../../HANDOFF.md) or [milestone backup](../../ASSET_MANAGEMENT.md) procedures. A first shared baseline requires a matching published source revision and agreement between the two machines.
